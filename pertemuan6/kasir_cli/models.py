# kasir_cli/models.py
# Data inti: Barang, Keranjang, dan Transaksi.

from datetime import datetime


def rupiah(angka):
    return f"Rp{angka:,}".replace(",", ".")


class Barang:
    def __init__(self, kode, nama, harga):
        self.__kode = kode.strip().upper()
        self.__nama = nama.strip()
        self.harga = harga                         # lewat setter

    @property
    def kode(self):
        return self.__kode

    @property
    def nama(self):
        return self.__nama

    @property
    def harga(self):
        return self.__harga

    @harga.setter
    def harga(self, nilai):
        if not isinstance(nilai, int) or nilai <= 0:
            raise ValueError("Harga harus bilangan bulat lebih dari 0.")
        self.__harga = nilai


class Keranjang:
    def __init__(self):
        self.__isi = {}                            # kode: (barang, jml)

    def tambah(self, barang, jumlah):
        if jumlah < 1:
            raise ValueError("Jumlah minimal 1.")
        _, lama = self.__isi.get(barang.kode, (barang, 0))
        self.__isi[barang.kode] = (barang, lama + jumlah)

    @property
    def isi(self):
        return tuple(self.__isi.values())          # salinan

    def subtotal(self):
        return sum(b.harga * j for b, j in self.__isi.values())

    def kosong(self):
        return not self.__isi

    def kosongkan(self):
        self.__isi.clear()


class Transaksi:
    __nomor_terakhir = 0                           # milik class

    def __init__(self, isi, metode):
        Transaksi.__nomor_terakhir += 1
        self.__nomor = f"TRX-{Transaksi.__nomor_terakhir:03d}"
        self.__waktu = datetime.now()
        self.__isi = isi
        self.__metode = metode.nama
        self.__subtotal = sum(b.harga * j for b, j in isi)
        self.__admin = metode.biaya_admin(self.__subtotal)

    @property
    def nomor(self):
        return self.__nomor

    @property
    def waktu(self):
        return self.__waktu

    @property
    def isi(self):
        return self.__isi

    @property
    def metode(self):
        return self.__metode

    @property
    def subtotal(self):
        return self.__subtotal

    @property
    def admin(self):
        return self.__admin

    @property
    def total(self):
        return self.__subtotal + self.__admin
