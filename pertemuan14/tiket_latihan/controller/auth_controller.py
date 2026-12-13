# controller/auth_controller.py
# Controller autentikasi: masuk, keluar, dan daftar akun.
# Controller hanya menerjemahkan request menjadi pemanggilan layanan
# (LayananAuth) dan hasilnya menjadi session, flash, atau redirect.

from flask import (Blueprint, flash, g, redirect, render_template,
                   request, session, url_for)

from controller.keamanan import KUNCI_SESI, layanan, tujuan_aman
from layanan.auth import AkunTerkunci, GalatAutentikasi

auth_bp = Blueprint("auth", __name__)


def _beranda():
    return url_for("tiket.daftar")


@auth_bp.route("/masuk", methods=["GET", "POST"])
def masuk():
    tujuan = request.values.get("next", "")
    if g.pengguna is not None:
        return redirect(_beranda())
    if request.method != "POST":
        return render_template("masuk.html", username="",
                               tujuan=tujuan)
    username = request.form.get("username", "")
    try:
        pengguna = layanan().masuk(username, request.form.get("sandi", ""))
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
    if request.method != "POST":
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
