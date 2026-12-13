# models.py
# Model data Tugas 3: Sistem Tiket Kereta Api. File ini sudah lengkap.
# Anda boleh menambah fitur, tetapi jangan mengubah nama yang sudah ada.

from abc import ABC, abstractmethod
from datetime import datetime

# Daftar rute simulasi: kode -> (nama rute, jarak dalam km)
RUTE = {
    "R1": ("Cirebon - Jakarta Gambir", 220),
    "R2": ("Cirebon - Semarang Tawang", 235),
    "R3": ("Cirebon - Purwokerto", 135),
    "R4": ("Cirebon - Yogyakarta", 330),
    "R5": ("Cirebon - Surabaya Pasarturi", 510),
}


def rupiah(angka):
    return f"Rp{angka:,}".replace(",", ".")


class KelasKereta(ABC):
    """Abstract class: kontrak tarif untuk setiap kelas kereta."""

    nama = ""

    @abstractmethod
    def tarif(self, jarak_km):
        """Harga tiket (rupiah) untuk jarak tertentu."""


class Ekonomi(KelasKereta):
    nama = "Ekonomi"

    def tarif(self, jarak_km):
        return max(250 * jarak_km, 35000)


class Bisnis(KelasKereta):
    nama = "Bisnis"

    def tarif(self, jarak_km):
        return 400 * jarak_km + 15000


class Eksekutif(KelasKereta):
    nama = "Eksekutif"

    def tarif(self, jarak_km):
        return 600 * jarak_km + 30000


# Peta nama kelas -> object kelas (pengganti rantai if-elif)
KELAS = {k.nama: k for k in (Ekonomi(), Bisnis(), Eksekutif())}


class Tiket:
    """Satu tiket kereta api."""

    def __init__(self, id_tiket, nama_penumpang, rute, jarak_km,
                 tanggal, kelas, pemilik=""):
        nama = str(nama_penumpang).strip()
        if not nama:
            raise ValueError("Nama penumpang wajib diisi")
        if int(jarak_km) <= 0:
            raise ValueError("Jarak harus lebih dari 0 km")
        self.id_tiket = str(id_tiket).strip().upper()
        self.nama_penumpang = nama
        self.rute = rute
        self.jarak_km = int(jarak_km)
        self.pemilik = str(pemilik).strip().lower()   # username pemesan
        self.__tanggal = ""
        self.__kelas = ""
        self.__harga = 0
        self.ubah(tanggal=tanggal, kelas=kelas)

    @property
    def tanggal(self):
        return self.__tanggal

    @property
    def kelas(self):
        return self.__kelas

    @property
    def harga(self):
        return self.__harga

    def ubah(self, tanggal=None, kelas=None):
        """Ubah tanggal dan/atau kelas. Kosong berarti tidak diubah.

        Kedua nilai divalidasi dulu sebelum ada yang diubah, sehingga
        input tidak sah tidak meninggalkan tiket dalam keadaan setengah
        berubah. Harga dihitung ulang dari kelas.
        """
        tanggal = (tanggal or self.__tanggal).strip()
        kelas = (kelas or self.__kelas).strip().capitalize()
        try:
            datetime.strptime(tanggal, "%Y-%m-%d")
        except ValueError:
            raise ValueError(
                "Tanggal harus berformat YYYY-MM-DD") from None
        if kelas not in KELAS:
            raise ValueError(f"Kelas {kelas} tidak dikenal")
        self.__tanggal = tanggal
        self.__kelas = kelas
        self.__harga = KELAS[kelas].tarif(self.jarak_km)

    def to_dict(self):
        return {
            "id": self.id_tiket,
            "nama_penumpang": self.nama_penumpang,
            "rute": self.rute,
            "jarak_km": self.jarak_km,
            "tanggal": self.__tanggal,
            "kelas": self.__kelas,
            "harga": self.__harga,
            "pemilik": self.pemilik,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["id"], data["nama_penumpang"], data["rute"],
                   data["jarak_km"], data["tanggal"], data["kelas"],
                   data.get("pemilik", ""))        # data lama aman

    def __str__(self):
        return (f"{self.id_tiket:<8} {self.nama_penumpang[:16]:<16} "
                f"{self.rute[:26]:<26} {self.tanggal} "
                f"{self.kelas:<9} {rupiah(self.harga):>10}")
