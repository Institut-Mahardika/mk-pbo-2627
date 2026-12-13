# coba_peran.py
# Percobaan 3: matriks peran dan izin (RBAC). Jalankan:
#   python coba_peran.py

from domain.pengguna import PERAN

IZIN = ["buku.lihat", "buku.kelola"]

print(f"{'izin':<14}" + "".join(f"{nama:<10}" for nama in PERAN))
for izin in IZIN:
    baris = "".join(f"{'ya' if p.boleh(izin) else '-':<10}"
                    for p in PERAN.values())
    print(f"{izin:<14}{baris}")
