# kasir_cli/pembayaran.py
# Metode pembayaran: abstraksi, polimorfisme, dan Open/Closed.
# Angka biaya admin hanya contoh untuk latihan.
#
# Latihan 2 (Open/Closed): menambah metode KartuDebit.
# File yang diubah: pembayaran.py saja (models.py, layanan.py, struk.py,
#   dan main.py tidak disentuh).
# Baris lama yang diubah: satu baris, yaitu DAFTAR_METODE (ditambah
#   KartuDebit() di akhir list). Selebihnya hanya menambah class baru.

from abc import ABC, abstractmethod


class MetodePembayaran(ABC):
    """Kontrak untuk semua metode pembayaran."""

    nama = "-"

    @abstractmethod
    def biaya_admin(self, jumlah):
        """Biaya tambahan untuk jumlah belanja tertentu."""

    def petunjuk(self):
        return "Ikuti instruksi dari kasir."

    def total(self, jumlah):
        return jumlah + self.biaya_admin(jumlah)


class Tunai(MetodePembayaran):
    nama = "Tunai"

    def biaya_admin(self, jumlah):
        return 0

    def petunjuk(self):
        return "Serahkan uang tunai ke kasir."


class TransferBank(MetodePembayaran):
    nama = "Transfer Bank"

    def biaya_admin(self, jumlah):
        return 2500

    def petunjuk(self):
        return "Transfer ke rekening koperasi, tunjukkan bukti."


class EWallet(MetodePembayaran):
    nama = "E-Wallet"

    def biaya_admin(self, jumlah):
        return round(jumlah * 0.015)

    def petunjuk(self):
        return "Konfirmasi pembayaran di aplikasi e-wallet."


class Qris(MetodePembayaran):
    nama = "QRIS"

    def biaya_admin(self, jumlah):
        return round(jumlah * 0.007)

    def petunjuk(self):
        return "Pindai kode QR di meja kasir."


class KartuDebit(MetodePembayaran):
    nama = "Kartu Debit"

    def biaya_admin(self, jumlah):
        return 1000

    def petunjuk(self):
        return "Masukkan kartu ke mesin EDC dan ketik PIN."


# Satu-satunya tempat yang disentuh saat menambah metode baru.
DAFTAR_METODE = [Tunai(), TransferBank(), EWallet(), Qris(), KartuDebit()]
