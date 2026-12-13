# domain/pengguna.py
# Model pengguna dan peran (RBAC). Peran menentukan izin, dan kode
# memeriksa IZIN ("audit.lihat"), bukan nama peran ("admin"), sehingga
# peran baru dapat ditambah tanpa mengubah pemeriksaan di controller.

import re
from abc import ABC


class Peran(ABC):
    """Kontrak peran: kumpulan izin yang dimiliki."""

    nama = ""
    izin = frozenset()

    def boleh(self, izin):
        return izin in self.izin


class Admin(Peran):
    nama = "admin"
    izin = frozenset({"tiket.pesan", "tiket.lihat_semua", "tiket.ubah",
                      "tiket.batalkan_semua", "audit.lihat"})


class Pelanggan(Peran):
    nama = "pelanggan"
    izin = frozenset({"tiket.pesan"})


class Petugas(Peran):
    """Latihan 1: petugas loket. Mengubah tiket, tanpa audit dan
    pembatalan tiket orang lain."""

    nama = "petugas"
    izin = frozenset({"tiket.pesan", "tiket.lihat_semua", "tiket.ubah"})


# Peta nama peran -> object peran (pola sama dengan KELAS)
PERAN = {p.nama: p for p in (Admin(), Pelanggan(), Petugas())}

POLA_USERNAME = re.compile(r"[a-z0-9_]{3,20}")


class Pengguna:
    """Satu akun. Menyimpan HASH kata sandi, bukan sandi aslinya."""

    def __init__(self, username, nama, peran, hash_sandi):
        username = str(username).strip().lower()
        if not POLA_USERNAME.fullmatch(username):
            raise ValueError("Nama pengguna 3-20 karakter: huruf kecil, "
                             "angka, atau garis bawah")
        nama = str(nama).strip()
        if not nama:
            raise ValueError("Nama lengkap wajib diisi")
        if peran not in PERAN:
            raise ValueError(f"Peran {peran} tidak dikenal")
        self.username = username
        self.nama = nama
        self.peran = PERAN[peran]
        self.hash_sandi = hash_sandi

    def boleh(self, izin):
        """Apakah pengguna ini memiliki izin tertentu?"""
        return self.peran.boleh(izin)

    def to_dict(self):
        return {"username": self.username, "nama": self.nama,
                "peran": self.peran.nama, "hash_sandi": self.hash_sandi}

    @classmethod
    def from_dict(cls, data):
        return cls(data["username"], data["nama"], data["peran"],
                   data["hash_sandi"])

    def __repr__(self):
        # Sengaja tanpa hash: repr sering masuk log.
        return f"Pengguna({self.username!r}, {self.peran.nama!r})"
