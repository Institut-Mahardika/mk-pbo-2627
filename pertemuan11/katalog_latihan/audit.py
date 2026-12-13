# katalog_v3/audit.py
# Audit trail: catatan siapa melakukan apa, kapan, dan pada data apa.
# Disimpan sebagai JSON Lines (satu catatan JSON per baris) dan hanya
# boleh ditambah di ujung file. Setiap catatan membawa hash dari
# catatan sebelumnya, sehingga pengubahan diam-diam dapat dideteksi.

import hashlib
import json
from abc import ABC, abstractmethod
from datetime import datetime
from pathlib import Path

HASH_AWAL = "0" * 64


def sekarang():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def hitung_hash(isi):
    """Sidik jari SHA-256 dari isi catatan (tanpa field hash)."""
    bahan = json.dumps(isi, sort_keys=True, ensure_ascii=False,
                       separators=(",", ":"))
    return hashlib.sha256(bahan.encode("utf-8")).hexdigest()


class Audit(ABC):
    """Kontrak audit trail. Repository hanya mengenal kontrak ini."""

    @abstractmethod
    def catat(self, aksi, entitas, id_entitas, sebelum=None,
              sesudah=None, status="BERHASIL", alasan=None):
        """Tambahkan satu catatan di ujung jejak audit."""

    @abstractmethod
    def baca(self):
        """Kembalikan list seluruh catatan yang sah, berurutan."""

    @abstractmethod
    def verifikasi(self):
        """Kembalikan (True, None) jika utuh, atau (False, baris)."""

    def ringkasan(self):
        """Latihan 4: jumlah catatan per aksi dan per status.

        Dibangun dari baca(), sehingga otomatis tersedia pada
        JejakAudit dan AuditKosong tanpa ditulis ulang.
        """
        hasil = {"aksi": {}, "status": {}}
        for c in self.baca():
            for kunci in ("aksi", "status"):
                hasil[kunci][c[kunci]] = hasil[kunci].get(c[kunci], 0) + 1
        return hasil

    def riwayat(self, id_entitas):
        """Semua catatan milik satu data, misalnya satu tiket."""
        return [c for c in self.baca() if c.get("id") == id_entitas]


class AuditKosong(Audit):
    """Null Object: antarmuka sama, tetapi tidak mencatat apa pun."""

    aktor = "-"

    def catat(self, aksi, entitas, id_entitas, sebelum=None,
              sesudah=None, status="BERHASIL", alasan=None):
        return None

    def baca(self):
        return []

    def verifikasi(self):
        return True, None


class JejakAudit(Audit):
    """Audit trail berbasis file JSON Lines dengan hash berantai."""

    def __init__(self, lokasi, aktor="sistem", waktu=sekarang):
        self.lokasi = Path(lokasi)
        self.aktor = aktor
        self._waktu = waktu              # fungsi jam, bisa diganti
        catatan = self.baca()
        self._nomor = catatan[-1]["no"] if catatan else 0
        self._hash_akhir = catatan[-1]["hash"] if catatan else HASH_AWAL
        self._ujung = self.lokasi.with_suffix(".ujung")

    def _baca_baris(self):
        """Hasilkan (nomor baris, dict atau None bila bukan JSON)."""
        try:
            with self.lokasi.open(encoding="utf-8") as f:
                for nomor, teks in enumerate(f, start=1):
                    try:
                        yield nomor, json.loads(teks)
                    except json.JSONDecodeError:
                        yield nomor, None
        except FileNotFoundError:
            return

    def catat(self, aksi, entitas, id_entitas, sebelum=None,
              sesudah=None, status="BERHASIL", alasan=None):
        self._nomor += 1
        isi = {"no": self._nomor, "waktu": self._waktu(),
               "aktor": self.aktor, "aksi": aksi, "entitas": entitas,
               "id": id_entitas, "status": status, "alasan": alasan,
               "sebelum": sebelum, "sesudah": sesudah,
               "hash_sebelumnya": self._hash_akhir}
        isi["hash"] = hitung_hash(isi)
        self.lokasi.parent.mkdir(parents=True, exist_ok=True)
        with self.lokasi.open("a", encoding="utf-8") as f:
            f.write(json.dumps(isi, ensure_ascii=False) + "\n")
        self._hash_akhir = isi["hash"]
        # Latihan 5: simpan jumlah dan hash catatan terakhir terpisah.
        self._ujung.write_text(json.dumps(
            {"jumlah": self._nomor, "hash": self._hash_akhir}),
            encoding="utf-8")
        return isi

    def baca(self):
        return [isi for _, isi in self._baca_baris()
                if isinstance(isi, dict)]

    def verifikasi(self):
        sebelumnya, urutan = HASH_AWAL, 0
        for baris, isi in self._baca_baris():
            urutan += 1
            if not isinstance(isi, dict):
                return False, baris
            tercatat = isi.pop("hash", None)
            if (isi.get("no") != urutan
                    or isi.get("hash_sebelumnya") != sebelumnya
                    or hitung_hash(isi) != tercatat):
                return False, baris
            sebelumnya = tercatat
        return self._cek_ujung(urutan, sebelumnya)

    def _cek_ujung(self, urutan, hash_terakhir):
        """Latihan 5: deteksi pemotongan di ujung file audit.

        Kelemahan: jika pemalsu juga menguasai file .ujung, ia dapat
        menyesuaikannya sehingga pemotongan tidak terdeteksi.
        """
        try:
            tersimpan = json.loads(self._ujung.read_text(encoding="utf-8"))
        except FileNotFoundError:
            return True, None
        if (tersimpan.get("jumlah") != urutan
                or tersimpan.get("hash") != hash_terakhir):
            return False, urutan + 1
        return True, None
