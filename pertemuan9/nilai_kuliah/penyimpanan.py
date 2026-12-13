# nilai_kuliah/penyimpanan.py
# Menyimpan dan memuat daftar MataKuliah ke/dari file JSON.

import json
from pathlib import Path

from models import MataKuliah


class PenyimpananNilai:
    def __init__(self, lokasi):
        self.lokasi = Path(lokasi)

    def muat(self):
        """Kembalikan list MataKuliah. File belum ada: list kosong."""
        try:
            with open(self.lokasi, encoding="utf-8") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
        return [MataKuliah.from_dict(item) for item in data]

    def simpan(self, daftar):
        """Tulis seluruh daftar ke file JSON."""
        self.lokasi.parent.mkdir(parents=True, exist_ok=True)
        data = [mk.to_dict() for mk in daftar]
        with open(self.lokasi, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
