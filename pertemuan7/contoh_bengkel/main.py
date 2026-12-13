"""main.py - menu CLI Bengkel Servis Motor.

Tanggung jawab: berinteraksi dengan pengguna.
Alasan berubah: hanya jika alur menu berubah.
"""
from aturan import Bengkel
from kontrak import DAFTAR_LAYANAN
from models import Motor, rupiah
from tampilan import (PencetakNota, tabel_layanan, tabel_riwayat,
                      tabel_simulasi)


def input_angka(pesan):
    teks = input(pesan).strip()
    if not teks.isdigit():
        raise ValueError("Masukkan angka bulat.")
    return int(teks)


def input_motor():
    plat = input("Plat nomor : ")
    merek = input("Merek      : ")
    cc = input_angka("Kapasitas (cc): ")
    return Motor(plat, merek, cc)


def lihat_layanan(bengkel):
    print(tabel_layanan(bengkel.semua_layanan()))


def simulasi_biaya(bengkel):
    cc = input_angka("Kapasitas mesin (cc): ")
    motor = Motor("X 0000 SIM", "Simulasi", cc)
    print(tabel_simulasi(bengkel.semua_layanan(), motor))


def servis_baru(bengkel):
    pesanan = bengkel.buka_pesanan(input_motor())
    lihat_layanan(bengkel)
    while True:
        kode = input("Kode layanan (Enter = selesai): ").strip()
        if not kode:
            break
        try:
            layanan = bengkel.cari(kode)
            pesanan.tambah(layanan)
            print(f"  + {layanan.nama} ditambahkan.")
        except ValueError as e:
            print(f"  ! {e}")
    bengkel.selesaikan(pesanan)
    print(PencetakNota().buat(pesanan, bengkel.nama))


def lihat_riwayat(bengkel):
    if not bengkel.riwayat:
        print("Belum ada servis hari ini.")
        return
    print(tabel_riwayat(bengkel.riwayat))
    print(f"Pendapatan: {rupiah(bengkel.pendapatan())}")


MENU = {
    "1": ("Lihat daftar layanan", lihat_layanan),
    "2": ("Simulasi biaya per cc", simulasi_biaya),
    "3": ("Servis baru", servis_baru),
    "4": ("Riwayat dan pendapatan", lihat_riwayat),
}


def main():
    bengkel = Bengkel("Bengkel Motor Mahasiswa", DAFTAR_LAYANAN)
    while True:
        print(f"\n=== {bengkel.nama} ===")
        for kunci, (judul, _) in MENU.items():
            print(f"{kunci}. {judul}")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            print("Terima kasih. Sampai jumpa.")
            break
        if pilihan not in MENU:
            print("Menu tidak tersedia.")
            continue
        try:
            MENU[pilihan][1](bengkel)
        except (ValueError, TypeError) as e:
            print(f"Gagal: {e}")


if __name__ == "__main__":
    main()
