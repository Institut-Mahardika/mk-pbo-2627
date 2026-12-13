# controller/buku_controller.py
# Controller: menerima request, memanggil Model lewat Repository, lalu
# memilih View (template). Tidak ada open, json, print, atau input.

from flask import (Blueprint, abort, current_app, flash, redirect,
                   render_template, request, url_for)

from controller.keamanan import izin_wajib
from domain.models import Buku
from repo.buku_repository import BukuTidakDitemukanError

buku_bp = Blueprint("buku", __name__)


def repo():
    """Repository milik aplikasi ini (disuntikkan oleh create_app)."""
    return current_app.config["REPO"]


@buku_bp.route("/")
@izin_wajib("buku.lihat")
def daftar():
    q = request.args.get("q", "").strip()
    hasil = repo().cari(q) if q else repo().semua()
    return render_template("buku/daftar.html", daftar=hasil, q=q,
                           total=repo().total_stok())


@buku_bp.route("/buku/baru", methods=["GET", "POST"])
@izin_wajib("buku.kelola")
def tambah():
    if request.method != "POST":
        return render_template("buku/form.html", nilai={})
    nilai = request.form
    try:
        buku = Buku(nilai.get("kode", ""), nilai.get("judul", ""),
                    nilai.get("penulis", ""), nilai.get("tahun", ""),
                    nilai.get("stok", "1"))
        repo().tambah(buku)
    except ValueError as e:
        flash(str(e), "galat")
        return render_template("buku/form.html", nilai=nilai), 400
    flash(f"Buku {buku.kode} ditambahkan", "sukses")
    return redirect(url_for("buku.daftar"))


@buku_bp.route("/buku/<kode>/stok", methods=["POST"])
@izin_wajib("buku.kelola")
def ubah_stok(kode):
    try:
        buku = repo().ubah_stok(kode, request.form.get("stok", ""))
    except BukuTidakDitemukanError:
        abort(404)
    except ValueError as e:
        flash(str(e), "galat")
    else:
        flash(f"Stok {buku.kode} menjadi {buku.stok}", "sukses")
    return redirect(url_for("buku.daftar"))


@buku_bp.route("/buku/<kode>/hapus", methods=["POST"])
@izin_wajib("buku.kelola")
def hapus(kode):
    try:
        buku = repo().hapus(kode)
    except BukuTidakDitemukanError:
        abort(404)
    flash(f"Buku {buku.kode} dihapus", "sukses")
    return redirect(url_for("buku.daftar"))
