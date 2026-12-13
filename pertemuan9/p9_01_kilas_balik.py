# p9_01_kilas_balik.py
# Kilas balik Pertemuan 3: class, object, constructor, enkapsulasi.


class Buku:
    """Cetak biru (blueprint) untuk object buku."""

    def __init__(self, kode, judul, penulis, tahun, stok=1):
        self.kode = kode.upper()
        self.judul = judul
        self.penulis = penulis
        self.tahun = tahun
        self.__stok = 0                # private (enkapsulasi)
        self.ubah_stok(stok)

    @property
    def stok(self):
        return self.__stok

    def ubah_stok(self, jumlah):
        if jumlah < 0:
            raise ValueError("Stok tidak boleh negatif")
        self.__stok = jumlah

    def __str__(self):
        return (f"[{self.kode}] {self.judul} - {self.penulis} "
                f"({self.tahun}), stok {self.__stok}")


buku1 = Buku("b001", "Laskar Pelangi", "Andrea Hirata", 2005, 3)
buku2 = Buku("B002", "Bumi Manusia", "Pramoedya A. Toer", 1980)
print(buku1)
print(buku2)

buku2.ubah_stok(5)
print("Stok buku2 setelah diubah:", buku2.stok)
