class Koleksi:
    """Class induk (parent/superclass) untuk semua koleksi."""

    def __init__(self, kode, judul, tahun):
        self.kode = kode
        self.judul = judul
        self.tahun = tahun
        self.tersedia = True

    def info(self):
        status = "Tersedia" if self.tersedia else "Dipinjam"
        return f"[{self.kode}] {self.judul} ({self.tahun}) | {status}"

    def pinjam(self):
        if not self.tersedia:
            print(f"Maaf, '{self.judul}' sedang dipinjam.")
            return
        self.tersedia = False
        print(f"'{self.judul}' berhasil dipinjam.")


class Buku(Koleksi):
    """Class anak (child/subclass): Buku ADALAH Koleksi."""

    def __init__(self, kode, judul, tahun, penulis):
        super().__init__(kode, judul, tahun)  # constructor induk
        self.penulis = penulis  # atribut tambahan

    def info(self):  # method overriding
        return super().info() + f" | Penulis: {self.penulis}"


class Majalah(Koleksi):
    def __init__(self, kode, judul, tahun, edisi):
        super().__init__(kode, judul, tahun)
        self.edisi = edisi

    def info(self):
        return super().info() + f" | Edisi: {self.edisi}"


b = Buku("B001", "Laskar Pelangi", 2005, "Andrea Hirata")
m = Majalah("M001", "Majalah Info Komputer", 2026, "September")

print(b.info())
print(m.info())
m.pinjam()  # method pinjam() diwarisi dari Koleksi
print(m.info())

print(isinstance(b, Buku))  # True
print(isinstance(b, Koleksi))  # True: Buku adalah Koleksi
print(isinstance(b, Majalah))  # False
print(issubclass(Majalah, Koleksi))
