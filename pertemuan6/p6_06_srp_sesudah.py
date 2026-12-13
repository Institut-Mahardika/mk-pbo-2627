# p6_06_srp_sesudah.py
# Sesudah menerapkan SRP: setiap class punya SATU alasan untuk berubah.


class Keranjang:
    """Tanggung jawab: menyimpan barang dan menghitung total."""

    def __init__(self):
        self.__barang = []

    def tambah(self, nama, harga, jumlah):
        if harga <= 0 or jumlah <= 0:
            raise ValueError("Harga dan jumlah harus lebih dari 0.")
        self.__barang.append((nama, harga, jumlah))

    @property
    def barang(self):
        return tuple(self.__barang)

    def total(self):
        return sum(h * j for _, h, j in self.__barang)


class PencetakStruk:
    """Tanggung jawab: mengubah keranjang menjadi teks struk."""

    def buat(self, keranjang):
        baris = ["===== STRUK KOPERASI ====="]
        for nama, harga, jumlah in keranjang.barang:
            baris.append(f"{nama:<12} {jumlah} x {harga:>6}")
        baris.append(f"{'TOTAL':<12} {keranjang.total():>12}")
        return "\n".join(baris)


class PenyimpanStruk:
    """Tanggung jawab: menyimpan teks ke file."""

    def simpan(self, teks, nama_file):
        with open(nama_file, "w", encoding="utf-8") as f:
            f.write(teks)


keranjang = Keranjang()
keranjang.tambah("Kopi Susu", 8000, 2)
keranjang.tambah("Roti Bakar", 12000, 1)

teks = PencetakStruk().buat(keranjang)
print(teks)
PenyimpanStruk().simpan(teks, "struk_sesudah.txt")
print("Tersimpan di struk_sesudah.txt")
