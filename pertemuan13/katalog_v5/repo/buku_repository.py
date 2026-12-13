# repo/buku_repository.py
# Pola Repository: satu-satunya pintu untuk mengakses data Buku.
# Versi 3: setiap peristiwa penting dicatat ke log dan audit trail.

import json
import logging
from abc import ABC, abstractmethod
from pathlib import Path

from domain.models import Buku
from utils.audit import AuditKosong

logger = logging.getLogger(__name__)


class BukuTidakDitemukanError(Exception):
    """Dilempar ketika kode buku yang dicari tidak ada."""


class BukuRepository(ABC):
    """Kontrak: hal yang wajib dapat dilakukan sebuah repository."""

    @abstractmethod
    def tambah(self, buku):
        """Simpan buku baru. Kode yang sama ditolak (ValueError)."""

    @abstractmethod
    def semua(self):
        """Kembalikan list seluruh buku."""

    @abstractmethod
    def cari_kode(self, kode):
        """Kembalikan satu buku, atau BukuTidakDitemukanError."""

    @abstractmethod
    def ubah_stok(self, kode, stok_baru):
        """Ubah stok satu buku dan kembalikan buku tersebut."""

    @abstractmethod
    def hapus(self, kode):
        """Hapus satu buku dan kembalikan buku yang dihapus."""

    # Method konkret yang dibangun di atas kontrak di atas.
    def cari(self, kata_kunci):
        return [b for b in self.semua() if b.cocok(kata_kunci)]

    def total_stok(self):
        return sum(b.stok for b in self.semua())


class MemoriBukuRepository(BukuRepository):
    """Implementasi sementara: data hanya hidup di memori."""

    def __init__(self):
        self._data = {}                   # kode -> Buku

    def tambah(self, buku):
        if buku.kode in self._data:
            raise ValueError(f"Kode {buku.kode} sudah dipakai")
        self._data[buku.kode] = buku
        return buku

    def semua(self):
        return list(self._data.values())

    def cari_kode(self, kode):
        kunci = str(kode).strip().upper()
        if kunci not in self._data:
            raise BukuTidakDitemukanError(kunci)
        return self._data[kunci]

    def ubah_stok(self, kode, stok_baru):
        buku = self.cari_kode(kode)
        buku.ubah_stok(stok_baru)         # validasi ada di class Buku
        return buku

    def hapus(self, kode):
        buku = self.cari_kode(kode)
        del self._data[buku.kode]
        return buku


class JsonBukuRepository(MemoriBukuRepository):
    """Memori ditambah persistence JSON, log, dan audit trail."""

    def __init__(self, lokasi, audit=None):
        super().__init__()
        self.lokasi = Path(lokasi)
        self.audit = audit or AuditKosong()
        self.peringatan = []              # pesan untuk ditampilkan UI
        self._muat()

    def _muat(self):
        try:
            with self.lokasi.open(encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            logger.info("%s belum ada, mulai dari katalog kosong",
                        self.lokasi.name)
            return
        except json.JSONDecodeError as e:
            cadangan = self.lokasi.with_suffix(".rusak")
            self.lokasi.replace(cadangan)
            logger.error("%s rusak (baris %d), dipindah ke %s",
                         self.lokasi.name, e.lineno, cadangan.name)
            self.peringatan.append(
                f"File rusak (baris {e.lineno}), "
                f"dipindah ke {cadangan.name}")
            return
        for nomor, item in enumerate(data, start=1):
            try:
                buku = Buku.from_dict(item)
                self._data[buku.kode] = buku
            except (KeyError, ValueError, TypeError) as e:
                logger.warning("Data ke-%d dilewati: %r", nomor, e)
                self.peringatan.append(
                    f"Data ke-{nomor} dilewati: {e!r}")
        logger.info("%d buku dimuat dari %s",
                    len(self._data), self.lokasi.name)

    def _simpan(self):
        self.lokasi.parent.mkdir(parents=True, exist_ok=True)
        sementara = self.lokasi.with_suffix(".tmp")
        with sementara.open("w", encoding="utf-8") as f:
            json.dump([b.to_dict() for b in self.semua()], f,
                      indent=2, ensure_ascii=False)
        sementara.replace(self.lokasi)

    def _tolak(self, aksi, kode, galat):
        """Catat operasi yang gagal ke log dan ke audit trail."""
        logger.warning("%s %r gagal: %r", aksi, kode, galat)
        self.audit.catat(aksi, "buku", kode,
                         status="GAGAL", alasan=str(galat))

    def tambah(self, buku):
        try:
            super().tambah(buku)
        except ValueError as e:
            self._tolak("TAMBAH", buku.kode, e)
            raise
        self._simpan()
        logger.info("Buku %s ditambahkan", buku.kode)
        self.audit.catat("TAMBAH", "buku", buku.kode,
                         sesudah=buku.to_dict())
        return buku

    def ubah_stok(self, kode, stok_baru):
        kunci = str(kode).strip().upper()
        try:
            sebelum = self.cari_kode(kunci).to_dict()
            buku = super().ubah_stok(kunci, stok_baru)
        except (BukuTidakDitemukanError, ValueError) as e:
            self._tolak("UBAH", kunci, e)
            raise
        self._simpan()
        logger.info("Stok %s: %d menjadi %d",
                    kunci, sebelum["stok"], buku.stok)
        self.audit.catat("UBAH", "buku", kunci,
                         sebelum=sebelum, sesudah=buku.to_dict())
        return buku

    def hapus(self, kode):
        kunci = str(kode).strip().upper()
        try:
            buku = super().hapus(kunci)
        except BukuTidakDitemukanError as e:
            self._tolak("HAPUS", kunci, e)
            raise
        self._simpan()
        logger.info("Buku %s dihapus", kunci)
        self.audit.catat("HAPUS", "buku", kunci,
                         sebelum=buku.to_dict())
        return buku
