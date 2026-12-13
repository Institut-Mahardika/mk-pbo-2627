"""kontrak.py - abstract class layanan dan jenis-jenisnya.

Pilar: abstraksi, pewarisan, polimorfisme. Prinsip: Open/Closed.
Menambah layanan baru cukup menulis class anak dan mendaftarkannya
di DAFTAR_LAYANAN.
"""
from abc import ABC, abstractmethod


class Layanan(ABC):
    """Kontrak semua layanan laundry: wajib bisa menghitung biaya."""

    def __init__(self, kode, nama, hari_selesai):
        if hari_selesai < 1:
            raise ValueError("Estimasi selesai minimal 1 hari.")
        self.__kode = kode
        self.__nama = nama
        self.__hari_selesai = hari_selesai

    @property
    def kode(self):
        return self.__kode

    @property
    def nama(self):
        return self.__nama

    @property
    def hari_selesai(self):
        return self.__hari_selesai

    @abstractmethod
    def biaya(self, cucian):
        """Biaya (Rupiah, bilangan bulat) untuk sebuah cucian."""

    def keterangan(self):
        return "Tarif per kg."


class CuciKering(Layanan):
    TARIF_PER_KG = 6000

    def __init__(self):
        super().__init__("L01", "Cuci Kering", 2)

    def biaya(self, cucian):
        return round(cucian.berat_kg * self.TARIF_PER_KG)


class CuciSetrika(Layanan):
    TARIF_PER_KG = 8000

    def __init__(self):
        super().__init__("L02", "Cuci Setrika", 3)

    def biaya(self, cucian):
        return round(cucian.berat_kg * self.TARIF_PER_KG)

    def keterangan(self):
        return "Tarif per kg, sudah termasuk setrika dan lipat."


class CuciKilat(Layanan):
    TARIF_PER_KG = 12000
    MINIMAL_KG = 2

    def __init__(self):
        super().__init__("L03", "Cuci Kilat", 1)

    def biaya(self, cucian):
        berat_tagih = max(cucian.berat_kg, self.MINIMAL_KG)
        return round(berat_tagih * self.TARIF_PER_KG)

    def keterangan(self):
        return f"Tarif per kg, minimal {self.MINIMAL_KG} kg."


class CuciSelimut(Layanan):             # BARU: class anak keempat
    def __init__(self):
        super().__init__("L04", "Cuci Selimut", 2)

    def biaya(self, cucian):
        return 30000 if cucian.berat_kg <= 3 else 45000

    def keterangan(self):
        return "Tarif per selimut: Rp30.000 (sampai 3 kg), Rp45.000."


# Satu-satunya tempat mendaftarkan layanan (titik OCP).
DAFTAR_LAYANAN = [CuciKering(), CuciSetrika(), CuciKilat(),
                  CuciSelimut()]
