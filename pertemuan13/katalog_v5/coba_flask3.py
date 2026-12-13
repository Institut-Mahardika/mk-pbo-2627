# coba_flask3.py
# Form POST, pola Post/Redirect/Get, dan pesan flash.
# Jalankan: python coba_flask3.py lalu buka http://127.0.0.1:5001/

from flask import (Flask, flash, redirect, render_template_string,
                   request, url_for)

app = Flask(__name__)
app.config["SECRET_KEY"] = "hanya-untuk-belajar"   # dibutuhkan flash()

CATATAN = []

HALAMAN = """
{% for kategori, isi in get_flashed_messages(with_categories=true) %}
<p class="{{ kategori }}">[{{ kategori }}] {{ isi }}</p>
{% endfor %}
<form method="post">
  <input name="teks" placeholder="Tulis catatan">
  <button>Simpan</button>
</form>
<ol>{% for c in catatan %}<li>{{ c }}</li>{% endfor %}</ol>
"""


@app.route("/", methods=["GET", "POST"])
def beranda():
    if request.method == "POST":
        teks = request.form.get("teks", "").strip()
        if teks:
            CATATAN.append(teks)
            flash("Catatan tersimpan", "sukses")
        else:
            flash("Catatan tidak boleh kosong", "galat")
        return redirect(url_for("beranda"))      # Post/Redirect/Get
    return render_template_string(HALAMAN, catatan=CATATAN)


if __name__ == "__main__":
    app.run(port=5001, debug=True)
