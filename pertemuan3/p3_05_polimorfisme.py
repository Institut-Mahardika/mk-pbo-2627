def rupiah(angka):
    """Format angka menjadi teks Rupiah, contoh: 12000 -> Rp12.000"""
    return f"Rp{angka:,}".replace(",", ".")


class Koleksi:
    def __init__(self, kode, judul):
        self.kode = kode
        self.judul = judul

    def hitung_denda(self, hari_terlambat):
        return 0


class Buku(Koleksi):
    def hitung_denda(self, hari_terlambat):
        return hari_terlambat * 1000  # Rp1.000 per hari


class Majalah(Koleksi):
    def hitung_denda(self, hari_terlambat):
        return hari_terlambat * 500  # Rp500 per hari


class DVD(Koleksi):
    def hitung_denda(self, hari_terlambat):
        denda = hari_terlambat * 2000  # Rp2.000 per hari
        return min(denda, 20000)  # maksimal Rp20.000


daftar = [
    Buku("B001", "Laskar Pelangi"),
    Majalah("M001", "Majalah Info Komputer"),
    DVD("D001", "Dokumenter Sejarah Cirebon"),
]

hari = 12
print(f"Denda keterlambatan {hari} hari:")
for item in daftar:
    # Satu baris perintah yang sama untuk semua jenis koleksi
    denda = item.hitung_denda(hari)
    jenis = type(item).__name__
    print(f"- {jenis:<8} {item.judul:<28} {rupiah(denda):>9}")
