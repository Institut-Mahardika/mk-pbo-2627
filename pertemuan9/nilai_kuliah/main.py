# nilai_kuliah/main.py
# Aplikasi CLI Catatan Nilai Kuliah. File ini sudah lengkap,
# cukup isi NAMA dan NIM dengan identitas Anda.

from laporan import ekspor_transkrip
from models import MataKuliah, hitung_ipk
from penyimpanan import PenyimpananNilai

NAMA = "Contoh Mahasiswa"
NIM = "2301010001"
FILE_DATA = "data/nilai.json"
FILE_TRANSKRIP = "laporan/transkrip.txt"


def tampilkan(daftar):
    if not daftar:
        print("  (belum ada mata kuliah)")
        return
    print(f"  {'Kode':<8} {'Mata Kuliah':<28} SKS Nilai   Mutu")
    for mk in daftar:
        print(" ", mk)
    print(f"  IPK sementara: {hitung_ipk(daftar):.2f}")


def tambah(daftar, gudang):
    kode = input("  Kode MK     : ").strip().upper()
    if any(mk.kode == kode for mk in daftar):
        print(f"  Kode {kode} sudah ada.")
        return
    try:
        mk = MataKuliah(kode, input("  Nama MK     : "),
                        int(input("  SKS         : ")),
                        input("  Nilai huruf : "))
    except ValueError as e:
        print("  Gagal menambah:", e)
        return
    daftar.append(mk)
    gudang.simpan(daftar)
    print(f"  {mk.kode} tersimpan.")


def main():
    gudang = PenyimpananNilai(FILE_DATA)
    daftar = gudang.muat()
    print(f"Catatan nilai milik {NAMA} ({NIM})")
    print(f"{len(daftar)} mata kuliah dimuat dari {FILE_DATA}")
    while True:
        print("\n1. Lihat nilai dan IPK\n2. Tambah mata kuliah")
        print("3. Ekspor transkrip (.txt)\n0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "1":
            tampilkan(daftar)
        elif pilihan == "2":
            tambah(daftar, gudang)
        elif pilihan == "3":
            lokasi = ekspor_transkrip(daftar, FILE_TRANSKRIP, NAMA, NIM)
            print(f"  Transkrip ditulis ke {lokasi.as_posix()}")
        elif pilihan == "0":
            print("Sampai jumpa!")
            break
        else:
            print("  Menu tidak dikenal.")


if __name__ == "__main__":
    main()
