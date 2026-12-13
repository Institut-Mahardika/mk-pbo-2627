# latihan2_pegawai.py
# Latihan 2: Cari dan Perbaiki Kesalahan (versi SUDAH diperbaiki).
#
# Daftar kesalahan yang ditemukan pada versi awal:
# 1. class Manajer(Pegawai()):  -> tanda kurung induk tidak boleh dipanggil;
#    seharusnya class Manajer(Pegawai): (TypeError saat class dibuat).
# 2. super().__init__(self, nama, gaji_pokok) -> super() sudah membawa self,
#    seharusnya super().__init__(nama, gaji_pokok).
# 3. self.__gaji_pokok di Manajer.total_gaji() -> attribute private milik
#    Pegawai tidak bisa dipakai anak; gunakan property self.gaji_pokok.
# 4. Staf.__init__ tidak memanggil super().__init__(...) -> nama dan
#    gaji_pokok tidak pernah dibuat (AttributeError).
# 5. total_gajii (salah ketik) -> bukan override, sehingga method induk
#    tetap dipakai dan gaji staf salah tanpa pesan error. Seharusnya total_gaji.


class Pegawai:
    def __init__(self, nama, gaji_pokok):
        self.nama = nama
        self.__gaji_pokok = gaji_pokok

    @property
    def gaji_pokok(self):
        return self.__gaji_pokok

    def total_gaji(self):
        return self.__gaji_pokok

    def info(self):
        return f"{self.nama}: Rp{self.total_gaji():,}".replace(",", ".")


class Manajer(Pegawai):
    def __init__(self, nama, gaji_pokok, tunjangan):
        super().__init__(nama, gaji_pokok)
        self.tunjangan = tunjangan

    def total_gaji(self):
        return self.gaji_pokok + self.tunjangan


class Staf(Pegawai):
    def __init__(self, nama, gaji_pokok, jam_lembur):
        super().__init__(nama, gaji_pokok)
        self.jam_lembur = jam_lembur

    def total_gaji(self):
        return super().total_gaji() + self.jam_lembur * 25000


for p in [Manajer("Rina", 8000000, 2000000), Staf("Agus", 4000000, 10)]:
    print(p.info())
