"""models.py - DATA inti studi kasus Anda (pilar: enkapsulasi).

TODO 1: ganti nama class Data sesuai studi kasus Anda,
        misalnya Pelanggan, Kamar, Paket, atau Karakter.
TODO 2: pastikan minimal dua attribute private dengan setter
        yang memvalidasi nilai (raise ValueError bila salah).
"""


class Data:
    def __init__(self, nama, jumlah):
        self.nama = nama          # lewat setter
        self.jumlah = jumlah      # lewat setter

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        if not str(nilai).strip():
            raise ValueError("Nama tidak boleh kosong.")
        self.__nama = str(nilai).strip()

    @property
    def jumlah(self):
        return self.__jumlah

    @jumlah.setter
    def jumlah(self, nilai):
        if not isinstance(nilai, int) or nilai <= 0:
            raise ValueError("Jumlah harus bilangan bulat positif.")
        self.__jumlah = nilai

    def __str__(self):
        return f"{self.nama} ({self.jumlah})"
