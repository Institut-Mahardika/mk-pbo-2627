class Produk:
    def __init__(self, kode, nama, harga, stok=0):
        self.__kode = kode
        self.nama = nama  # lewat setter
        self.harga = harga  # lewat setter
        self.__stok = 0
        if stok > 0:
            self.tambah_stok(stok)

    @property
    def kode(self): ...

    # lengkapi property nama, harga, stok, dan nilai_persediaan
    # lengkapi method tambah_stok() dan jual()


p1 = Produk("P001", "Buku Tulis", 5000, 20)
print(p1.nama, p1.harga, p1.stok, p1.nilai_persediaan)
