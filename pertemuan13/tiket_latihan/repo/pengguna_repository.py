# repo/pengguna_repository.py
# Repository akun pengguna: satu-satunya class yang menyentuh
# pengguna.json. Aturan yang sama: tanpa print dan input, dan tidak
# ada kata sandi asli (hanya hash) yang lewat di sini.

import json
import logging
from pathlib import Path

from domain.pengguna import Pengguna

logger = logging.getLogger(__name__)


class PenggunaTidakDitemukanError(Exception):
    """Dilempar ketika username yang dicari tidak ada."""


class PenggunaRepository:
    def __init__(self, lokasi):
        self.lokasi = Path(lokasi)
        self._pengguna = {}               # username -> Pengguna
        self._muat()

    def _muat(self):
        try:
            with self.lokasi.open(encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            logger.info("%s belum ada, belum ada akun",
                        self.lokasi.name)
            return
        except json.JSONDecodeError as e:
            logger.error("%s rusak (baris %d)", self.lokasi.name,
                         e.lineno)
            return
        for item in data.get("pengguna", []):
            try:
                p = Pengguna.from_dict(item)
                self._pengguna[p.username] = p
            except (KeyError, ValueError, TypeError) as e:
                logger.warning("Akun dilewati: %r", e)
        logger.info("%d akun dimuat", len(self._pengguna))

    def _simpan(self):
        self.lokasi.parent.mkdir(parents=True, exist_ok=True)
        sementara = self.lokasi.with_suffix(".tmp")
        isi = {"pengguna": [p.to_dict()
                            for p in self._pengguna.values()]}
        with sementara.open("w", encoding="utf-8") as f:
            json.dump(isi, f, indent=2, ensure_ascii=False)
        sementara.replace(self.lokasi)

    def semua(self):
        return list(self._pengguna.values())

    def ada_admin(self):
        return any(p.peran.nama == "admin"
                   for p in self._pengguna.values())

    def cari(self, username):
        kunci = str(username).strip().lower()
        try:
            return self._pengguna[kunci]
        except KeyError:
            raise PenggunaTidakDitemukanError(kunci) from None

    def tambah(self, pengguna):
        if pengguna.username in self._pengguna:
            raise ValueError("Nama pengguna sudah dipakai")
        self._pengguna[pengguna.username] = pengguna
        self._simpan()
        logger.info("Akun %r dibuat, peran %s", pengguna.username,
                    pengguna.peran.nama)
        return pengguna

    def ubah_sandi(self, username, hash_baru):
        """Latihan 2: simpan hash kata sandi baru untuk satu akun."""
        pengguna = self.cari(username)
        pengguna.hash_sandi = hash_baru
        self._simpan()
        logger.info("Kata sandi akun %r diganti", pengguna.username)
