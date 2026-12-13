# repository/tiket_repository.py
# Repository/DataManager: satu-satunya class yang menyentuh data.json.
# Versi logging dan audit trail: setiap peristiwa penting dicatat.
# Aturan: repository tidak boleh print atau input, dan log hanya
# memuat ID tiket, bukan nama penumpang (data pribadi).

import json
import logging
from pathlib import Path

from domain.models import Tiket
from utils.audit import AuditKosong

logger = logging.getLogger(__name__)


class TiketTidakDitemukanError(Exception):
    """Dilempar ketika ID tiket yang dicari tidak ada."""


class TiketRepository:
    """Mengelola seluruh data tiket: memuat, mengubah, dan menyimpan."""

    def __init__(self, lokasi, audit=None):
        self.lokasi = Path(lokasi)
        self.audit = audit or AuditKosong()
        self._tiket = []                  # list[Tiket]
        self._id_terakhir = 0             # nomor ID terbesar terpakai
        self.peringatan = []              # pesan untuk ditampilkan UI
        self._muat()

    @staticmethod
    def _angka_id(id_tiket):
        """TK-0007 menjadi 7."""
        return int(str(id_tiket).split("-")[1])

    def id_berikutnya(self):
        return f"TK-{self._id_terakhir + 1:04d}"

    def semua(self):
        return list(self._tiket)

    def _muat(self):
        try:
            with self.lokasi.open(encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            logger.info("%s belum ada, mulai dari data kosong",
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
        self._id_terakhir = int(data.get("id_terakhir", 0))
        for nomor, item in enumerate(data.get("tiket", []), start=1):
            try:
                tiket = Tiket.from_dict(item)
                self._id_terakhir = max(
                    self._id_terakhir, self._angka_id(tiket.id_tiket))
                self._tiket.append(tiket)
            except (KeyError, ValueError, TypeError, IndexError) as e:
                logger.warning("Data ke-%d dilewati: %r", nomor, e)
                self.peringatan.append(
                    f"Data ke-{nomor} dilewati: {e!r}")
        logger.info("%d tiket dimuat dari %s",
                    len(self._tiket), self.lokasi.name)

    def _simpan(self):
        self.lokasi.parent.mkdir(parents=True, exist_ok=True)
        sementara = self.lokasi.with_suffix(".tmp")
        isi = {"id_terakhir": self._id_terakhir,
               "tiket": [t.to_dict() for t in self._tiket]}
        with sementara.open("w", encoding="utf-8") as f:
            json.dump(isi, f, indent=2, ensure_ascii=False)
        sementara.replace(self.lokasi)

    def _tolak(self, aksi, id_tiket, galat):
        """Catat operasi yang gagal ke log dan ke audit trail."""
        logger.warning("%s %r gagal: %r", aksi, id_tiket, galat)
        self.audit.catat(aksi, "tiket", id_tiket,
                         status="GAGAL", alasan=str(galat))

    def tambah(self, tiket):
        if any(t.id_tiket == tiket.id_tiket for t in self._tiket):
            galat = ValueError(f"ID {tiket.id_tiket} sudah ada")
            self._tolak("TAMBAH", tiket.id_tiket, galat)
            raise galat
        self._tiket.append(tiket)
        self._id_terakhir = max(self._id_terakhir,
                                self._angka_id(tiket.id_tiket))
        self._simpan()
        logger.info("Tiket %s dipesan, kelas %s",
                    tiket.id_tiket, tiket.kelas)
        self.audit.catat("TAMBAH", "tiket", tiket.id_tiket,
                         sesudah=tiket.to_dict())
        return tiket

    def cari_id(self, id_tiket):
        kunci = str(id_tiket).strip().upper()
        for tiket in self._tiket:
            if tiket.id_tiket == kunci:
                return tiket
        raise TiketTidakDitemukanError(kunci)

    def cari_nama(self, kata_kunci):
        kata = kata_kunci.strip().lower()
        return [t for t in self._tiket
                if kata in t.nama_penumpang.lower()]

    def cari(self, kata_kunci="", kelas=None):
        """Latihan 2: saring berdasarkan nama dan/atau kelas.

        Penyaringan data adalah tugas Repository; Controller hanya
        membaca parameter ?q= dan ?kelas= lalu meneruskannya.
        """
        hasil = self.cari_nama(kata_kunci) if kata_kunci else self.semua()
        if kelas:
            hasil = [t for t in hasil if t.kelas == kelas]
        return hasil

    def ubah(self, id_tiket, tanggal=None, kelas=None):
        kunci = str(id_tiket).strip().upper()
        try:
            tiket = self.cari_id(kunci)
            sebelum = tiket.to_dict()
            # Jika tidak sah: ValueError, tidak ada yang berubah
            tiket.ubah(tanggal=tanggal, kelas=kelas)
        except (TiketTidakDitemukanError, ValueError) as e:
            self._tolak("UBAH", kunci, e)
            raise
        self._simpan()
        logger.info("Tiket %s diubah", kunci)
        self.audit.catat("UBAH", "tiket", kunci, sebelum=sebelum,
                         sesudah=tiket.to_dict())
        return tiket

    def hapus(self, id_tiket):
        kunci = str(id_tiket).strip().upper()
        try:
            tiket = self.cari_id(kunci)
        except TiketTidakDitemukanError as e:
            self._tolak("HAPUS", kunci, e)
            raise
        self._tiket.remove(tiket)
        self._simpan()
        logger.info("Tiket %s dibatalkan", kunci)
        self.audit.catat("HAPUS", "tiket", kunci,
                         sebelum=tiket.to_dict())
        return tiket

    def total_pendapatan(self):
        return sum(t.harga for t in self._tiket)
