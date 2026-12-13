# p9_11_muat_aman.py
# Membaca file JSON dengan aman dan menyimpan secara atomik.

import json
from pathlib import Path


def muat_json(berkas, bawaan):
    """Kembalikan isi file JSON, atau nilai bawaan jika gagal."""
    berkas = Path(berkas)
    try:
        with berkas.open(encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"[info] {berkas.name} belum ada, "
              "mulai dari data kosong.")
        return bawaan
    except json.JSONDecodeError as e:
        cadangan = berkas.with_suffix(".rusak")
        berkas.replace(cadangan)
        print(f"[peringatan] {berkas.name} rusak (baris {e.lineno}, "
              f"kolom {e.colno}), dipindah ke {cadangan.name}.")
        return bawaan


def simpan_json(berkas, data):
    """Tulis ke file sementara dulu, lalu ganti file asli."""
    berkas = Path(berkas)
    berkas.parent.mkdir(parents=True, exist_ok=True)
    sementara = berkas.with_suffix(".tmp")
    with sementara.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    sementara.replace(berkas)          # ganti sekaligus (atomik)


lokasi = Path("data") / "stok.json"

print("Skenario 1: file belum ada")
lokasi.unlink(missing_ok=True)
print("Hasil:", muat_json(lokasi, []))

print("Skenario 2: simpan lalu muat ulang")
simpan_json(lokasi, [{"kode": "B001", "stok": 3}])
print("Hasil:", muat_json(lokasi, []))

print("Skenario 3: file rusak (koma berlebih di akhir list)")
lokasi.write_text('[{"kode": "B001", "stok": 3},]', encoding="utf-8")
print("Hasil:", muat_json(lokasi, []))
