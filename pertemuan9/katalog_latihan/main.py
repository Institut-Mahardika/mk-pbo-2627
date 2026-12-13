# katalog_buku/main.py
# Aplikasi CLI Katalog Buku yang datanya tidak hilang saat ditutup.

from laporan import catat_riwayat, ekspor_csv, ekspor_laporan
from models import Buku
from penyimpanan import PenyimpananJSON

FILE_DATA = "data/katalog.json"
FILE_LAPORAN = "laporan/laporan_katalog.txt"
FILE_CSV = "laporan/katalog.csv"
FILE_RIWAYAT = "data/riwayat.txt"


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


def menu_lihat(katalog, gudang):
    tampilkan(katalog)


def menu_tambah(katalog, gudang):
    kode = input("  Kode buku   : ").strip().upper()
    if any(b.kode == kode for b in katalog):
        print(f"  Kode {kode} sudah dipakai.")
        return
    try:
        buku = Buku(kode, input("  Judul       : "),
                    input("  Penulis     : "),
                    input_angka("  Tahun terbit: "),
                    input_angka("  Stok        : "))
    except ValueError as e:
        print("  Gagal menambah:", e)
        return
    katalog.append(buku)
    gudang.simpan(katalog)             # simpan langsung setiap berubah
    catat_riwayat("TAMBAH", buku.kode, FILE_RIWAYAT)
    print(f"  Buku {buku.kode} ditambahkan dan tersimpan.")


def menu_cari(katalog, gudang):
    kata = input("  Kata kunci judul/penulis: ")
    tampilkan([b for b in katalog if b.cocok(kata)])


def menu_ekspor(katalog, gudang):
    lokasi = ekspor_laporan(katalog, FILE_LAPORAN)
    print(f"  Laporan ditulis ke {lokasi.as_posix()}")


def menu_ubah_stok(katalog, gudang):
    kode = input("  Kode buku   : ").strip().upper()
    buku = next((b for b in katalog if b.kode == kode), None)
    if buku is None:
        print(f"  Kode {kode} tidak ditemukan.")
        return
    try:
        buku.ubah_stok(input_angka("  Stok baru   : "))
    except ValueError as e:
        print("  Gagal mengubah stok:", e)
        return
    gudang.simpan(katalog)
    catat_riwayat("UBAH_STOK", buku.kode, FILE_RIWAYAT)
    print(f"  Stok {buku.kode} sekarang {buku.stok}.")


def menu_ekspor_csv(katalog, gudang):
    lokasi = ekspor_csv(katalog, FILE_CSV)
    print(f"  CSV ditulis ke {lokasi.as_posix()}")


MENU = {
    "1": ("Lihat katalog", menu_lihat),
    "2": ("Tambah buku", menu_tambah),
    "3": ("Cari buku", menu_cari),
    "4": ("Ekspor laporan (.txt)", menu_ekspor),
    "5": ("Ubah stok", menu_ubah_stok),
    "6": ("Ekspor CSV", menu_ekspor_csv),
}


def main():
    gudang = PenyimpananJSON(FILE_DATA)
    katalog = gudang.muat()
    print(f"{len(katalog)} buku dimuat dari {FILE_DATA}")
    while True:
        print("\n=== KATALOG BUKU ===")
        for kunci, (judul, _) in MENU.items():
            print(f"{kunci}. {judul}")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            print("Data sudah tersimpan. Sampai jumpa!")
            break
        if pilihan in MENU:
            MENU[pilihan][1](katalog, gudang)
        else:
            print("  Menu tidak dikenal.")


if __name__ == "__main__":
    main()
