# katalog_v2/main.py
# Aplikasi CLI Katalog Buku versi 2: menu CRUD lewat Repository.
# Perhatikan: file ini tidak memakai open() maupun json sama sekali.

from models import Buku
from repository import BukuTidakDitemukanError, JsonBukuRepository

FILE_DATA = "data/katalog.json"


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


def menu_cari_tahun(repo):
    awal = input_angka("  Dari tahun  : ")
    akhir = input_angka("  Sampai tahun: ")
    tampilkan(repo.cari_tahun(awal, akhir))


def menu_ubah_info(repo):
    kode = input("  Kode buku  : ")
    judul = input("  Judul baru (kosong = tetap)  : ").strip() or None
    penulis = input("  Penulis baru (kosong = tetap): ").strip() or None
    try:
        buku = repo.ubah(kode, judul=judul, penulis=penulis)
    except BukuTidakDitemukanError:
        print(f"  Kode {kode.upper()} tidak ditemukan.")
    except ValueError as e:
        print("  Gagal mengubah:", e)
    else:
        print(f"  Buku {buku.kode} diubah.")


def menu_terbanyak(repo):
    buku = repo.terbanyak()
    print("  (katalog kosong)" if buku is None
          else f"  Stok terbanyak: {buku.judul} ({buku.stok})")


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


MENU = {
    "1": ("Lihat katalog", menu_lihat),
    "2": ("Tambah buku", menu_tambah),
    "3": ("Cari buku", menu_cari),
    "4": ("Ubah stok", menu_ubah_stok),
    "5": ("Hapus buku", menu_hapus),
    "6": ("Cari rentang tahun", menu_cari_tahun),
    "7": ("Ubah judul dan penulis", menu_ubah_info),
    "8": ("Buku stok terbanyak", menu_terbanyak),
}


def main(repo=None):
    if repo is None:
        repo = JsonBukuRepository(FILE_DATA)
    for pesan in getattr(repo, "peringatan", []):
        print("[peringatan]", pesan)
    print(f"{len(repo.semua())} buku tersedia.")
    while True:
        print("\n=== KATALOG BUKU v2 ===")
        for kunci, (judul, _) in MENU.items():
            print(f"{kunci}. {judul}")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            print("Sampai jumpa!")
            break
        if pilihan in MENU:
            MENU[pilihan][1](repo)
        else:
            print("  Menu tidak dikenal.")


if __name__ == "__main__":
    main()
