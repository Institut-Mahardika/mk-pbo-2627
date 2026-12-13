# periksa_lingkungan.py
# Latihan 7: audit konfigurasi sebelum deploy. Memuat konfigurasi dari
# lingkungan, mencetak repr (kunci tersembunyi) dan semua peringatan,
# lalu keluar dengan kode 1 bila ada galat.
# Berguna di skrip deploy atau CI: deploy dibatalkan sebelum server
# dinyalakan, bukan setelah pengguna melihat galat.
# Jalankan: APP_ENV=production SECRET_KEY=... python periksa_lingkungan.py

import sys

from konfigurasi import KonfigurasiError, muat_konfigurasi


def main():
    try:
        konfig = muat_konfigurasi(bawaan="production")
    except KonfigurasiError as e:
        print(f"GALAT: {e}")
        return 1
    print(konfig)
    peringatan = konfig.peringatan()
    for pesan in peringatan:
        print(f"PERINGATAN: {pesan}")
    if not peringatan:
        print("Tidak ada peringatan.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
