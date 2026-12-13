# katalog_v2/models.py
# Model data: class Buku beserta aturan dan serialisasinya.


class Buku:
    """Satu buku di katalog perpustakaan kampus."""

    def __init__(self, kode, judul, penulis, tahun, stok=1):
        if not str(kode).strip():
            raise ValueError("Kode buku wajib diisi")
        if not 1900 <= int(tahun) <= 2100:
            raise ValueError("Tahun terbit harus antara 1900 dan 2100")
        self.kode = str(kode).strip().upper()
        self.judul = judul.strip()
        self.penulis = penulis.strip()
        self.tahun = int(tahun)
        self.__stok = 0
        self.ubah_stok(stok)

    @property
    def stok(self):
        return self.__stok

    def ubah_stok(self, jumlah):
        jumlah = int(jumlah)
        if jumlah < 0:
            raise ValueError("Stok tidak boleh negatif")
        self.__stok = jumlah

    def ubah(self, judul=None, penulis=None):
        """Latihan 2: validasi semua nilai dahulu, baru ubah (atomik)."""
        if judul is not None and not judul.strip():
            raise ValueError("Judul tidak boleh kosong")
        if penulis is not None and not penulis.strip():
            raise ValueError("Penulis tidak boleh kosong")
        if judul is not None:
            self.judul = judul.strip()
        if penulis is not None:
            self.penulis = penulis.strip()

    def cocok(self, kata_kunci):
        """True jika kata kunci ada di judul atau nama penulis."""
        kata = kata_kunci.lower()
        teks = f"{self.judul} {self.penulis}".lower()
        return kata in teks

    def to_dict(self):
        return {
            "kode": self.kode,
            "judul": self.judul,
            "penulis": self.penulis,
            "tahun": self.tahun,
            "stok": self.__stok,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["kode"], data["judul"], data["penulis"],
                   data["tahun"], data.get("stok", 1))

    def __str__(self):
        judul = self.judul[:26]
        penulis = self.penulis[:20]
        return (f"{self.kode:<6} {judul:<26} {penulis:<20} "
                f"{self.tahun}  {self.__stok:>4}")
