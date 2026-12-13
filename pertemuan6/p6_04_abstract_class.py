# p6_04_abstract_class.py
# Abstraksi dengan abstract class: induk menjadi "kontrak" yang
# wajib dipenuhi setiap class anak.

import textwrap
from abc import ABC, abstractmethod


def rupiah(angka):
    return f"Rp{angka:,}".replace(",", ".")


class MetodePembayaran(ABC):
    """Kontrak: setiap metode WAJIB punya nama dan biaya_admin()."""

    @property
    @abstractmethod
    def nama(self):
        ...

    @abstractmethod
    def biaya_admin(self, jumlah):
        ...

    def total(self, jumlah):                # method konkret (biasa)
        return jumlah + self.biaya_admin(jumlah)


class Tunai(MetodePembayaran):
    @property
    def nama(self):
        return "Tunai"

    def biaya_admin(self, jumlah):
        return 0


class EWallet(MetodePembayaran):
    @property
    def nama(self):
        return "E-Wallet"

    def biaya_admin(self, jumlah):
        return round(jumlah * 0.015)


class TransferBank(MetodePembayaran):       # LUPA menulis biaya_admin()
    @property
    def nama(self):
        return "Transfer Bank"


for kelas in [Tunai, EWallet, MetodePembayaran, TransferBank]:
    try:
        m = kelas()
        total = rupiah(m.total(50000))
        print(f"{kelas.__name__:<16} OK, total {total}")
    except TypeError as e:
        print(f"{kelas.__name__:<16} DITOLAK (TypeError)")
        print(textwrap.fill(str(e), width=60, initial_indent="   ",
                            subsequent_indent="   "))

print("Tunai turunan MetodePembayaran?",
      issubclass(Tunai, MetodePembayaran))
