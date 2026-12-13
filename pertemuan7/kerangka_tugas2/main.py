"""main.py - menu CLI (hanya interaksi dengan pengguna).

TODO 8: lengkapi minimal EMPAT fitur ditambah menu keluar.
"""
from aturan import Pengelola
from kontrak import DAFTAR_JENIS
from models import Data
from tampilan import daftar_jenis, daftar_riwayat, rupiah


def input_angka(pesan):
    teks = input(pesan).strip()
    if not teks.isdigit():
        raise ValueError("Masukkan angka bulat.")
    return int(teks)


def lihat_jenis(app):
    print(daftar_jenis(app.semua_jenis()))


def proses_baru(app):
    data = Data(input("Nama   : "), input_angka("Jumlah : "))
    lihat_jenis(app)
    jenis = app.cari(input("Kode jenis: "))
    print(f"Hasil: {rupiah(app.proses(data, jenis))}")


def lihat_riwayat(app):
    print(daftar_riwayat(app.riwayat))


def fitur_keempat(app):
    print("TODO: isi fitur keempat Anda.")


MENU = {
    "1": ("Lihat jenis", lihat_jenis),
    "2": ("Proses baru", proses_baru),
    "3": ("Riwayat", lihat_riwayat),
    "4": ("Fitur keempat (TODO)", fitur_keempat),
}


def main():
    app = Pengelola("Nama Aplikasi Anda", DAFTAR_JENIS)
    while True:
        print(f"\n=== {app.nama} ===")
        for kunci, (judul, _) in MENU.items():
            print(f"{kunci}. {judul}")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            break
        if pilihan not in MENU:
            print("Menu tidak tersedia.")
            continue
        try:
            MENU[pilihan][1](app)
        except (ValueError, TypeError) as e:
            print(f"Gagal: {e}")


if __name__ == "__main__":
    main()
