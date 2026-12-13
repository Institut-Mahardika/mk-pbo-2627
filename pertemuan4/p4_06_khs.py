BOBOT = {"A": 4.0, "AB": 3.5, "B": 3.0, "BC": 2.5, "C": 2.0, "D": 1.0, "E": 0.0}


class Mahasiswa:
    def __init__(self, nim, nama):
        self.__nim = nim
        self.__nama = nama
        self.__nilai = []  # isi: (kode_mk, sks, huruf)

    @property
    def nim(self):
        return self.__nim

    @property
    def nama(self):
        return self.__nama

    def tambah_nilai(self, kode_mk, sks, huruf):
        huruf = huruf.strip().upper()
        if huruf not in BOBOT:
            raise ValueError(f"Nilai huruf '{huruf}' tidak dikenal.")
        if sks not in (1, 2, 3, 4):
            raise ValueError("SKS harus 1 sampai 4.")
        for kode, _, _ in self.__nilai:
            if kode == kode_mk:
                raise ValueError(f"Nilai {kode_mk} sudah ada.")
        self.__nilai.append((kode_mk, sks, huruf))

    @property
    def daftar_nilai(self):
        return tuple(self.__nilai)  # salinan yang tidak bisa diubah

    @property
    def total_sks(self):
        return sum(sks for _, sks, _ in self.__nilai)

    @property
    def ipk(self):
        if self.total_sks == 0:
            return 0.0
        mutu = sum(sks * BOBOT[huruf] for _, sks, huruf in self.__nilai)
        return round(mutu / self.total_sks, 2)


m = Mahasiswa("2301010001", "Budi Santoso")
m.tambah_nilai("PBO", 3, "a")
m.tambah_nilai("JARKOM", 3, "AB")
m.tambah_nilai("BASDAT", 2, "B")

for data in [("STRUKDAT", 3, "A+"), ("PBO", 3, "B"), ("KKN", 6, "A")]:
    try:
        m.tambah_nilai(*data)
    except ValueError as e:
        print("Ditolak:", e)

print("Daftar nilai:")
for kode, sks, huruf in m.daftar_nilai:
    print(f"   {kode:<8} {sks} SKS  nilai {huruf}")
print(f"Total SKS: {m.total_sks} | IPK: {m.ipk}")

try:
    m.daftar_nilai.append(("PALSU", 4, "A"))  # mencoba "menyusup"
except AttributeError as e:
    print("AttributeError:", e)
