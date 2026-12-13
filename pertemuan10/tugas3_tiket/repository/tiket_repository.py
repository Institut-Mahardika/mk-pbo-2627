# repository/tiket_repository.py
# Repository/DataManager: satu-satunya class yang menyentuh data.json.

import json
from pathlib import Path

from models import Tiket


class TiketTidakDitemukanError(Exception):
    """Dilempar ketika ID tiket yang dicari tidak ada."""


class TiketRepository:
    """Mengelola seluruh data tiket: memuat, mengubah, dan menyimpan."""

    def __init__(self, lokasi):
        self.lokasi = Path(lokasi)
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
        """Baca data.json ke self._tiket dan self._id_terakhir.

        - File belum ada: biarkan kosong (jangan error).
        - JSON rusak: pindahkan ke .rusak, tambahkan pesan ke
          self.peringatan, lalu lanjut dengan data kosong.
        - Satu data tidak sah: lewati, tambahkan pesan ke peringatan.
        - Pastikan self._id_terakhir >= nomor ID terbesar di file.
        """
        try:
            with self.lokasi.open(encoding="utf-8") as f:
                isi = json.load(f)
        except FileNotFoundError:
            return
        except json.JSONDecodeError as e:
            cadangan = self.lokasi.with_suffix(".rusak")
            self.lokasi.replace(cadangan)
            self.peringatan.append(
                f"File rusak (baris {e.lineno}), "
                f"dipindah ke {cadangan.name}")
            return
        try:
            self._id_terakhir = int(isi.get("id_terakhir", 0))
            daftar = isi["tiket"]
        except (AttributeError, KeyError, TypeError, ValueError) as e:
            self.peringatan.append(f"Struktur file tidak sah: {e!r}")
            return
        for nomor, item in enumerate(daftar, start=1):
            try:
                tiket = Tiket.from_dict(item)
                self._id_terakhir = max(
                    self._id_terakhir, self._angka_id(tiket.id_tiket))
                self._tiket.append(tiket)
            except (KeyError, ValueError, TypeError, IndexError) as e:
                self.peringatan.append(
                    f"Data ke-{nomor} dilewati: {e!r}")

    def _simpan(self):
        """Tulis self._tiket dan self._id_terakhir ke file.

        Tulis ke file .tmp dahulu, lalu replace() agar atomik.
        Bentuk isi: {"id_terakhir": n, "tiket": [ ... ]}
        """
        self.lokasi.parent.mkdir(parents=True, exist_ok=True)
        sementara = self.lokasi.with_suffix(".tmp")
        isi = {"id_terakhir": self._id_terakhir,
               "tiket": [t.to_dict() for t in self._tiket]}
        with sementara.open("w", encoding="utf-8") as f:
            json.dump(isi, f, indent=2, ensure_ascii=False)
        sementara.replace(self.lokasi)

    def tambah(self, tiket):
        """Tambahkan tiket, simpan, lalu kembalikan tiket.

        ID ganda ditolak dengan ValueError. Perbarui _id_terakhir.
        """
        if any(t.id_tiket == tiket.id_tiket for t in self._tiket):
            raise ValueError(f"ID {tiket.id_tiket} sudah dipakai")
        self._tiket.append(tiket)
        self._id_terakhir = max(
            self._id_terakhir, self._angka_id(tiket.id_tiket))
        self._simpan()
        return tiket

    def cari_id(self, id_tiket):
        """Kembalikan Tiket dengan ID tersebut.

        Abaikan spasi dan huruf besar kecil. Jika tidak ada, lempar
        TiketTidakDitemukanError.
        """
        kunci = str(id_tiket).strip().upper()
        for tiket in self._tiket:
            if tiket.id_tiket == kunci:
                return tiket
        raise TiketTidakDitemukanError(kunci)

    def cari_nama(self, kata_kunci):
        """List tiket yang namanya memuat kata_kunci.

        Tidak peka huruf besar kecil. Tidak ada hasil: list kosong.
        """
        kata = str(kata_kunci).strip().lower()
        return [t for t in self._tiket
                if kata in t.nama_penumpang.lower()]

    def ubah(self, id_tiket, tanggal=None, kelas=None):
        """Ubah tiket lalu simpan, kembalikan tiketnya.

        Gunakan Tiket.ubah() agar validasi dan hitung ulang harga
        dilakukan model. ID tidak ada: TiketTidakDitemukanError.
        """
        tiket = self.cari_id(id_tiket)
        tiket.ubah(tanggal=tanggal, kelas=kelas)   # atomik
        self._simpan()
        return tiket

    def hapus(self, id_tiket):
        """Hapus tiket, simpan, kembalikan tiket yang dihapus.

        ID tidak ada: TiketTidakDitemukanError.
        """
        tiket = self.cari_id(id_tiket)
        self._tiket.remove(tiket)
        self._simpan()
        return tiket

    def total_pendapatan(self):
        """Jumlah harga seluruh tiket."""
        return sum(t.harga for t in self._tiket)
