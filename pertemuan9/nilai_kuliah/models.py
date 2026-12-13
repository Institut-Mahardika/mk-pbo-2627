# nilai_kuliah/models.py
# Model data Mata Kuliah. Lengkapi bagian bertanda TODO.

BOBOT_HURUF = {"A": 4.0, "AB": 3.5, "B": 3.0, "BC": 2.5,
               "C": 2.0, "D": 1.0, "E": 0.0}


class MataKuliah:
    """Satu mata kuliah yang sudah ditempuh beserta nilainya."""

    def __init__(self, kode, nama, sks, nilai_huruf):
        nilai_huruf = str(nilai_huruf).strip().upper()
        if nilai_huruf not in BOBOT_HURUF:
            raise ValueError(f"Nilai huruf {nilai_huruf} tidak dikenal")
        if not 1 <= int(sks) <= 6:
            raise ValueError("SKS harus antara 1 dan 6")
        self.kode = str(kode).strip().upper()
        self.nama = str(nama).strip()
        self.sks = int(sks)
        self.__nilai_huruf = nilai_huruf

    @property
    def nilai_huruf(self):
        return self.__nilai_huruf

    def bobot(self):
        """Angka mutu dari nilai huruf, misalnya B menjadi 3.0."""
        return BOBOT_HURUF[self.__nilai_huruf]

    def mutu(self):
        """SKS dikali bobot, dipakai untuk menghitung IPK."""
        return self.sks * self.bobot()

    def to_dict(self):
        return {
            "kode": self.kode,
            "nama": self.nama,
            "sks": self.sks,
            "nilai_huruf": self.nilai_huruf,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["kode"], data["nama"], data["sks"],
                   data["nilai_huruf"])

    def __str__(self):
        nama = self.nama[:28]
        return (f"{self.kode:<8} {nama:<28} {self.sks:>3} "
                f"{self.__nilai_huruf:>5} {self.mutu():>6.1f}")


def hitung_ipk(daftar):
    """IPK = total mutu dibagi total SKS, dibulatkan 2 desimal."""
    total_sks = sum(mk.sks for mk in daftar)
    if total_sks == 0:
        return 0.0
    total_mutu = sum(mk.mutu() for mk in daftar)
    return round(total_mutu / total_sks, 2)
