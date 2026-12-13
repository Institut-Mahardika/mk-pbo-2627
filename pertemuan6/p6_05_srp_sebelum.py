# p6_05_srp_sebelum.py
# Contoh MELANGGAR Single Responsibility Principle (SRP):
# satu class mengurus data belanja, hitungan, tampilan, dan file.


class Kasir:
    def __init__(self):
        self.barang = []                          # tugas 1: data

    def tambah(self, nama, harga, jumlah):
        self.barang.append((nama, harga, jumlah))

    def total(self):                              # tugas 2: hitungan
        return sum(h * j for _, h, j in self.barang)

    def cetak_struk(self):                        # tugas 3: tampilan
        baris = ["===== STRUK KOPERASI ====="]
        for nama, harga, jumlah in self.barang:
            baris.append(f"{nama:<12} {jumlah} x {harga:>6}")
        baris.append(f"{'TOTAL':<12} {self.total():>12}")
        teks = "\n".join(baris)
        print(teks)
        return teks

    def simpan(self, nama_file):                  # tugas 4: file
        with open(nama_file, "w", encoding="utf-8") as f:
            f.write(self.cetak_struk())


k = Kasir()
k.tambah("Kopi Susu", 8000, 2)
k.tambah("Roti Bakar", 12000, 1)
k.simpan("struk_sebelum.txt")
# Class Kasir punya EMPAT alasan untuk berubah: data, hitungan,
# tampilan struk, dan cara penyimpanan. Perhatikan juga: simpan()
# ikut mencetak ke layar karena keduanya saling menempel.
