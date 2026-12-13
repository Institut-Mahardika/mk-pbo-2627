"""aturan.py - aturan bisnis laundry (Single Responsibility).

Tidak ada print() atau input() di file ini.
"""
from kontrak import Layanan


class Nota:
    """Catatan satu transaksi yang tidak dapat diubah."""

    def __init__(self, nomor, cucian, layanan, biaya):
        self.__nomor = nomor
        self.__cucian = cucian
        self.__layanan = layanan
        self.__biaya = biaya

    @property
    def nomor(self):
        return self.__nomor

    @property
    def cucian(self):
        return self.__cucian

    @property
    def layanan(self):
        return self.__layanan

    @property
    def biaya(self):
        return self.__biaya


class Laundry:
    """Mengelola daftar layanan, menerima cucian, dan mencatat nota."""

    def __init__(self, nama, daftar_layanan):
        self.__nama = nama
        self.__katalog = {}
        self.__riwayat = []
        for layanan in daftar_layanan:
            self.daftarkan(layanan)

    @property
    def nama(self):
        return self.__nama

    @property
    def riwayat(self):
        return tuple(self.__riwayat)

    def daftarkan(self, layanan):
        if not isinstance(layanan, Layanan):
            raise TypeError("Yang didaftarkan harus turunan Layanan.")
        if layanan.kode in self.__katalog:
            raise ValueError(f"Kode {layanan.kode} sudah terdaftar.")
        self.__katalog[layanan.kode] = layanan

    def semua_layanan(self):
        return list(self.__katalog.values())

    def cari_layanan(self, kode):
        kunci = kode.strip().upper()
        if kunci not in self.__katalog:
            raise ValueError(f"Kode layanan {kunci} tidak ditemukan.")
        return self.__katalog[kunci]

    def terima(self, cucian, layanan):
        biaya = layanan.biaya(cucian)               # polimorfik
        nomor = f"LDR-{len(self.__riwayat) + 1:03d}"
        nota = Nota(nomor, cucian, layanan, biaya)
        self.__riwayat.append(nota)
        return nota

    def cari_nota(self, nomor):
        kunci = nomor.strip().upper()
        for nota in self.__riwayat:
            if nota.nomor == kunci:
                return nota
        raise ValueError(f"Nota {kunci} tidak ditemukan.")

    def pendapatan(self):
        return sum(nota.biaya for nota in self.__riwayat)
