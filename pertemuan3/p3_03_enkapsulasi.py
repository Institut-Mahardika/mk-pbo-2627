def rupiah(angka):
    """Format angka menjadi teks Rupiah, contoh: 12000 -> Rp12.000"""
    return f"Rp{angka:,}".replace(",", ".")


class Anggota:
    def __init__(self, nim, nama, email):
        self.nim = nim  # public: bebas diakses
        self._email = email  # protected: "tolong jangan diakses
        #  langsung dari luar" (konvensi)
        self.__denda = 0  # private: disembunyikan
        self.nama = nama  # lewat setter @nama.setter di bawah

    # ----- Gaya 1: getter dan setter berupa method biasa -----
    def get_denda(self):
        return self.__denda

    def tambah_denda(self, jumlah):
        if jumlah <= 0:
            print("Gagal: jumlah denda harus lebih dari 0.")
            return
        self.__denda += jumlah

    def bayar_denda(self, jumlah):
        if jumlah > self.__denda:
            print(f"Gagal: pembayaran melebihi denda " f"({rupiah(self.__denda)}).")
            return
        self.__denda -= jumlah
        print(f"Pembayaran {rupiah(jumlah)} diterima.")

    # ----- Gaya 2: @property (gaya khas Python) -----
    @property
    def nama(self):
        return self._nama

    @nama.setter
    def nama(self, nilai):
        if not nilai.strip():
            raise ValueError("Nama tidak boleh kosong.")
        self._nama = nilai.strip().title()

    @property
    def denda(self):
        # Read-only: tidak ada setter, jadi tidak bisa diubah langsung
        return self.__denda


a1 = Anggota("2301010001", "  siti aminah ", "siti@example.com")
print("Nama :", a1.nama)  # setter merapikan spasi dan kapital
a1.tambah_denda(3000)
a1.tambah_denda(-500)
print("Denda:", a1.get_denda())
a1.bayar_denda(5000)
a1.bayar_denda(2000)
print("Denda:", a1.denda)

# Akses langsung ke atribut private akan gagal:
try:
    print(a1.__denda)
except AttributeError as e:
    print("AttributeError:", e)

# Mengubah property read-only juga akan gagal:
try:
    a1.denda = 0
except AttributeError as e:
    print("AttributeError:", e)
