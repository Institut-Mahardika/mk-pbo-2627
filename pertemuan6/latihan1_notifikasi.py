# latihan1_notifikasi.py
# Latihan 1: Notifikasi Kampus (polimorfisme dan abstraksi).

from abc import ABC, abstractmethod


class Notifikasi(ABC):
    """Kontrak untuk semua saluran notifikasi kampus."""

    def __init__(self, penerima):
        if not penerima.strip():
            raise ValueError("Penerima tidak boleh kosong.")
        self._penerima = penerima.strip()

    @abstractmethod
    def kirim(self, pesan):
        """Mengembalikan teks notifikasi sesuai format saluran."""

    def format_pesan(self, pesan):
        return "[SIBEDA] " + pesan


class Email(Notifikasi):
    def kirim(self, pesan):
        return f"Email ke {self._penerima}: {self.format_pesan(pesan)}"


class Sms(Notifikasi):
    MAKS_KARAKTER = 40

    def kirim(self, pesan):
        isi = self.format_pesan(pesan)[:self.MAKS_KARAKTER]
        return f"SMS ke {self._penerima}: {isi}"


class WhatsApp(Notifikasi):
    def kirim(self, pesan):
        return f"WA ke {self._penerima}: *{self.format_pesan(pesan)}*"


if __name__ == "__main__":
    pesan = "Tugas 2 dikumpulkan Minggu ke-7"
    daftar = [
        Email("budi@kampus.ac.id"),
        Sms("081200000001"),
        WhatsApp("081200000002"),
    ]
    for notif in daftar:               # satu perulangan, tanpa if
        print(notif.kirim(pesan))

    for aksi in (lambda: Notifikasi("x"), lambda: Email(" ")):
        try:
            aksi()
        except (TypeError, ValueError) as e:
            print("Ditolak:", type(e).__name__)
