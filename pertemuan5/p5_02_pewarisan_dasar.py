# p5_02_pewarisan_dasar.py
# Pewarisan paling dasar: class anak mewarisi SEMUA isi class induk.


class Civitas:
    """Class induk: semua warga kampus punya nama dan nomor induk."""

    def __init__(self, nama, nomor_induk):
        self.nama = nama                  # lewat setter (validasi)
        self.__nomor_induk = nomor_induk  # private, read-only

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

    def perkenalan(self):
        return f"Saya {self.nama} ({self.nomor_induk})"


class Mahasiswa(Civitas):      # Mahasiswa adalah (is-a) Civitas
    pass                       # belum menambah apa pun


class Dosen(Civitas):
    pass


m = Mahasiswa("budi santoso", "2301010001")
d = Dosen("rina marlina", "DSN-001")
print(m.perkenalan())          # method milik Civitas
print(d.perkenalan())

try:
    m.nama = "   "             # validasi milik Civitas ikut berlaku
except ValueError as e:
    print("Ditolak:", e)

print("isinstance(m, Mahasiswa):", isinstance(m, Mahasiswa))
print("isinstance(m, Civitas)  :", isinstance(m, Civitas))
print("isinstance(m, Dosen)    :", isinstance(m, Dosen))
print("issubclass(Dosen, Civitas):", issubclass(Dosen, Civitas))
print("Induk Mahasiswa:", Mahasiswa.__bases__[0].__name__)
print("Induk Civitas  :", Civitas.__bases__[0].__name__)
