# p5_06_jenis_pewarisan.py
# Pewarisan bertingkat (multilevel), majemuk (multiple), dan MRO.

import textwrap


class Civitas:
    def __init__(self, nama, nomor_induk):
        self.__nama = nama.strip().title()
        self.__nomor_induk = nomor_induk

    @property
    def nama(self):
        return self.__nama

    @property
    def nomor_induk(self):
        return self.__nomor_induk

    def perkenalan(self):
        return f"Saya {self.nama} ({self.nomor_induk})"


class Mahasiswa(Civitas):              # tingkat 2
    def __init__(self, nama, nim, semester):
        super().__init__(nama, nim)
        self.semester = semester

    def perkenalan(self):
        return f"{super().perkenalan()}, semester {self.semester}"


class BisaMengajar:                    # mixin: satu kemampuan
    def mengajar(self, topik):
        return f"{self.nama} sedang mengajar {topik}"


class AsistenPraktikum(Mahasiswa, BisaMengajar):  # tingkat 3
    def __init__(self, nama, nim, semester, mata_kuliah):
        if semester < 3:
            raise ValueError("Asisten minimal semester 3.")
        super().__init__(nama, nim, semester)
        self.mata_kuliah = mata_kuliah

    def perkenalan(self):
        dasar = super().perkenalan()
        return f"{dasar}, asisten {self.mata_kuliah}"


a = AsistenPraktikum("siti aminah", "2201010007", 5, "PBO")
print(a.perkenalan())
print(a.mengajar("pewarisan"))
print("isinstance Civitas     :", isinstance(a, Civitas))
print("isinstance Mahasiswa   :", isinstance(a, Mahasiswa))
print("isinstance BisaMengajar:", isinstance(a, BisaMengajar))

print("MRO (urutan pencarian method):")
for i, kelas in enumerate(AsistenPraktikum.__mro__, start=1):
    print(f"  {i}. {kelas.__name__}")

try:
    AsistenPraktikum("dodi", "2501010003", 1, "PBO")
except ValueError as e:
    print("Ditolak:", e)

try:
    class Salah(Civitas, Mahasiswa):              # urutan induk keliru
        pass
except TypeError as e:
    # textwrap.fill: memotong pesan panjang agar rapi di layar
    print(textwrap.fill(f"TypeError: {e}", width=60,
                        subsequent_indent="   "))
