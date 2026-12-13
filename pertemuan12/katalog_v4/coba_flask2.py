# coba_flask2.py
# Template Jinja2: perulangan, kondisi, filter, dan autoescape.
# Jalankan: python coba_flask2.py lalu buka http://127.0.0.1:5001/

from flask import Flask, render_template_string

app = Flask(__name__)

BUKU = [
    {"judul": "Laskar Pelangi", "tahun": 2005, "stok": 3},
    {"judul": "Bumi Manusia", "tahun": 1980, "stok": 0},
    {"judul": "Cantik Itu Luka", "tahun": 2002, "stok": 1},
]

HALAMAN = """
<h1>Daftar {{ judul|upper }}</h1>
<ul>
{% for b in buku %}
  <li>{{ loop.index }}. {{ b.judul }} ({{ b.tahun }}),
      stok {{ b.stok }}{% if b.stok == 0 %} <em>habis</em>{% endif %}</li>
{% else %}
  <li>(kosong)</li>
{% endfor %}
</ul>
<p>Total stok: {{ buku|sum(attribute="stok") }}</p>
"""


@app.route("/")
def beranda():
    return render_template_string(HALAMAN, judul="buku", buku=BUKU)


@app.route("/salam/<nama>")
def salam(nama):
    # Jinja2 mengubah < dan > menjadi &lt; dan &gt; secara otomatis.
    return render_template_string("<p>Halo, {{ nama }}!</p>", nama=nama)


if __name__ == "__main__":
    app.run(port=5001, debug=True)
