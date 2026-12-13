# katalog_buku/penyimpanan.py
# Class yang bertugas menyimpan dan memuat katalog ke/dari file JSON.

import json
from pathlib import Path

from models import Buku


class PenyimpananJSON:
    """Jembatan antara list object Buku dan file JSON di disk."""

    def __init__(self, lokasi):
        self.lokasi = Path(lokasi)

    def muat(self):
        """Kembalikan list object Buku dari file JSON."""
        try:
            with self.lokasi.open(encoding="utf-8") as f:
                data = json.load(f)
        except FileNotFoundError:
            print(f"[info] {self.lokasi.name} belum ada, "
                  "katalog dimulai kosong.")
            return []
        except json.JSONDecodeError as e:
            cadangan = self.lokasi.with_suffix(".rusak")
            self.lokasi.replace(cadangan)
            print(f"[peringatan] File rusak di baris {e.lineno}. "
                  f"Dipindah ke {cadangan.name}.")
            return []

        katalog = []
        for nomor, item in enumerate(data, start=1):
            try:
                katalog.append(Buku.from_dict(item))
            except (KeyError, ValueError, TypeError) as e:
                print(f"[peringatan] Data ke-{nomor} dilewati: {e!r}")
        return katalog

    def simpan(self, katalog):
        """Tulis seluruh katalog ke file JSON secara aman."""
        self.lokasi.parent.mkdir(parents=True, exist_ok=True)
        sementara = self.lokasi.with_suffix(".tmp")
        with sementara.open("w", encoding="utf-8") as f:
            json.dump([b.to_dict() for b in katalog], f,
                      indent=2, ensure_ascii=False)
        sementara.replace(self.lokasi)
