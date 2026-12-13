# p5_01_tanpa_pewarisan.py
# Contoh MASALAH: tiga class mirip ditulis terpisah tanpa pewarisan.


class Mahasiswa:
    def __init__(self, nama, nim, prodi):
        self.nama = nama
        self.__nim = nim
        self.prodi = prodi

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        if not nilai.strip():            # aturan sudah diperbaiki
            raise ValueError("Nama tidak boleh kosong.")
        self.__nama = nilai.strip().title()

    def perkenalan(self):
        return f"Saya {self.nama} ({self.__nim})"


class Dosen:
    def __init__(self, nama, nidn, bidang):
        self.nama = nama
        self.__nidn = nidn
        self.bidang = bidang

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        self.__nama = nilai.title()      # lupa diperbarui!

    def perkenalan(self):
        return f"Saya {self.nama} ({self.__nidn})"


class Tendik:
    def __init__(self, nama, nip, unit):
        self.nama = nama
        self.__nip = nip
        self.unit = unit

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        self.__nama = nilai.title()      # lupa diperbarui!

    def perkenalan(self):
        return f"Saya {self.nama} ({self.__nip})"


m = Mahasiswa("budi santoso", "2301010001", "Informatika")
d = Dosen("rina marlina", "DSN-001", "Kecerdasan Buatan")
t = Tendik("agus salim", "TK-017", "BAAK")
for orang in (m, d, t):
    print(orang.perkenalan())

print("--- Uji nama kosong ---")
for kelas, data in [(Mahasiswa, ("", "2301010002", "Informatika")),
                    (Dosen, ("", "DSN-002", "Basis Data")),
                    (Tendik, ("", "TK-018", "Keuangan"))]:
    try:
        orang = kelas(*data)
        print(f"{kelas.__name__:<9}: LOLOS, nama = {orang.nama!r}")
    except ValueError as e:
        print(f"{kelas.__name__:<9}: ditolak ({e})")
