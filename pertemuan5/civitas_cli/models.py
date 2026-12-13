# civitas_cli/models.py
# Class-class untuk aplikasi Data Civitas Kampus (CLI).
# Hierarki: Civitas (induk) -> Mahasiswa, Dosen, Tendik (anak).
# Latihan 3: Alumni. Tantangan: AsistenPraktikum (turunan Mahasiswa).
# Kampus MEMILIKI banyak Civitas (komposisi, bukan pewarisan).

import datetime


class Civitas:
    """Class induk untuk seluruh warga kampus."""

    def __init__(self, nama, nomor_induk):
        if not nomor_induk.strip():
            raise ValueError("Nomor induk tidak boleh kosong.")
        self.nama = nama                              # lewat setter
        self.__nomor_induk = nomor_induk.strip().upper()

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

    @property
    def peran(self):
        return "Civitas"

    def keterangan(self):
        return "-"

    def ke_baris(self):
        return [self.nomor_induk, self.nama, self.peran,
                self.keterangan()]

    def perkenalan(self):
        return f"Saya {self.nama} ({self.nomor_induk}), {self.peran}."


class Mahasiswa(Civitas):
    MAKS_SEMESTER = 14

    def __init__(self, nama, nim, prodi, semester=1):
        super().__init__(nama, nim)
        self.prodi = prodi.strip().title() or "Informatika"
        self.semester = semester

    @property
    def semester(self):
        return self.__semester

    @semester.setter
    def semester(self, nilai):
        if not 1 <= nilai <= self.MAKS_SEMESTER:
            raise ValueError(
                f"Semester harus 1 sampai {self.MAKS_SEMESTER}.")
        self.__semester = nilai

    @property
    def peran(self):
        return "Mahasiswa"

    def keterangan(self):
        return f"{self.prodi}, semester {self.semester}"

    def naik_semester(self):
        self.semester = self.semester + 1             # tetap divalidasi

    def perkenalan(self):
        return f"{super().perkenalan()} Prodi {self.prodi}."


class Dosen(Civitas):
    MAKS_SKS = 16

    def __init__(self, nama, nidn, bidang, sks_mengajar=0):
        super().__init__(nama, nidn)
        self.bidang = bidang.strip() or "Umum"
        self.sks_mengajar = sks_mengajar

    @property
    def sks_mengajar(self):
        return self.__sks_mengajar

    @sks_mengajar.setter
    def sks_mengajar(self, nilai):
        if not 0 <= nilai <= self.MAKS_SKS:
            raise ValueError(
                f"Beban mengajar harus 0 sampai {self.MAKS_SKS} SKS.")
        self.__sks_mengajar = nilai

    @property
    def peran(self):
        return "Dosen"

    def keterangan(self):
        return f"{self.bidang}, {self.sks_mengajar} SKS"


class Tendik(Civitas):
    def __init__(self, nama, nip, unit):
        super().__init__(nama, nip)
        self.unit = unit.strip().upper() or "UMUM"

    @property
    def peran(self):
        return "Tendik"

    def keterangan(self):
        return f"Unit {self.unit}"


class Alumni(Civitas):
    """Latihan 3: lulusan kampus, tahun lulus divalidasi."""

    TAHUN_MIN = 2000

    def __init__(self, nama, nomor_induk, tahun_lulus):
        super().__init__(nama, nomor_induk)
        self.tahun_lulus = tahun_lulus

    @property
    def tahun_lulus(self):
        return self.__tahun_lulus

    @tahun_lulus.setter
    def tahun_lulus(self, nilai):
        sekarang = datetime.date.today().year
        if not self.TAHUN_MIN <= nilai <= sekarang:
            raise ValueError(
                f"Tahun lulus harus {self.TAHUN_MIN} sampai {sekarang}.")
        self.__tahun_lulus = nilai

    @property
    def peran(self):
        return "Alumni"

    def keterangan(self):
        return f"Lulus tahun {self.tahun_lulus}"


class AsistenPraktikum(Mahasiswa):
    """Tantangan: mahasiswa semester 3 ke atas yang membantu praktikum."""

    SEMESTER_MIN = 3

    def __init__(self, nama, nim, prodi, semester, mata_kuliah):
        if semester < self.SEMESTER_MIN:
            raise ValueError(
                f"Asisten minimal semester {self.SEMESTER_MIN}.")
        super().__init__(nama, nim, prodi, semester)
        self.mata_kuliah = mata_kuliah.strip().title() or "Umum"

    @property
    def peran(self):
        return "Asisten"

    def keterangan(self):
        return f"{super().keterangan()}, asisten {self.mata_kuliah}"


class Kampus:
    """Kampus MEMILIKI (has-a) banyak object Civitas."""

    def __init__(self, nama):
        self.nama = nama
        self.__anggota = {}                    # kunci: nomor induk

    def tambah(self, orang):
        if not isinstance(orang, Civitas):
            raise TypeError("Yang ditambahkan harus object Civitas.")
        if orang.nomor_induk in self.__anggota:
            raise ValueError(
                f"Nomor induk {orang.nomor_induk} sudah terdaftar.")
        self.__anggota[orang.nomor_induk] = orang

    def cari(self, nomor_induk):
        kunci = nomor_induk.strip().upper()
        if kunci not in self.__anggota:
            raise ValueError(f"Nomor induk {kunci} tidak ditemukan.")
        return self.__anggota[kunci]

    @property
    def anggota(self):
        return tuple(self.__anggota.values())     # salinan

    def rekap_peran(self):
        rekap = {}
        for orang in self.__anggota.values():
            rekap[orang.peran] = rekap.get(orang.peran, 0) + 1
        return rekap
