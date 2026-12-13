class Mahasiswa:
    def __init__(self, nim, nama, semester):
        self.__nim = nim  # read-only (hanya ada getter)
        self.nama = nama  # lewat setter: validasi ikut jalan
        self.semester = semester  # lewat setter

    @property
    def nim(self):
        return self.__nim

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        if not isinstance(nilai, str) or not nilai.strip():
            raise ValueError("Nama wajib berupa teks dan tidak kosong.")
        self.__nama = nilai.strip().title()

    @property
    def semester(self):
        return self.__semester

    @semester.setter
    def semester(self, nilai):
        if not isinstance(nilai, int) or not 1 <= nilai <= 14:
            raise ValueError("Semester harus angka 1 sampai 14.")
        self.__semester = nilai

    @property
    def angkatan(self):
        # Computed property: dihitung dari NIM, tidak disimpan
        return 2000 + int(self.__nim[:2])


m = Mahasiswa("2301010001", "  budi santoso ", 3)
print(m.nim, "|", m.nama, "| semester", m.semester, "| angkatan", m.angkatan)

m.semester = 4  # memanggil setter semester
print("Setelah naik semester:", m.semester)

uji = [
    ("nama", ""),
    ("semester", 20),
    ("semester", "5"),
    ("nim", "2401010009"),
    ("angkatan", 2020),
]
for attr, nilai in uji:
    try:
        setattr(m, attr, nilai)  # sama dengan m.<attr> = nilai
    except (ValueError, AttributeError) as e:
        print(f"{attr} = {nilai!r}  ->  ditolak ({type(e).__name__})")
        print(f"   {e}")
