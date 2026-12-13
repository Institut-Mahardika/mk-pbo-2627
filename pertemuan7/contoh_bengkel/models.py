"""models.py - data inti: Motor dan PesananServis.

Tanggung jawab: menyimpan dan menjaga data (enkapsulasi).
Alasan berubah: hanya jika bentuk data berubah.
"""
from datetime import datetime


def rupiah(nilai):
    """Format angka menjadi teks rupiah, contoh 55000 -> Rp55.000."""
    return f"Rp{nilai:,.0f}".replace(",", ".")


class Motor:
    """Motor pelanggan. Plat dan cc dijaga oleh setter."""

    def __init__(self, plat, merek, cc):
        self.plat = plat              # lewat setter, langsung dicek
        self.__merek = merek.strip().title() or "-"
        self.cc = cc                  # lewat setter

    @property
    def plat(self):
        return self.__plat

    @plat.setter
    def plat(self, nilai):
        teks = " ".join(str(nilai).upper().split())
        if len(teks) < 4 or not any(c.isdigit() for c in teks):
            raise ValueError("Plat tidak valid. Contoh: E 1234 AB")
        self.__plat = teks

    @property
    def merek(self):
        return self.__merek

    @property
    def cc(self):
        return self.__cc

    @cc.setter
    def cc(self, nilai):
        if not isinstance(nilai, int) or not 50 <= nilai <= 1000:
            raise ValueError("cc harus bilangan bulat 50 sampai 1000.")
        self.__cc = nilai

    def __str__(self):
        return f"{self.plat} ({self.merek} {self.cc} cc)"


class PesananServis:
    """Satu kunjungan servis: satu motor, beberapa layanan."""

    __nomor_terakhir = 0              # milik class, dipakai bersama

    def __init__(self, motor):
        PesananServis.__nomor_terakhir += 1
        self.__nomor = f"SRV-{PesananServis.__nomor_terakhir:03d}"
        self.__motor = motor
        self.__layanan = []
        self.__waktu = datetime.now()

    @property
    def nomor(self):
        return self.__nomor

    @property
    def motor(self):
        return self.__motor

    @property
    def waktu(self):
        return self.__waktu

    @property
    def daftar_layanan(self):
        return tuple(self.__layanan)  # salinan, tidak bisa diubah

    def tambah(self, layanan):
        if layanan in self.__layanan:
            raise ValueError(f"{layanan.nama} sudah ada di pesanan.")
        self.__layanan.append(layanan)

    def kosong(self):
        return len(self.__layanan) == 0

    def total(self):
        # POLIMORFISME: tiap layanan menghitung biayanya sendiri
        return sum(x.biaya(self.__motor) for x in self.__layanan)

    def total_menit(self):
        return sum(x.menit for x in self.__layanan)
