# p9_04_mode_file.py
# Mode "a" (append), mode "x" (exclusive create), dan file yang hilang.

with open("daftar_judul.txt", "a", encoding="utf-8") as f:
    f.write("Cantik Itu Luka\n")
print("Satu judul ditambahkan di akhir file.")

with open("daftar_judul.txt", encoding="utf-8") as f:
    print("Jumlah baris sekarang:", len(f.readlines()))

try:
    with open("daftar_judul.txt", "x", encoding="utf-8") as f:
        f.write("isi baru")
except FileExistsError:
    print("Mode x menolak: file daftar_judul.txt sudah ada.")

try:
    with open("tidak_ada.txt", encoding="utf-8") as f:
        print(f.read())
except FileNotFoundError as e:
    print("Gagal membaca:", e)
