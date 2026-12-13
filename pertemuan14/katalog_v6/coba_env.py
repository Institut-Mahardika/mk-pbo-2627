# coba_env.py
# Langkah 1: variabel lingkungan (environment variable) selalu berupa
# TEKS. Percobaan ini memperlihatkan jebakan yang membuat kita perlu
# fungsi pengubah seperti _ke_bool dan _ke_int.

import os

os.environ["COOKIE_AMAN"] = "0"
os.environ["TRUSTED_PROXIES"] = "2"

nilai = os.environ.get("COOKIE_AMAN")
print("COOKIE_AMAN      =", repr(nilai))
print("bool('0')        =", bool(nilai), "  <- jebakan: teks tidak kosong")
print("nilai == '1'     =", nilai == "1")

proxy = os.environ.get("TRUSTED_PROXIES")
print("proxy + 1        =", end=" ")
try:
    print(proxy + 1)
except TypeError as e:
    print("TypeError:", e)
print("int(proxy) + 1   =", int(proxy) + 1)

print("tidak ada        =", os.environ.get("TIDAK_ADA"))
print("dengan bawaan    =", os.environ.get("TIDAK_ADA", "data"))
try:
    os.environ["TIDAK_ADA"]
except KeyError as e:
    print("os.environ[...]  = KeyError:", e)
