# coba_flask1.py
# Aplikasi Flask terkecil: route, variabel URL, dan konversi tipe.
# Jalankan: python coba_flask1.py lalu buka http://127.0.0.1:5001/

from flask import Flask

app = Flask(__name__)


@app.route("/")
def beranda():
    return "Halo dari Flask!"


@app.route("/salam/<nama>")
def salam(nama):
    # Peringatan: nama dikirim apa adanya (tanpa escape).
    # Lihat coba_flask2.py untuk cara yang aman.
    return f"Halo, {nama}!"


@app.route("/kuadrat/<int:n>")
def kuadrat(n):
    return f"{n} x {n} = {n * n}"


if __name__ == "__main__":
    app.run(port=5001, debug=True)
