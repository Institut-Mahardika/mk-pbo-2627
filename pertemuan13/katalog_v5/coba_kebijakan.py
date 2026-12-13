# coba_kebijakan.py
# Percobaan: memeriksa kebijakan kata sandi. Jalankan:
#   python coba_kebijakan.py

from utils.sandi import KebijakanSandi, buat_hash, cocok

CALON = [("pendek", "sari"), ("sari-dewi-123", "sari-dewi-123"),
         ("Password123", "sari"), ("kereta-api-pagi-hari", "sari")]

for sandi, username in CALON:
    try:
        KebijakanSandi.periksa(sandi, username)
        print(f"{sandi!r:26} DITERIMA")
    except ValueError as e:
        print(f"{sandi!r:26} DITOLAK: {e}")

h = buat_hash("kereta-api-pagi-hari")
print("\nhash tersimpan:", h[:34] + "...")
print("cocok (benar):", cocok("kereta-api-pagi-hari", h))
print("cocok (salah):", cocok("kereta-api-pagi-hari!", h))
