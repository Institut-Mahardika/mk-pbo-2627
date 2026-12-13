# p9_10_polimorfik_json.py
# Menyimpan object dari beberapa class anak ke satu file JSON.

import json
from abc import ABC, abstractmethod
from pathlib import Path


def rupiah(angka):
    return f"Rp{angka:,}".replace(",", ".")


class Koleksi(ABC):
    def __init__(self, kode, judul, tahun):
        self.kode = kode.upper()
        self.judul = judul
        self.tahun = int(tahun)

    @abstractmethod
    def hitung_denda(self, hari_terlambat):
        pass

    def to_dict(self):
        return {"jenis": type(self).__name__, "kode": self.kode,
                "judul": self.judul, "tahun": self.tahun}


class Buku(Koleksi):
    def __init__(self, kode, judul, tahun, penulis):
        super().__init__(kode, judul, tahun)
        self.penulis = penulis

    def hitung_denda(self, hari_terlambat):
        return hari_terlambat * 1000

    def to_dict(self):
        data = super().to_dict()
        data["penulis"] = self.penulis
        return data

    @classmethod
    def from_dict(cls, d):
        return cls(d["kode"], d["judul"], d["tahun"], d["penulis"])


class Majalah(Koleksi):
    def __init__(self, kode, judul, tahun, edisi):
        super().__init__(kode, judul, tahun)
        self.edisi = edisi

    def hitung_denda(self, hari_terlambat):
        return hari_terlambat * 500

    def to_dict(self):
        data = super().to_dict()
        data["edisi"] = self.edisi
        return data

    @classmethod
    def from_dict(cls, d):
        return cls(d["kode"], d["judul"], d["tahun"], d["edisi"])


# Peta nama jenis -> class, dipakai saat membaca ulang
JENIS = {"Buku": Buku, "Majalah": Majalah}


def koleksi_dari_dict(data):
    kelas = JENIS[data["jenis"]]
    return kelas.from_dict(data)


semua = [
    Buku("B001", "Laskar Pelangi", 2005, "Andrea Hirata"),
    Majalah("M001", "Info Komputer", 2024, "Edisi 07"),
]
berkas = Path("koleksi.json")
teks = json.dumps([k.to_dict() for k in semua], indent=2)
berkas.write_text(teks, encoding="utf-8")
print(berkas.read_text(encoding="utf-8"))

dimuat = [koleksi_dari_dict(d)
          for d in json.loads(berkas.read_text(encoding="utf-8"))]
for k in dimuat:
    denda = rupiah(k.hitung_denda(3))
    print(f"{type(k).__name__:8} {k.judul:15} denda 3 hari: {denda}")
