# p9_09_object_json.py
# Serialisasi object: object -> dict -> JSON, lalu kebalikannya.

import json
from pathlib import Path


class Buku:
    def __init__(self, kode, judul, penulis, tahun, stok=1):
        self.kode = kode.upper()
        self.judul = judul
        self.penulis = penulis
        self.tahun = int(tahun)
        self.__stok = 0
        self.ubah_stok(stok)

    @property
    def stok(self):
        return self.__stok

    def ubah_stok(self, jumlah):
        if jumlah < 0:
            raise ValueError("Stok tidak boleh negatif")
        self.__stok = jumlah

    def to_dict(self):
        """Object -> dict yang hanya berisi tipe data JSON."""
        return {
            "kode": self.kode,
            "judul": self.judul,
            "penulis": self.penulis,
            "tahun": self.tahun,
            "stok": self.__stok,
        }

    @classmethod
    def from_dict(cls, data):
        """dict -> object baru (validasi tetap lewat __init__)."""
        return cls(data["kode"], data["judul"], data["penulis"],
                   data["tahun"], data.get("stok", 1))

    def __str__(self):
        return (f"[{self.kode}] {self.judul} - {self.penulis} "
                f"({self.tahun}), stok {self.__stok}")


katalog = [
    Buku("B001", "Laskar Pelangi", "Andrea Hirata", 2005, 3),
    Buku("B002", "Bumi Manusia", "Pramoedya A. Toer", 1980, 2),
    Buku("B003", "Dilan | Dia adalah Dilanku", "Pidi Baiq", 2014),
]

# 0) Object buatan sendiri tidak bisa langsung diubah ke JSON
try:
    json.dumps(katalog[0])
except TypeError as e:
    print("TypeError:", e)
print("Isi vars(katalog[0]):", vars(katalog[0]))

# 1) Simpan: list object -> list dict -> file JSON
berkas = Path("katalog_buku.json")
with berkas.open("w", encoding="utf-8") as f:
    json.dump([b.to_dict() for b in katalog], f, indent=2,
              ensure_ascii=False)
print(f"{len(katalog)} buku disimpan ke {berkas}")

# 2) Muat: file JSON -> list dict -> list object
with berkas.open(encoding="utf-8") as f:
    hasil = [Buku.from_dict(d) for d in json.load(f)]
for buku in hasil:
    print(" ", buku)

# 3) Uji bolak-balik (round trip): data harus sama persis
assert [b.to_dict() for b in hasil] == [b.to_dict() for b in katalog]
print("Uji round trip lulus: data sebelum dan sesudah sama.")
