# p9_05_pathlib.py
# Mengelola lokasi file dengan pathlib.Path.

from pathlib import Path

folder_data = Path("data")
folder_data.mkdir(exist_ok=True)       # buat folder jika belum ada

berkas = folder_data / "catatan.txt"   # operator / menyambung path
berkas.write_text("Catatan pertama\nCatatan kedua\n",
                  encoding="utf-8")

print("Lokasi file :", berkas)
print("Nama file   :", berkas.name)
print("Ekstensi    :", berkas.suffix)
print("Sudah ada?  :", berkas.exists())
print("Ukuran      :", berkas.stat().st_size, "byte")

for baris in berkas.read_text(encoding="utf-8").splitlines():
    print("-", baris)
