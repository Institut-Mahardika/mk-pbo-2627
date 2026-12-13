# main.py
# Menu CLI Sistem Tiket Kereta Api. Semua data lewat TiketRepository,
# file ini tidak boleh memakai open maupun json secara langsung.

from models import RUTE, Tiket, rupiah
from repository.tiket_repository import (TiketRepository,
                                         TiketTidakDitemukanError)

FILE_DATA = "data.json"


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
    """Satu input (ID atau nama).

    Coba repo.cari_id dahulu; jika tidak ada, pakai repo.cari_nama.
    Tampilkan hasil dengan tampilkan(...).
    """
    kata = input("  ID atau nama penumpang: ")
    try:
        tampilkan([repo.cari_id(kata)])
    except TiketTidakDitemukanError:
        tampilkan(repo.cari_nama(kata))


def menu_ubah(repo):
    """Minta ID, tanggal baru, lalu kelas baru (3 input).

    Input kosong berarti tidak diubah. Tangkap
    TiketTidakDitemukanError dan ValueError, tampilkan pesan ramah.
    """
    id_tiket = input("  ID tiket : ")
    tanggal = input("  Tanggal baru (kosong = tetap): ").strip() or None
    kelas = input("  Kelas baru (kosong = tetap)  : ").strip() or None
    try:
        tiket = repo.ubah(id_tiket, tanggal=tanggal, kelas=kelas)
    except TiketTidakDitemukanError:
        print(f"  Tiket {id_tiket.strip().upper()} tidak ditemukan.")
    except ValueError as e:
        print("  Gagal mengubah:", e)
    else:
        print(f"  Tiket {tiket.id_tiket} diubah, "
              f"harga {rupiah(tiket.harga)}.")


def menu_batalkan(repo):
    """Minta ID (1 input), lalu konfirmasi y/n (input kedua).

    ID tidak ada: tampilkan pesan lalu return tanpa bertanya y/n.
    Hanya jika jawabannya "y", panggil repo.hapus.
    """
    id_tiket = input("  ID tiket yang dibatalkan: ")
    try:
        tiket = repo.cari_id(id_tiket)
    except TiketTidakDitemukanError:
        print(f"  Tiket {id_tiket.strip().upper()} tidak ditemukan.")
        return
    jawab = input(f"  Batalkan tiket {tiket.id_tiket} atas nama "
                  f"{tiket.nama_penumpang}? (y/n): ")
    if jawab.strip().lower() != "y":
        print("  Pembatalan dibatalkan.")
        return
    repo.hapus(tiket.id_tiket)
    print(f"  Tiket {tiket.id_tiket} dibatalkan.")


MENU = {
    "1": ("Pesan tiket", menu_pesan),
    "2": ("Lihat semua tiket", menu_lihat),
    "3": ("Cari tiket", menu_cari),
    "4": ("Ubah tiket", menu_ubah),
    "5": ("Batalkan tiket", menu_batalkan),
}


def main(repo=None):
    if repo is None:
        repo = TiketRepository(FILE_DATA)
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
            break
        if pilihan in MENU:
            MENU[pilihan][1](repo)
        else:
            print("  Menu tidak dikenal.")


if __name__ == "__main__":
    main()
