# p9_08_json_file.py
# Menyimpan dan membaca data Python ke/dari file JSON.

import json
from pathlib import Path

katalog = [
    {"kode": "B001", "judul": "Laskar Pelangi",
     "penulis": "Andrea Hirata", "tahun": 2005, "stok": 3},
    {"kode": "B002", "judul": "Bumi Manusia",
     "penulis": "Pramoedya A. Toer", "tahun": 1980, "stok": 2},
]

berkas = Path("katalog.json")
with berkas.open("w", encoding="utf-8") as f:
    json.dump(katalog, f, indent=2, ensure_ascii=False)
print("Tersimpan ke", berkas)

with berkas.open(encoding="utf-8") as f:
    data = json.load(f)

print("Tipe data hasil load:", type(data).__name__)
print("Tipe elemen pertama :", type(data[0]).__name__)
print("Jumlah buku         :", len(data))
for item in data:
    print(f"- {item['judul']} ({item['tahun']})")
