from abc import ABC, abstractmethod


class Koleksi(ABC):
    """Abstract class: induk semua jenis koleksi."""

    def __init__(self, kode, judul, tahun):
        self.kode = kode.upper()
        self.judul = judul
        self.tahun = tahun
        self.__tersedia = True  # enkapsulasi (private)

    @property
    def tersedia(self):
        return self.__tersedia

    def pinjam(self):
        if not self.__tersedia:
            return False
        self.__tersedia = False
        return True

    def kembalikan(self):
        self.__tersedia = True

    @abstractmethod
    def jenis(self):
        pass

    @abstractmethod
    def hitung_denda(self, hari_terlambat):
        pass

    @abstractmethod
    def keterangan(self):
        pass

    def ke_baris(self):
        """Data object dalam bentuk list, untuk ditampilkan di tabel."""
        status = "Tersedia" if self.__tersedia else "Dipinjam"
        return [
            self.kode,
            self.jenis(),
            self.judul,
            self.tahun,
            self.keterangan(),
            status,
        ]


class Buku(Koleksi):  # pewarisan
    def __init__(self, kode, judul, tahun, penulis):
        super().__init__(kode, judul, tahun)
        self.penulis = penulis

    def jenis(self):
        return "Buku"

    def hitung_denda(self, hari_terlambat):  # polimorfisme
        return hari_terlambat * 1000

    def keterangan(self):
        return self.penulis


class Majalah(Koleksi):
    def __init__(self, kode, judul, tahun, edisi):
        super().__init__(kode, judul, tahun)
        self.edisi = edisi

    def jenis(self):
        return "Majalah"

    def hitung_denda(self, hari_terlambat):
        return hari_terlambat * 500

    def keterangan(self):
        return f"Edisi {self.edisi}"


class Perpustakaan:
    """Mengelola kumpulan koleksi (belum disimpan ke file)."""

    def __init__(self, nama):
        self.nama = nama
        self.__koleksi = []

    def tambah(self, koleksi):
        if self.cari(koleksi.kode):
            raise ValueError(f"Kode {koleksi.kode} sudah dipakai.")
        self.__koleksi.append(koleksi)

    def cari(self, kode):
        for item in self.__koleksi:
            if item.kode == kode.upper():
                return item
        return None

    def semua(self):
        return list(self.__koleksi)  # salinan, bukan aslinya
