"""aturan.py - aturan bisnis (Single Responsibility).

TODO 6: ganti nama Pengelola sesuai studi kasus, misalnya
        Laundry, Apotek, atau Arena. Jangan menaruh print() di sini.
"""
from kontrak import Kontrak


class Pengelola:
    def __init__(self, nama, daftar_jenis):
        self.__nama = nama
        self.__katalog = {}
        for jenis in daftar_jenis:
            self.daftarkan(jenis)
        self.__riwayat = []

    @property
    def nama(self):
        return self.__nama

    @property
    def riwayat(self):
        return tuple(self.__riwayat)

    def daftarkan(self, jenis):
        if not isinstance(jenis, Kontrak):
            raise TypeError("Harus turunan class Kontrak.")
        self.__katalog[jenis.kode] = jenis

    def semua_jenis(self):
        return list(self.__katalog.values())

    def cari(self, kode):
        kode = kode.strip().upper()
        if kode not in self.__katalog:
            raise ValueError(f"Kode {kode} tidak ditemukan.")
        return self.__katalog[kode]

    def proses(self, data, jenis):
        hasil = jenis.hitung(data)          # polimorfik
        self.__riwayat.append((data, jenis, hasil))
        return hasil
