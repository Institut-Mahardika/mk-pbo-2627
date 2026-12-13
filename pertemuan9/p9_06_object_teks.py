# p9_06_object_teks.py
# Menyimpan object ke file teks: satu object = satu baris.

from pathlib import Path

PEMISAH = "|"


class Buku:
    def __init__(self, kode, judul, penulis, tahun, stok=1):
        self.kode = kode.upper()
        self.judul = judul
        self.penulis = penulis
        self.tahun = tahun
        self.stok = stok

    def ke_baris(self):
        """Ubah object menjadi satu baris teks."""
        nilai = [self.kode, self.judul, self.penulis,
                 str(self.tahun), str(self.stok)]
        return PEMISAH.join(nilai)

    @classmethod
    def dari_baris(cls, baris):
        """Buat object baru dari satu baris teks."""
        kode, judul, penulis, tahun, stok = baris.strip().split(PEMISAH)
        return cls(kode, judul, penulis, int(tahun), int(stok))

    def __str__(self):
        return (f"[{self.kode}] {self.judul} ({self.tahun}), "
                f"stok {self.stok}")


katalog = [
    Buku("B001", "Laskar Pelangi", "Andrea Hirata", 2005, 3),
    Buku("B002", "Bumi Manusia", "Pramoedya A. Toer", 1980, 2),
]

berkas = Path("katalog.txt")
with berkas.open("w", encoding="utf-8") as f:
    for buku in katalog:
        f.write(buku.ke_baris() + "\n")
print("Isi katalog.txt:")
print(berkas.read_text(encoding="utf-8"), end="")

with berkas.open(encoding="utf-8") as f:
    hasil = [Buku.dari_baris(b) for b in f if b.strip()]
print("Object hasil membaca ulang:")
for buku in hasil:
    print(" ", buku)
print("Tipe tahun setelah dibaca:", type(hasil[0].tahun).__name__)

# Masalah: bagaimana jika data mengandung karakter pemisah?
aneh = Buku("B003", "Dilan | Dia adalah Dilanku", "Pidi Baiq", 2014)
print("Baris B003:", aneh.ke_baris())
try:
    Buku.dari_baris(aneh.ke_baris())
except ValueError as e:
    print("ValueError:", e)
