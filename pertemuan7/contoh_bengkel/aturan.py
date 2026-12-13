"""aturan.py - aturan bisnis bengkel.

Tanggung jawab: mencari layanan, membuka dan menyelesaikan pesanan.
Alasan berubah: hanya jika prosedur bengkel berubah.
"""
from kontrak import Layanan
from models import PesananServis


class Bengkel:
    def __init__(self, nama, daftar_layanan):
        self.__nama = nama
        self.__katalog = {}
        for layanan in daftar_layanan:
            self.daftarkan(layanan)
        self.__riwayat = []

    @property
    def nama(self):
        return self.__nama

    @property
    def riwayat(self):
        return tuple(self.__riwayat)

    def daftarkan(self, layanan):
        if not isinstance(layanan, Layanan):
            raise TypeError("Harus turunan class Layanan.")
        self.__katalog[layanan.kode] = layanan

    def semua_layanan(self):
        return list(self.__katalog.values())

    def cari(self, kode):
        kode = kode.strip().upper()
        if kode not in self.__katalog:
            raise ValueError(f"Kode layanan {kode} tidak ditemukan.")
        return self.__katalog[kode]

    def buka_pesanan(self, motor):
        return PesananServis(motor)

    def selesaikan(self, pesanan):
        if pesanan.kosong():
            raise ValueError("Pesanan belum berisi layanan.")
        self.__riwayat.append(pesanan)
        return pesanan

    def pendapatan(self):
        return sum(p.total() for p in self.__riwayat)
