# p9_02_tulis_teks.py
# Menulis file teks dengan open() mode "w" dan pernyataan with.

daftar_judul = [
    "Laskar Pelangi",
    "Bumi Manusia",
    "Ronggeng Dukuh Paruk",
]

with open("daftar_judul.txt", "w", encoding="utf-8") as f:
    f.write("DAFTAR JUDUL BUKU\n")
    for judul in daftar_judul:
        f.write(judul + "\n")

print("File daftar_judul.txt berhasil ditulis.")
print("Apakah file sudah ditutup?", f.closed)
