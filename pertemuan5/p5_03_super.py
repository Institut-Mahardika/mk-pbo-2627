# p5_03_super.py
# Constructor class anak: panggil super().__init__(...) lebih dulu,
# baru tambahkan attribute khusus milik class anak.


class Civitas:
    def __init__(self, nama, nomor_induk):
        print("   2) Civitas.__init__ mengisi nama dan nomor induk")
        self.nama = nama
        self.__nomor_induk = nomor_induk

    @property
    def nomor_induk(self):
        return self.__nomor_induk

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        if not nilai.strip():
            raise ValueError("Nama tidak boleh kosong.")
        self.__nama = nilai.strip().title()


class Mahasiswa(Civitas):
    def __init__(self, nama, nim, prodi, semester=1):
        print("   1) Mahasiswa.__init__ dimulai")
        super().__init__(nama, nim)      # bagian milik induk
        print("   3) kembali ke Mahasiswa.__init__")
        self.prodi = prodi               # attribute khusus anak
        self.semester = semester         # lewat setter milik anak

    @property
    def semester(self):
        return self.__semester

    @semester.setter
    def semester(self, nilai):
        if not isinstance(nilai, int) or not 1 <= nilai <= 14:
            raise ValueError("Semester harus angka 1 sampai 14.")
        self.__semester = nilai


class Dosen(Civitas):
    def __init__(self, nama, nidn, bidang):
        super().__init__(nama, nidn)
        self.bidang = bidang


print("Membuat object Mahasiswa:")
m = Mahasiswa("budi santoso", "2301010001", "Informatika", 3)
print(m.nama, "|", m.nomor_induk, "|", m.prodi, "| semester",
      m.semester)

print("Isi object m yang sebenarnya:")
for nama, nilai in vars(m).items():
    print("  ", nama, "=", nilai)

print("Membuat object Dosen:")
d = Dosen("rina marlina", "DSN-001", "Kecerdasan Buatan")
print(d.nama, "|", d.nomor_induk, "|", d.bidang)
