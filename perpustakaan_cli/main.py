from tabulate import tabulate
from models import Buku, Majalah, Perpustakaan

HEADER = ["Kode", "Jenis", "Judul", "Tahun", "Penulis/Edisi", "Status"]


def rupiah(angka):
    """Format angka menjadi teks Rupiah, contoh: 12000 -> Rp12.000"""
    return f"Rp{angka:,}".replace(",", ".")


def input_angka(pesan):
    """Terus bertanya sampai pengguna mengetik angka yang valid."""
    while True:
        try:
            return int(input(pesan))
        except ValueError:
            print("  Input harus berupa angka. Coba lagi.")


def tampilkan_koleksi(perpus):
    data = [item.ke_baris() for item in perpus.semua()]
    if not data:
        print("  Belum ada koleksi.")
        return
    print(tabulate(data, headers=HEADER, tablefmt="simple"))


def tambah_koleksi(perpus):
    jenis = input("Jenis (1 = Buku, 2 = Majalah): ").strip()
    kode = input("Kode        : ").strip()
    judul = input("Judul       : ").strip()
    tahun = input_angka("Tahun       : ")
    try:
        if jenis == "1":
            penulis = input("Penulis     : ").strip()
            perpus.tambah(Buku(kode, judul, tahun, penulis))
        elif jenis == "2":
            edisi = input("Edisi       : ").strip()
            perpus.tambah(Majalah(kode, judul, tahun, edisi))
        else:
            print("  Jenis tidak dikenal.")
            return
        print("  Koleksi berhasil ditambahkan.")
    except ValueError as e:
        print(f"  Gagal: {e}")


def pinjam_koleksi(perpus):
    item = perpus.cari(input("Kode koleksi yang dipinjam: "))
    if item is None:
        print("  Kode tidak ditemukan.")
    elif item.pinjam():
        print(f"  '{item.judul}' berhasil dipinjam.")
    else:
        print(f"  '{item.judul}' sedang dipinjam orang lain.")


def kembalikan_koleksi(perpus):
    item = perpus.cari(input("Kode koleksi yang dikembalikan: "))
    if item is None:
        print("  Kode tidak ditemukan.")
        return
    hari = input_angka("Terlambat berapa hari? (0 jika tepat waktu): ")
    item.kembalikan()
    denda = item.hitung_denda(hari)
    print(f"  Dikembalikan. Denda: {rupiah(denda)}")


def main():
    perpus = Perpustakaan("Perpustakaan UIM")
    perpus.tambah(Buku("B001", "Laskar Pelangi", 2005, "Andrea Hirata"))
    perpus.tambah(Buku("B002", "Clean Code", 2008, "Robert C. Martin"))
    perpus.tambah(Majalah("M001", "Info Komputer", 2026, "September"))

    menu = {
        "1": ("Lihat semua koleksi", tampilkan_koleksi),
        "2": ("Tambah koleksi", tambah_koleksi),
        "3": ("Pinjam koleksi", pinjam_koleksi),
        "4": ("Kembalikan koleksi", kembalikan_koleksi),
    }

    while True:
        print(f"\n=== {perpus.nama} ===")
        for kunci, (judul_menu, _) in menu.items():
            print(f"{kunci}. {judul_menu}")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()

        if pilihan == "0":
            print("Terima kasih. Sampai jumpa!")
            break
        if pilihan in menu:
            menu[pilihan][1](perpus)
        else:
            print("  Menu tidak tersedia.")


if __name__ == "__main__":
    main()
