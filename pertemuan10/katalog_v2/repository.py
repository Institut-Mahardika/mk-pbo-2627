# katalog_v2/repository.py
# Pola Repository: satu-satunya pintu untuk mengakses data Buku.

import json
from abc import ABC, abstractmethod
from pathlib import Path

from models import Buku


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
    """Memori ditambah persistence: setiap perubahan ditulis ke JSON."""

    def __init__(self, lokasi):
        super().__init__()
        self.lokasi = Path(lokasi)
        self.peringatan = []              # pesan untuk ditampilkan UI
        self._muat()

    def _muat(self):
        try:
            with self.lokasi.open(encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            return
        except json.JSONDecodeError as e:
            cadangan = self.lokasi.with_suffix(".rusak")
            self.lokasi.replace(cadangan)
            self.peringatan.append(
                f"File rusak (baris {e.lineno}), "
                f"dipindah ke {cadangan.name}")
            return
        for nomor, item in enumerate(data, start=1):
            try:
                buku = Buku.from_dict(item)
                self._data[buku.kode] = buku
            except (KeyError, ValueError, TypeError) as e:
                self.peringatan.append(
                    f"Data ke-{nomor} dilewati: {e!r}")

    def _simpan(self):
        self.lokasi.parent.mkdir(parents=True, exist_ok=True)
        sementara = self.lokasi.with_suffix(".tmp")
        with sementara.open("w", encoding="utf-8") as f:
            json.dump([b.to_dict() for b in self.semua()], f,
                      indent=2, ensure_ascii=False)
        sementara.replace(self.lokasi)

    def tambah(self, buku):
        super().tambah(buku)
        self._simpan()
        return buku

    def ubah_stok(self, kode, stok_baru):
        buku = super().ubah_stok(kode, stok_baru)
        self._simpan()
        return buku

    def hapus(self, kode):
        buku = super().hapus(kode)
        self._simpan()
        return buku
