"""kontrak.py - abstract class Layanan beserta class anaknya.

Tanggung jawab: aturan biaya tiap jenis layanan.
Alasan berubah: hanya jika ada jenis layanan baru atau tarif berubah.
"""
from abc import ABC, abstractmethod


class Layanan(ABC):
    """KONTRAK: setiap layanan wajib bisa menghitung biaya."""

    def __init__(self, kode, nama, menit):
        self.__kode = kode
        self.__nama = nama
        self.__menit = menit

    @property
    def kode(self):
        return self.__kode

    @property
    def nama(self):
        return self.__nama

    @property
    def menit(self):
        return self.__menit

    @abstractmethod
    def biaya(self, motor):
        """Wajib diisi class anak: biaya untuk motor tertentu."""

    def keterangan(self, motor):
        """Method biasa: boleh di-override, boleh tidak."""
        return "-"


class GantiOli(Layanan):
    def __init__(self):
        super().__init__("L01", "Ganti Oli", 15)
        self.__harga_botol = 55000
        self.__jasa = 10000

    def __botol(self, motor):
        return 1 if motor.cc <= 150 else 2

    def biaya(self, motor):
        return self.__botol(motor) * self.__harga_botol + self.__jasa

    def keterangan(self, motor):
        return f"{self.__botol(motor)} botol oli"


class ServisRingan(Layanan):
    def __init__(self):
        super().__init__("L02", "Servis Ringan", 45)

    def biaya(self, motor):
        if motor.cc <= 125:
            return 60000
        if motor.cc <= 250:
            return 85000
        return 120000

    def keterangan(self, motor):
        return "tarif sesuai kelas cc"


class GantiKampas(Layanan):
    def __init__(self):
        super().__init__("L03", "Ganti Kampas Rem", 20)

    def biaya(self, motor):
        return 45000 + 15000             # suku cadang + jasa


# Satu-satunya tempat mendaftarkan layanan (titik OCP).
DAFTAR_LAYANAN = [GantiOli(), ServisRingan(), GantiKampas()]
