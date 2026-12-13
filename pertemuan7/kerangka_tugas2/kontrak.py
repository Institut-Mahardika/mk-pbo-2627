"""kontrak.py - abstract class dan class anaknya.

Pilar: abstraksi, pewarisan, polimorfisme. Prinsip: Open/Closed.
TODO 3: ganti nama Kontrak dan method hitung() sesuai studi kasus.
TODO 4: buat minimal TIGA class anak dengan perilaku BERBEDA.
"""
from abc import ABC, abstractmethod


class Kontrak(ABC):
    def __init__(self, kode, nama):
        self.__kode = kode
        self.__nama = nama

    @property
    def kode(self):
        return self.__kode

    @property
    def nama(self):
        return self.__nama

    @abstractmethod
    def hitung(self, data):
        """Wajib diisi setiap class anak."""


class JenisA(Kontrak):
    def __init__(self):
        super().__init__("A01", "Jenis A")

    def hitung(self, data):
        return data.jumlah * 1000


class JenisB(Kontrak):
    def __init__(self):
        super().__init__("B01", "Jenis B")

    def hitung(self, data):
        return data.jumlah * 1500 + 2000


# TODO 5: tambahkan class anak ketiga di sini.


# Satu-satunya tempat mendaftarkan jenis (titik OCP).
DAFTAR_JENIS = [JenisA(), JenisB()]
