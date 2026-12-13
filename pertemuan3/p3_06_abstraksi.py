from abc import ABC, abstractmethod


def rupiah(angka):
    """Format angka menjadi teks Rupiah, contoh: 12000 -> Rp12.000"""
    return f"Rp{angka:,}".replace(",", ".")


class Koleksi(ABC):
    def __init__(self, kode, judul):
        self.kode = kode
        self.judul = judul

    @abstractmethod
    def hitung_denda(self, hari_terlambat):
        """Setiap jenis koleksi WAJIB punya aturan denda sendiri."""

    @abstractmethod
    def jenis(self):
        """Setiap jenis koleksi WAJIB menyebutkan jenisnya."""

    def ringkasan(self, hari):
        # Method biasa (konkret) yang memakai method abstrak
        denda = rupiah(self.hitung_denda(hari))
        return f"{self.jenis()} '{self.judul}': {hari} hari = {denda}"


class Buku(Koleksi):
    def hitung_denda(self, hari_terlambat):
        return hari_terlambat * 1000

    def jenis(self):
        return "Buku"


class Majalah(Koleksi):
    def hitung_denda(self, hari_terlambat):
        return hari_terlambat * 500

    def jenis(self):
        return "Majalah"


print(Buku("B001", "Laskar Pelangi").ringkasan(3))
print(Majalah("M001", "Info Komputer").ringkasan(3))

# Abstract class tidak boleh dibuat object-nya secara langsung
try:
    k = Koleksi("K001", "Koleksi Misterius")
except TypeError as e:
    print("TypeError:", e)
