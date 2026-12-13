# katalog_v3/main.py
# Aplikasi CLI Katalog Buku versi 3: CRUD, log, dan audit trail.
# File ini tidak memakai open() maupun json. Pencatatan log dan audit
# dilakukan oleh repository, bukan oleh menu.

import logging
import os

from audit import JejakAudit
from konfigurasi_log import siapkan_logging
from models import Buku
from repository import BukuTidakDitemukanError, JsonBukuRepository

logger = logging.getLogger(__name__)

FILE_DATA = "data/katalog.json"
FILE_AUDIT = "data/audit.jsonl"
FOLDER_LOG = "log"


def input_angka(pesan):
    while True:
        try:
            return int(input(pesan))
        except ValueError:
            print("  Harus berupa angka bulat, coba lagi.")


def tampilkan(daftar):
    if not daftar:
        print("  (tidak ada data)")
        return
    print(f"  {'Kode':<6} {'Judul':<26} {'Penulis':<20} Tahun  Stok")
    for buku in daftar:
        print(" ", buku)


def menu_lihat(repo):
    tampilkan(repo.semua())
    print(f"  Total eksemplar: {repo.total_stok()}")


def menu_tambah(repo):
    try:
        buku = Buku(input("  Kode buku   : "),
                    input("  Judul       : "),
                    input("  Penulis     : "),
                    input_angka("  Tahun terbit: "),
                    input_angka("  Stok        : "))
        repo.tambah(buku)
    except ValueError as e:
        print("  Gagal menambah:", e)
        return
    print(f"  Buku {buku.kode} ditambahkan.")


def menu_cari(repo):
    tampilkan(repo.cari(input("  Kata kunci judul/penulis: ")))


def menu_ubah_stok(repo):
    kode = input("  Kode buku  : ")
    stok = input_angka("  Stok baru  : ")
    try:
        buku = repo.ubah_stok(kode, stok)
    except BukuTidakDitemukanError:
        print(f"  Kode {kode.upper()} tidak ditemukan.")
    except ValueError as e:
        print("  Gagal mengubah:", e)
    else:
        print(f"  Stok {buku.kode} sekarang {buku.stok}.")


def menu_hapus(repo):
    kode = input("  Kode buku yang dihapus: ")
    try:
        buku = repo.cari_kode(kode)
    except BukuTidakDitemukanError:
        print(f"  Kode {kode.upper()} tidak ditemukan.")
        return
    if input(f"  Hapus '{buku.judul}'? (y/n): ").lower() != "y":
        print("  Dibatalkan.")
        return
    repo.hapus(buku.kode)
    print(f"  Buku {buku.kode} dihapus.")


def menu_riwayat(repo):
    kode = input("  Kode buku: ").strip().upper()
    catatan = repo.audit.riwayat(kode)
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
    "1": ("Lihat katalog", menu_lihat),
    "2": ("Tambah buku", menu_tambah),
    "3": ("Cari buku", menu_cari),
    "4": ("Ubah stok", menu_ubah_stok),
    "5": ("Hapus buku", menu_hapus),
    "6": ("Riwayat satu buku (audit)", menu_riwayat),
    "7": ("Periksa keutuhan audit", menu_periksa_audit),
}


def main(repo=None):
    if repo is None:
        # Latihan 2: level dibaca dari lingkungan, bukan ditulis mati.
        level = os.environ.get("LOG_LEVEL", "INFO").upper()
        siapkan_logging(FOLDER_LOG,
                        level_file=getattr(logging, level, logging.INFO))
        petugas = input("Nama petugas: ").strip() or "petugas"
        audit = JejakAudit(FILE_AUDIT, aktor=petugas)
        repo = JsonBukuRepository(FILE_DATA, audit=audit)
    logger.info("Aplikasi dimulai, petugas %s", repo.audit.aktor)
    for pesan in getattr(repo, "peringatan", []):
        print("[peringatan]", pesan)
    print(f"{len(repo.semua())} buku tersedia.")
    while True:
        print("\n=== KATALOG BUKU v3 ===")
        for kunci, (judul, _) in MENU.items():
            print(f"{kunci}. {judul}")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            print("Sampai jumpa!")
            logger.info("Aplikasi ditutup")
            break
        if pilihan in MENU:
            logger.debug("Menu %s dipilih", pilihan)
            try:
                MENU[pilihan][1](repo)
            except Exception:
                logger.exception("Galat tak terduga pada menu %s",
                                 pilihan)
                print("  Terjadi kesalahan. Rincian ada di log/app.log")
        else:
            logger.debug("Menu tidak dikenal: %r", pilihan)
            print("  Menu tidak dikenal.")


if __name__ == "__main__":
    main()
