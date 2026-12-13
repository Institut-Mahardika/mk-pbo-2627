# models.py - model data Tugas 3: Tiket, KelasKereta, dan class anaknya.
# Tahap Persiapan (Pertemuan 9): model beserta to_dict() dan from_dict().

from abc import ABC, abstractmethod
from datetime import datetime

# Daftar rute dan jarak simulasi (bukan data resmi).
RUTE = {
    "R1": ("Cirebon - Jakarta Gambir", 220),
    "R2": ("Cirebon - Semarang Tawang", 235),
    "R3": ("Cirebon - Purwokerto", 135),
    "R4": ("Cirebon - Yogyakarta", 330),
    "R5": ("Cirebon - Surabaya Pasarturi", 510),
}


class KelasKereta(ABC):
    """Kontrak kelas kereta: wajib bisa menghitung tarif dari jarak."""

    nama = "-"

    @abstractmethod
    def tarif(self, jarak_km):
        """Tarif (Rupiah, bilangan bulat) untuk jarak tertentu."""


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


# Pemetaan nama kelas ke object (pengganti rantai if-elif).
DAFTAR_KELAS = {k.nama: k for k in (Ekonomi(), Bisnis(), Eksekutif())}


def cari_kelas(nama):
    """Ambil object kelas dari namanya (tidak membedakan huruf besar)."""
    kunci = str(nama).strip().title()
    if kunci not in DAFTAR_KELAS:
        daftar = ", ".join(DAFTAR_KELAS)
        raise ValueError(f"Kelas tidak dikenal. Pilih: {daftar}.")
    return DAFTAR_KELAS[kunci]


def parse_tanggal(teks):
    """Validasi tanggal berformat YYYY-MM-DD, kembalikan teks bakunya."""
    try:
        return datetime.strptime(str(teks).strip(), "%Y-%m-%d") \
            .strftime("%Y-%m-%d")
    except ValueError:
        raise ValueError("Tanggal harus berformat YYYY-MM-DD.") from None


class Tiket:
    """Satu tiket kereta api yang dipesan di loket."""

    def __init__(self, id_tiket, nama_penumpang, rute, jarak_km,
                 tanggal, kelas, harga=None):
        if jarak_km <= 0:
            raise ValueError("Jarak harus lebih dari 0 km.")
        self.__id = str(id_tiket)
        self.nama_penumpang = nama_penumpang       # lewat setter
        self.rute = str(rute).strip()
        self.__jarak_km = int(jarak_km)
        self.tanggal = tanggal                     # lewat setter
        self.__kelas = cari_kelas(kelas)
        self.__harga = (self.__kelas.tarif(self.__jarak_km)
                        if harga is None else int(harga))

    @property
    def id(self):
        return self.__id

    @property
    def jarak_km(self):
        return self.__jarak_km

    @property
    def harga(self):
        return self.__harga

    @property
    def kelas(self):
        return self.__kelas.nama

    @property
    def nama_penumpang(self):
        return self.__nama_penumpang

    @nama_penumpang.setter
    def nama_penumpang(self, nilai):
        if not str(nilai).strip():
            raise ValueError("Nama penumpang tidak boleh kosong.")
        self.__nama_penumpang = str(nilai).strip().title()

    @property
    def tanggal(self):
        return self.__tanggal

    @tanggal.setter
    def tanggal(self, nilai):
        self.__tanggal = parse_tanggal(nilai)

    def ubah_kelas(self, nama_kelas):
        """Ganti kelas dan hitung ulang harga."""
        baru = cari_kelas(nama_kelas)
        self.__kelas = baru
        self.__harga = baru.tarif(self.__jarak_km)

    def to_dict(self):
        return {
            "id": self.__id,
            "nama_penumpang": self.__nama_penumpang,
            "rute": self.rute,
            "jarak_km": self.__jarak_km,
            "tanggal": self.__tanggal,
            "kelas": self.__kelas.nama,
            "harga": self.__harga,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(data["id"], data["nama_penumpang"], data["rute"],
                   data["jarak_km"], data["tanggal"], data["kelas"],
                   data["harga"])

    def __str__(self):
        return (f"{self.id}  {self.nama_penumpang:<14} "
                f"{self.rute:<28} {self.tanggal}  {self.kelas:<9} "
                f"Rp{self.harga:,}".replace(",", "."))
