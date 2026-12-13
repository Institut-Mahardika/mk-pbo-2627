# katalog_v2/coba_memori.py
# Mencoba repository memori langsung, tanpa menu dan tanpa file.

from models import Buku
from repository import BukuTidakDitemukanError, MemoriBukuRepository

repo = MemoriBukuRepository()
repo.tambah(Buku("B001", "Laskar Pelangi", "Andrea Hirata", 2005, 3))
repo.tambah(Buku("B002", "Bumi Manusia", "Pramoedya A. Toer", 1980, 2))
print("Jumlah buku :", len(repo.semua()))
print("Total stok  :", repo.total_stok())
print("Cari 'pram' :", [b.kode for b in repo.cari("pram")])
try:
    repo.cari_kode("B999")
except BukuTidakDitemukanError as e:
    print("Tidak ada   :", e)
try:
    repo.tambah(Buku("b001", "Duplikat", "X", 2020))
except ValueError as e:
    print("Ditolak     :", e)
