# p6_07_ocp.py
# Open/Closed Principle (OCP): class Kasir TERTUTUP untuk diubah,
# tetapi sistem TERBUKA untuk metode pembayaran baru.

from abc import ABC, abstractmethod


def rupiah(angka):
    return f"Rp{angka:,}".replace(",", ".")


class MetodePembayaran(ABC):
    nama = "-"

    @abstractmethod
    def biaya_admin(self, jumlah):
        ...

    def total(self, jumlah):
        return jumlah + self.biaya_admin(jumlah)


class Tunai(MetodePembayaran):
    nama = "Tunai"

    def biaya_admin(self, jumlah):
        return 0


class TransferBank(MetodePembayaran):
    nama = "Transfer Bank"

    def biaya_admin(self, jumlah):
        return 2500


class Kasir:
    """Tidak tahu dan tidak peduli jenis metode pembayarannya."""

    def bayar(self, metode, jumlah):
        if not isinstance(metode, MetodePembayaran):
            raise TypeError("Metode harus turunan MetodePembayaran.")
        total = metode.total(jumlah)
        print(f"  {metode.nama:<14} bayar {rupiah(total)}")


# ---- Fitur baru ditambahkan belakangan, TANPA mengubah Kasir ----
class Qris(MetodePembayaran):
    nama = "QRIS"

    def biaya_admin(self, jumlah):
        return round(jumlah * 0.007)


class EWallet(MetodePembayaran):
    nama = "E-Wallet"

    def biaya_admin(self, jumlah):
        return round(jumlah * 0.015)


kasir = Kasir()
print("Belanja Rp50.000:")
for metode in [Tunai(), TransferBank(), Qris(), EWallet()]:
    kasir.bayar(metode, 50000)

try:
    kasir.bayar("qris", 50000)          # bukan object metode
except TypeError as e:
    print("  Ditolak:", e)
