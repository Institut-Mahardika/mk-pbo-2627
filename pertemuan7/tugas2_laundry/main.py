"""main.py - menu CLI laundry (hanya interaksi dengan pengguna).

Jalankan dari dalam folder ini: python main.py
"""
from aturan import Laundry
from kontrak import DAFTAR_LAYANAN
from models import Cucian
from tampilan import (daftar_layanan, daftar_riwayat, simulasi,
                      struk)


def input_angka(pesan):
    teks = input(pesan).strip().replace(",", ".")
    try:
        return float(teks)
    except ValueError:
        raise ValueError("Masukkan angka, misalnya 3 atau 2.5.")


def lihat_layanan(app):
    print(daftar_layanan(app.semua_layanan()))


def simulasi_biaya(app):
    cucian = Cucian("Simulasi", input_angka("Berat (kg): "))
    print(simulasi(app.semua_layanan(), cucian))


def terima_cucian(app):
    nama = input("Nama pelanggan: ")
    cucian = Cucian(nama, input_angka("Berat (kg)    : "))
    print(daftar_layanan(app.semua_layanan()))
    layanan = app.cari_layanan(input("Kode layanan  : "))
    print(struk(app.terima(cucian, layanan)))


def lihat_riwayat(app):
    print(daftar_riwayat(app.riwayat, app.pendapatan()))


def cari_nota(app):
    print(struk(app.cari_nota(input("Nomor nota: "))))


MENU = {
    "1": ("Lihat layanan", lihat_layanan),
    "2": ("Simulasi biaya", simulasi_biaya),
    "3": ("Terima cucian", terima_cucian),
    "4": ("Riwayat dan pendapatan", lihat_riwayat),
    "5": ("Cari nota", cari_nota),
}


def main():
    app = Laundry("Laundry Mahasiswa", DAFTAR_LAYANAN)
    while True:
        print(f"\n=== {app.nama} ===")
        for kunci, (judul, _) in MENU.items():
            print(f"{kunci}. {judul}")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            print("Terima kasih.")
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
