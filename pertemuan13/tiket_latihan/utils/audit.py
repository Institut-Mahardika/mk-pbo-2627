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
              sesudah=None, status="BERHASIL", alasan=None,
              aktor=None):
        """Tambahkan satu catatan di ujung jejak audit.

        aktor boleh diisi untuk menimpa aktor bawaan (misalnya saat
        pendaftaran dan login, ketika belum ada pengguna yang masuk).
        """

    @abstractmethod
    def baca(self):
        """Kembalikan list seluruh catatan yang sah, berurutan."""

    @abstractmethod
    def verifikasi(self):
        """Kembalikan (True, None) jika utuh, atau (False, baris)."""

    def saring(self, status=None):
        """Latihan 3: catatan dengan status tertentu (BERHASIL/GAGAL).

        Penyaringan data adalah tugas JejakAudit (dibangun dari baca());
        Controller hanya membaca parameter ?status= dari URL.
        """
        catatan = self.baca()
        if status:
            catatan = [c for c in catatan if c.get("status") == status]
        return catatan

    def riwayat(self, id_entitas):
        """Semua catatan milik satu data, misalnya satu tiket."""
        return [c for c in self.baca() if c.get("id") == id_entitas]


class AuditKosong(Audit):
    """Null Object: antarmuka sama, tetapi tidak mencatat apa pun."""

    aktor = "-"

    def catat(self, aksi, entitas, id_entitas, sebelum=None,
              sesudah=None, status="BERHASIL", alasan=None,
              aktor=None):
        return None

    def baca(self):
        return []

    def verifikasi(self):
        return True, None


class JejakAudit(Audit):
    """Audit trail berbasis file JSON Lines dengan hash berantai.

    aktor bawaan boleh berupa teks, atau fungsi tanpa argumen yang
    mengembalikan teks (dipanggil pada setiap pencatatan). Dengan fungsi,
    aplikasi web dapat mengisi aktor dari pengguna yang sedang login.
    """

    def __init__(self, lokasi, aktor="sistem", waktu=sekarang):
        self.lokasi = Path(lokasi)
        self._aktor = aktor
        self._waktu = waktu              # fungsi jam, bisa diganti
        catatan = self.baca()
        self._nomor = catatan[-1]["no"] if catatan else 0
        self._hash_akhir = catatan[-1]["hash"] if catatan else HASH_AWAL

    @property
    def aktor(self):
        """Aktor bawaan saat ini (hasil fungsi bila aktor berupa fungsi)."""
        return self._aktor() if callable(self._aktor) else self._aktor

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
              sesudah=None, status="BERHASIL", alasan=None,
              aktor=None):
        self._nomor += 1
        isi = {"no": self._nomor, "waktu": self._waktu(),
               "aktor": aktor or self.aktor, "aksi": aksi,
               "entitas": entitas, "id": id_entitas, "status": status,
               "alasan": alasan,
               "sebelum": sebelum, "sesudah": sesudah,
               "hash_sebelumnya": self._hash_akhir}
        isi["hash"] = hitung_hash(isi)
        self.lokasi.parent.mkdir(parents=True, exist_ok=True)
        with self.lokasi.open("a", encoding="utf-8") as f:
            f.write(json.dumps(isi, ensure_ascii=False) + "\n")
        self._hash_akhir = isi["hash"]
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
        return True, None
