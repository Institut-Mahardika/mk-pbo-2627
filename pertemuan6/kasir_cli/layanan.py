# kasir_cli/layanan.py
# Aturan kerja (service): Katalog barang dan Kasir.

from models import Transaksi
from pembayaran import MetodePembayaran


class Katalog:
    def __init__(self):
        self.__barang = {}

    def tambah(self, barang):
        self.__barang[barang.kode] = barang

    def cari(self, kode):
        kunci = kode.strip().upper()
        if kunci not in self.__barang:
            raise ValueError(f"Kode {kunci} tidak ada di katalog.")
        return self.__barang[kunci]

    @property
    def semua(self):
        return tuple(self.__barang.values())


class Kasir:
    def __init__(self):
        self.__riwayat = []

    def checkout(self, keranjang, metode):
        if keranjang.kosong():
            raise ValueError("Keranjang masih kosong.")
        if not isinstance(metode, MetodePembayaran):
            raise TypeError("Metode pembayaran tidak dikenal.")
        trx = Transaksi(keranjang.isi, metode)
        self.__riwayat.append(trx)
        keranjang.kosongkan()
        return trx

    @property
    def riwayat(self):
        return tuple(self.__riwayat)
