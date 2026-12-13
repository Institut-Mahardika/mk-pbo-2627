# wsgi.py
# Titik masuk untuk WSGI server (Gunicorn, Waitress, PythonAnywhere).
# Server memuat objek bernama "app" dari berkas ini:
#   gunicorn wsgi:app
#   waitress-serve --listen=127.0.0.1:8000 wsgi:app
# Berkas ini TIDAK memanggil app.run(): server produksi yang
# menjalankan aplikasinya, bukan server pengembangan Flask.

from app import create_app
from konfigurasi import muat_konfigurasi

app = create_app(muat_konfigurasi(bawaan="production"))
