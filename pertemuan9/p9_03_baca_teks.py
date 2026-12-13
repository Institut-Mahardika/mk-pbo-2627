# p9_03_baca_teks.py
# Tiga cara membaca file teks.

print("== Cara 1: read() membaca seluruh isi ==")
with open("daftar_judul.txt", "r", encoding="utf-8") as f:
    isi = f.read()
print(isi, end="")
print("Jumlah karakter:", len(isi))

print("== Cara 2: readlines() menghasilkan list baris ==")
with open("daftar_judul.txt", encoding="utf-8") as f:
    semua_baris = f.readlines()
print(semua_baris)

print("== Cara 3: perulangan baris demi baris ==")
with open("daftar_judul.txt", encoding="utf-8") as f:
    f.readline()                    # baca lalu abaikan baris judul
    for nomor, baris in enumerate(f, start=1):
        print(f"{nomor}. {baris.strip()}")
