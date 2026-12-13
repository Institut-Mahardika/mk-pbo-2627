# controller/auth_controller.py
# Controller autentikasi: masuk, keluar, dan daftar akun.
# Controller hanya menerjemahkan request menjadi pemanggilan layanan
# (LayananAuth) dan hasilnya menjadi session, flash, atau redirect.

from flask import (Blueprint, flash, g, redirect, render_template,
                   request, session, url_for)

from controller.keamanan import (KUNCI_SESI, layanan, login_wajib,
                                 tujuan_aman)
from layanan.auth import AkunTerkunci, GalatAutentikasi

auth_bp = Blueprint("auth", __name__)


def _beranda():
    return url_for("tiket.daftar")


@auth_bp.route("/masuk", methods=["GET", "POST"])
def masuk():
    tujuan = request.values.get("next", "")
    if g.pengguna is not None:
        return redirect(_beranda())
    if request.method == "GET":
        return render_template("masuk.html", username="",
                               tujuan=tujuan)
    username = request.form.get("username", "")
    try:
        pengguna = layanan().masuk(username, request.form.get("sandi", ""),
                                  request.remote_addr or "")
    except AkunTerkunci as e:
        flash(str(e), "galat")
        return render_template("masuk.html", username=username,
                               tujuan=tujuan), 429
    except GalatAutentikasi as e:
        flash(str(e), "galat")
        return render_template("masuk.html", username=username,
                               tujuan=tujuan), 401
    session.clear()
    session[KUNCI_SESI] = pengguna.username
    session.permanent = True
    flash(f"Selamat datang, {pengguna.nama}", "sukses")
    return redirect(tujuan_aman(tujuan, _beranda()))


@auth_bp.route("/keluar", methods=["POST"])
def keluar():
    if g.pengguna is not None:
        layanan().keluar(g.pengguna)
    session.clear()
    flash("Anda sudah keluar", "sukses")
    return redirect(url_for("auth.masuk"))


@auth_bp.route("/daftar", methods=["GET", "POST"])
def daftar():
    if request.method == "GET":
        return render_template("daftar_akun.html", nilai={})
    nilai = request.form
    try:
        sandi = nilai.get("sandi", "")
        if sandi != nilai.get("ulang", ""):
            raise ValueError("Kata sandi dan ulangannya tidak sama")
        layanan().daftar(nilai.get("username", ""),
                         nilai.get("nama", ""), sandi)
    except ValueError as e:
        flash(str(e), "galat")
        return render_template("daftar_akun.html", nilai=nilai), 400
    flash("Akun dibuat. Silakan masuk.", "sukses")
    return redirect(url_for("auth.masuk"))


@auth_bp.route("/akun/sandi", methods=["GET", "POST"])
@login_wajib
def ganti_sandi():
    """Latihan 2: ganti kata sandi akun yang sedang login."""
    if request.method == "GET":
        return render_template("ganti_sandi.html")
    nilai = request.form
    try:
        if nilai.get("sandi_baru", "") != nilai.get("ulang", ""):
            raise ValueError("Kata sandi baru dan ulangannya tidak sama")
        layanan().ganti_sandi(g.pengguna, nilai.get("sandi_lama", ""),
                              nilai.get("sandi_baru", ""))
    except ValueError as e:
        flash(str(e), "galat")
        return render_template("ganti_sandi.html"), 400
    session.clear()                       # paksa masuk ulang
    flash("Kata sandi diganti. Silakan masuk kembali.", "sukses")
    return redirect(url_for("auth.masuk"))


@auth_bp.route("/saya")
@login_wajib
def profil():
    """Latihan 5: nama, peran, dan izin pengguna yang login."""
    return render_template("profil.html",
                           izin=sorted(g.pengguna.peran.izin))
