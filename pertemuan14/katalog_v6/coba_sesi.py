# coba_sesi.py
# Percobaan 1: seperti apa session Flask? Tanpa server: pakai test client.
# Jalankan: python coba_sesi.py

import base64
import json

from flask import Flask, session

app = Flask(__name__)
app.config["SECRET_KEY"] = "kunci-rahasia-percobaan"


@app.route("/hitung")
def hitung():
    session["kunjungan"] = session.get("kunjungan", 0) + 1
    session["nama"] = "Sari"
    return f"Kunjungan ke-{session['kunjungan']}"


def isi_cookie(nilai):
    """Bagian payload cookie session (sebelum tanda titik pertama)."""
    payload = nilai.split(".")[0]
    payload += "=" * (-len(payload) % 4)
    return json.loads(base64.urlsafe_b64decode(payload))


klien = app.test_client()
for _ in range(3):
    print(klien.get("/hitung").get_data(as_text=True))

cookie = klien.get_cookie("session")
print("Cookie :", cookie.value[:60], "...")
print("Isinya :", isi_cookie(cookie.value))
print("-> Isi cookie TERBACA siapa pun, hanya tidak bisa DIUBAH.")

# Gagal itu penting: ubah satu karakter pada cookie.
rusak = cookie.value[:-3] + ("AAA" if not cookie.value.endswith("AAA")
                             else "BBB")
penyerang = app.test_client()
penyerang.set_cookie("session", rusak)
print("Cookie dirusak ->", penyerang.get("/hitung").get_data(
    as_text=True), "(session dianggap kosong, mulai dari 1)")
