# main.py
# Menu CLI Sistem Tiket Kereta Api, versi logging dan audit trail.
# Semua data lewat TiketRepository, file ini tidak boleh memakai open
# maupun json secara langsung, dan tidak menulis audit sendiri.

import logging

from audit import JejakAudit
from konfigurasi_log import siapkan_logging
from models import RUTE, Tiket, rupiah
from repository.tiket_repository import (TiketRepository,
                                         TiketTidakDitemukanError)

logger = logging.getLogger(__name__)

FILE_DATA = "data.json"
FILE_AUDIT = "audit.jsonl"
FOLDER_LOG = "."                  # app.log berada di folder proyek


def tampilkan(daftar):
    if not daftar:
        print("  (tidak ada tiket)")
        return
    print(f"  {'ID':<8} {'Penumpang':<16} {'Rute':<26} "
          f"{'Tanggal':<10} {'Kelas':<9} {'Harga':>10}")
    for tiket in daftar:
        print(" ", tiket)


def menu_pesan(repo):
    nama = input("  Nama penumpang       : ")
    print("  Rute tersedia:")
    for kode, (nama_rute, jarak) in RUTE.items():
        print(f"    {kode}. {nama_rute} ({jarak} km)")
    kode = input("  Pilih kode rute      : ").strip().upper()
    if kode not in RUTE:
        print("  Kode rute tidak dikenal.")
        return
    rute, jarak = RUTE[kode]
    tanggal = input("  Tanggal (YYYY-MM-DD) : ").strip()
    kelas = input("  Kelas (Ekonomi/Bisnis/Eksekutif): ").strip()
    try:
        tiket = Tiket(repo.id_berikutnya(), nama, rute, jarak,
                      tanggal, kelas)
        repo.tambah(tiket)
    except ValueError as e:
        print("  Gagal memesan:", e)
        return
    print(f"  Tiket {tiket.id_tiket} dipesan, "
          f"harga {rupiah(tiket.harga)}.")


def menu_lihat(repo):
    tampilkan(repo.semua())
    print(f"  Total pendapatan: {rupiah(repo.total_pendapatan())}")


def menu_cari(repo):
    kata = input("  ID atau nama penumpang: ")
    try:
        hasil = [repo.cari_id(kata)]
    except TiketTidakDitemukanError:
        hasil = repo.cari_nama(kata)
    tampilkan(hasil)


def menu_ubah(repo):
    id_tiket = input("  ID tiket             : ")
    tanggal = input("  Tanggal baru (kosong = tetap): ").strip()
    kelas = input("  Kelas baru (kosong = tetap)  : ").strip()
    try:
        tiket = repo.ubah(id_tiket, tanggal or None, kelas or None)
    except TiketTidakDitemukanError:
        print(f"  Tiket {id_tiket.upper()} tidak ditemukan.")
    except ValueError as e:
        print("  Gagal mengubah:", e)
    else:
        print(f"  Tiket {tiket.id_tiket} diubah, "
              f"harga {rupiah(tiket.harga)}.")


def menu_batalkan(repo):
    id_tiket = input("  ID tiket yang dibatalkan: ")
    try:
        tiket = repo.cari_id(id_tiket)
    except TiketTidakDitemukanError:
        print(f"  Tiket {id_tiket.upper()} tidak ditemukan.")
        return
    jawab = input(f"  Batalkan tiket {tiket.id_tiket} atas nama "
                  f"{tiket.nama_penumpang}? (y/n): ").strip().lower()
    if jawab != "y":
        print("  Pembatalan dibatalkan.")
        return
    repo.hapus(tiket.id_tiket)
    print(f"  Tiket {tiket.id_tiket} dibatalkan.")


def menu_riwayat(repo):
    id_tiket = input("  ID tiket: ").strip().upper()
    catatan = repo.audit.riwayat(id_tiket)
    if not catatan:
        print("  (belum ada catatan audit)")
    for c in catatan:
        print(f"  #{c['no']} {c['waktu']} {c['aktor']} "
              f"{c['aksi']} {c['status']}")


def menu_periksa_audit(repo):
    utuh, baris = repo.audit.verifikasi()
    if utuh:
        print("  Jejak audit utuh.")
    else:
        print(f"  PERINGATAN: jejak audit bermasalah di baris {baris}.")


MENU = {
    "1": ("Pesan tiket", menu_pesan),
    "2": ("Lihat semua tiket", menu_lihat),
    "3": ("Cari tiket", menu_cari),
    "4": ("Ubah tiket", menu_ubah),
    "5": ("Batalkan tiket", menu_batalkan),
    "6": ("Riwayat satu tiket (audit)", menu_riwayat),
    "7": ("Periksa keutuhan audit", menu_periksa_audit),
}


def main(repo=None):
    if repo is None:
        siapkan_logging(FOLDER_LOG)
        petugas = input("Nama petugas: ").strip() or "petugas"
        audit = JejakAudit(FILE_AUDIT, aktor=petugas)
        repo = TiketRepository(FILE_DATA, audit)
    logger.info("Aplikasi dimulai, petugas %s", repo.audit.aktor)
    for pesan in repo.peringatan:
        print("[peringatan]", pesan)
    print(f"{len(repo.semua())} tiket dimuat dari {FILE_DATA}")
    while True:
        print("\n=== SISTEM TIKET KERETA API ===")
        for kunci, (judul, _) in MENU.items():
            print(f"{kunci}. {judul}")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            print("Data tersimpan. Sampai jumpa!")
            logger.info("Aplikasi ditutup")
            break
        if pilihan in MENU:
            logger.debug("Menu %s dipilih", pilihan)
            try:
                MENU[pilihan][1](repo)
            except Exception:
                logger.exception("Galat tak terduga pada menu %s",
                                 pilihan)
                print("  Terjadi kesalahan. Rincian ada di app.log")
        else:
            logger.debug("Menu tidak dikenal: %r", pilihan)
            print("  Menu tidak dikenal.")


if __name__ == "__main__":
    main()
