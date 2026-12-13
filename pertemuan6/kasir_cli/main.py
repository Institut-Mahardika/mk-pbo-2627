# kasir_cli/main.py
# Aplikasi Kasir Koperasi Mahasiswa berbasis CLI.
# Jalankan dari dalam folder kasir_cli: python main.py

from tabulate import tabulate

from layanan import Kasir, Katalog
from models import Barang, Keranjang, rupiah
from pembayaran import DAFTAR_METODE
from struk import PencetakStruk


def input_angka(pesan):
    while True:
        try:
            return int(input(pesan))
        except ValueError:
            print("  Input harus berupa angka bulat.")


def lihat_katalog(app):
    semua = app["katalog"].semua
    data = [[b.kode, b.nama, rupiah(b.harga)] for b in semua]
    print(tabulate(data, headers=["Kode", "Nama", "Harga"]))


def tambah_barang(app):
    barang = app["katalog"].cari(input("Kode barang: "))
    jumlah = input_angka("Jumlah     : ")
    app["keranjang"].tambah(barang, jumlah)
    print(f"  {barang.nama} x{jumlah} masuk keranjang.")


def lihat_keranjang(app):
    keranjang = app["keranjang"]
    if keranjang.kosong():
        print("  Keranjang masih kosong.")
        return
    data = [[b.nama, j, rupiah(b.harga * j)] for b, j in keranjang.isi]
    print(tabulate(data, headers=["Nama", "Jml", "Harga"]))
    print(f"  Subtotal: {rupiah(keranjang.subtotal())}")


def bayar(app):
    if app["keranjang"].kosong():
        raise ValueError("Keranjang masih kosong.")
    subtotal = app["keranjang"].subtotal()
    for no, metode in enumerate(DAFTAR_METODE, start=1):
        print(f"  {no}. {metode.nama:<14}"
              f"total {rupiah(metode.total(subtotal))}")
    pilih = input_angka("Pilih metode: ")
    if not 1 <= pilih <= len(DAFTAR_METODE):
        raise ValueError("Nomor metode tidak tersedia.")
    metode = DAFTAR_METODE[pilih - 1]
    trx = app["kasir"].checkout(app["keranjang"], metode)
    print(PencetakStruk().buat(trx))
    print(f"  {metode.petunjuk()}")


def riwayat(app):
    data = [[t.nomor, t.metode, rupiah(t.total)]
            for t in app["kasir"].riwayat]
    if not data:
        print("  Belum ada transaksi.")
        return
    print(tabulate(data, headers=["Nomor", "Metode", "Total"]))


def buat_aplikasi():
    katalog = Katalog()
    for kode, nama, harga in [("K01", "Kopi Susu", 8000),
                              ("K02", "Teh Manis", 5000),
                              ("K03", "Roti Bakar", 12000),
                              ("K04", "Air Mineral", 4000),
                              ("K05", "Buku Tulis", 6000)]:
        katalog.tambah(Barang(kode, nama, harga))
    return {"katalog": katalog, "keranjang": Keranjang(),
            "kasir": Kasir()}


def main():
    app = buat_aplikasi()
    menu = {
        "1": ("Lihat katalog", lihat_katalog),
        "2": ("Tambah ke keranjang", tambah_barang),
        "3": ("Lihat keranjang", lihat_keranjang),
        "4": ("Bayar", bayar),
        "5": ("Riwayat transaksi", riwayat),
    }
    while True:
        print("\n=== Kasir Koperasi Mahasiswa ===")
        for kunci, (judul, _) in menu.items():
            print(f"{kunci}. {judul}")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            print("Terima kasih. Sampai jumpa!")
            break
        if pilihan not in menu:
            print("  Menu tidak tersedia.")
            continue
        try:
            menu[pilihan][1](app)
        except (ValueError, TypeError) as e:
            print(f"  Gagal: {e}")


if __name__ == "__main__":
    main()
