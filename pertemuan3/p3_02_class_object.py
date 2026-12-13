class Buku:
    """Cetak biru (blueprint) untuk data buku di perpustakaan."""

    # Class attribute: dimiliki bersama oleh SEMUA object Buku
    jumlah_buku = 0

    def __init__(self, kode, judul, penulis, tahun):
        # Constructor: dijalankan otomatis saat object dibuat.
        # Instance attribute: milik masing-masing object.
        self.kode = kode
        self.judul = judul
        self.penulis = penulis
        self.tahun = tahun
        self.tersedia = True
        Buku.jumlah_buku += 1

    def info(self):
        status = "Tersedia" if self.tersedia else "Dipinjam"
        return (
            f"[{self.kode}] {self.judul} - {self.penulis} " f"({self.tahun}) | {status}"
        )

    def pinjam(self):
        if self.tersedia:
            self.tersedia = False
            print(f"Buku '{self.judul}' berhasil dipinjam.")
        else:
            print(f"Maaf, buku '{self.judul}' sedang dipinjam.")

    def kembalikan(self):
        self.tersedia = True
        print(f"Buku '{self.judul}' sudah dikembalikan.")

    def __str__(self):
        # Dipanggil otomatis saat object dicetak dengan print()
        return self.info()


# Membuat object (instansiasi) dari class Buku
buku1 = Buku("B001", "Laskar Pelangi", "Andrea Hirata", 2005)
buku2 = Buku("B002", "Bumi Manusia", "Pramoedya Ananta Toer", 1980)

print(buku1.info())
print(buku2)
print("Jumlah buku yang dibuat:", Buku.jumlah_buku)

print("--- Simulasi peminjaman ---")
buku1.pinjam()
buku1.pinjam()
print(buku1)
buku1.kembalikan()
print(buku1)
