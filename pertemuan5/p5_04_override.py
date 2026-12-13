# p5_04_override.py
# Method overriding: class anak menulis ulang method milik induk.
# Ada dua gaya: mengganti total, atau memperluas dengan super().


class Civitas:
    def __init__(self, nama, nomor_induk):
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

    def perkenalan(self):
        return f"Saya {self.nama} ({self.nomor_induk})"

    def __str__(self):
        # type(self).__name__ = nama class object yang sebenarnya
        return f"[{type(self).__name__}] {self.nama}"


class Mahasiswa(Civitas):
    def __init__(self, nama, nim, prodi, semester=1):
        super().__init__(nama, nim)
        self.prodi = prodi
        self.semester = semester

    def perkenalan(self):                 # MEMPERLUAS (extend)
        dasar = super().perkenalan()      # hasil versi induk
        return f"{dasar}, {self.prodi} semester {self.semester}"


class Dosen(Civitas):
    def __init__(self, nama, nidn, bidang):
        super().__init__(nama, nidn)
        self.bidang = bidang

    def perkenalan(self):                 # MENGGANTI TOTAL
        return f"Selamat pagi, saya {self.nama}, dosen {self.bidang}"


class Tendik(Civitas):
    def __init__(self, nama, nip, unit):
        super().__init__(nama, nip)
        self.unit = unit
    # tidak meng-override perkenalan(): memakai versi induk


warga = [
    Mahasiswa("budi santoso", "2301010001", "Informatika", 3),
    Dosen("rina marlina", "DSN-001", "Kecerdasan Buatan"),
    Tendik("agus salim", "TK-017", "BAAK"),
]
for orang in warga:
    print(orang)                          # memanggil __str__
    print("  ", orang.perkenalan())       # versi milik class-nya

m = warga[0]
print("Versi induk dipanggil langsung:")
print("  ", Civitas.perkenalan(m))
