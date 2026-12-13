# katalog_v2/coba_kontrak.py
# Kontrak (abstract class) tidak dapat dibuat menjadi object.

from repository import BukuRepository

try:
    BukuRepository()
except TypeError as e:
    print("TypeError:", e)
