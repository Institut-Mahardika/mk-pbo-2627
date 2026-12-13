# coba_konfigurasi.py
# Langkah 2: mencoba muat_konfigurasi() dengan kamus buatan sendiri,
# tanpa menyentuh variabel lingkungan sungguhan.

from konfigurasi import KonfigurasiError, muat_konfigurasi

print(muat_konfigurasi({}))
produksi = muat_konfigurasi({"APP_ENV": "production",
                             "SECRET_KEY": "a" * 40,
                             "COOKIE_AMAN": "1",
                             "TRUSTED_PROXIES": "1"})
print(produksi)
print(produksi.peringatan())

salah = [{"APP_ENV": "production"},
         {"APP_ENV": "production", "SECRET_KEY": "pendek"},
         {"APP_ENV": "production", "SECRET_KEY": "a" * 40,
          "FLASK_DEBUG": "1"},
         {"APP_ENV": "staging"},
         {"COOKIE_AMAN": "mungkin"}]
for env in salah:
    try:
        muat_konfigurasi(env)
    except KonfigurasiError as e:
        print("KonfigurasiError:", e)
