# latihan3_laporan_nilai.py
# Latihan 3: hasil refaktor Single Responsibility dari class LaporanNilai.
# Tampilan layar dan isi nilai_pbo.csv sama persis dengan program awal.
#
# Pembagian tanggung jawab:
#   DataNilai        : menyimpan nilai dan menghitung rata-rata
#   KonversiHuruf    : aturan konversi angka ke huruf
#   TampilanLaporan  : mencetak laporan ke layar
#   EksporCsv        : menulis laporan ke file CSV


class DataNilai:
    """Menyimpan nilai per mahasiswa dan menghitung rata-ratanya."""

    def __init__(self, mata_kuliah):
        self.mata_kuliah = mata_kuliah
        self.__nilai = {}

    def tambah(self, nama, angka):
        if not 0 <= angka <= 100:
            raise ValueError("Nilai harus 0 sampai 100.")
        self.__nilai[nama] = angka

    @property
    def nilai(self):
        return dict(self.__nilai)          # salinan, tidak bisa diubah luar

    def rata_rata(self):
        return sum(self.__nilai.values()) / len(self.__nilai)


class KonversiHuruf:
    """Mengubah angka nilai menjadi huruf mutu sesuai aturan penilaian."""

    BATAS = [(85, "A"), (70, "B"), (55, "C")]

    def huruf(self, angka):
        for batas, huruf in self.BATAS:
            if angka >= batas:
                return huruf
        return "D"


class TampilanLaporan:
    """Menampilkan laporan nilai ke layar."""

    def __init__(self, konversi):
        self.__konversi = konversi

    def cetak(self, data):
        print(f"Laporan Nilai {data.mata_kuliah}")
        for nama, angka in data.nilai.items():
            print(f"  {nama:<8} {angka:>3}  {self.__konversi.huruf(angka)}")
        print(f"  Rata-rata: {data.rata_rata():.1f}")


class EksporCsv:
    """Menyimpan data nilai ke file CSV."""

    def __init__(self, konversi):
        self.__konversi = konversi

    def simpan(self, data, nama_file):
        with open(nama_file, "w", encoding="utf-8") as f:
            f.write("nama,nilai,huruf\n")
            for nama, angka in data.nilai.items():
                f.write(f"{nama},{angka},{self.__konversi.huruf(angka)}\n")


if __name__ == "__main__":
    data = DataNilai("PBO")
    data.tambah("Budi", 88)
    data.tambah("Siti", 76)
    data.tambah("Dodi", 54)

    konversi = KonversiHuruf()
    TampilanLaporan(konversi).cetak(data)
    EksporCsv(konversi).simpan(data, "nilai_pbo.csv")
