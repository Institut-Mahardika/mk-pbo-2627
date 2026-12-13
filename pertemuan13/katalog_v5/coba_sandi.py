# coba_sandi.py
# Percobaan 2: menyimpan kata sandi dengan benar. Jalankan:
#   python coba_sandi.py

import hashlib

from werkzeug.security import check_password_hash, generate_password_hash

sandi = "kereta-api-pagi-hari"

print("SHA-256 polos (jangan dipakai untuk sandi):")
print(" ", hashlib.sha256(sandi.encode()).hexdigest())
print(" ", hashlib.sha256(sandi.encode()).hexdigest(),
      "<- selalu sama: mudah ditebak lewat tabel hash")

h1 = generate_password_hash(sandi)
h2 = generate_password_hash(sandi)
print("\nwerkzeug (scrypt + salt acak):")
print(" ", h1)
print(" ", h2, "<- beda walau sandinya sama")
print("\nSama?", h1 == h2)
print("Cocok (benar)?", check_password_hash(h1, sandi))
print("Cocok (salah)?", check_password_hash(h1, "sandi-salah-123"))
