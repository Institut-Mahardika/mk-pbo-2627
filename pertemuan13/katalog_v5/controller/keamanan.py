# controller/keamanan.py
# Penjaga akses pada lapisan Controller: login, izin (RBAC), dan CSRF.
# Pemeriksaan WAJIB dilakukan di server. Menyembunyikan tombol di
# template hanya kenyamanan, bukan keamanan.

import hmac
import secrets
from functools import wraps
from urllib.parse import urlsplit

from flask import (abort, current_app, flash, g, has_request_context,
                   redirect, request, session, url_for)

from repo.pengguna_repository import PenggunaTidakDitemukanError

KUNCI_SESI = "uid"
KUNCI_CSRF = "csrf"


def aktor_sekarang():
    """Nama aktor untuk audit: pengguna yang sedang login, atau tamu."""
    if has_request_context() and g.get("pengguna") is not None:
        return g.pengguna.username
    return "tamu"


def layanan():
    return current_app.config["AUTH"]


def muat_pengguna():
    """before_request: isi g.pengguna dari session (atau None)."""
    g.pengguna = None
    uid = session.get(KUNCI_SESI)
    if uid:
        try:
            g.pengguna = current_app.config["PENGGUNA"].cari(uid)
        except PenggunaTidakDitemukanError:
            session.clear()


def token_csrf():
    """Token CSRF milik session ini (dibuat bila belum ada)."""
    if KUNCI_CSRF not in session:
        session[KUNCI_CSRF] = secrets.token_urlsafe(32)
    return session[KUNCI_CSRF]


def periksa_csrf():
    """before_request: tolak POST tanpa token CSRF yang cocok."""
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return
    kirim = request.form.get("csrf_token", "")
    simpan = session.get(KUNCI_CSRF, "")
    if not simpan or not hmac.compare_digest(kirim, simpan):
        abort(403)


def tujuan_aman(tujuan, cadangan):
    """Terima tujuan redirect hanya bila alamat dalam situs ini."""
    if not tujuan or not tujuan.startswith("/"):
        return cadangan
    bagian = urlsplit(tujuan)
    if (tujuan.startswith("//") or "\\" in tujuan
            or bagian.scheme or bagian.netloc):
        return cadangan
    return tujuan


def login_wajib(fungsi):
    """Dekorator: hanya untuk pengguna yang sudah login."""
    @wraps(fungsi)
    def dibungkus(*args, **kwargs):
        if g.pengguna is None:
            flash("Silakan masuk terlebih dulu", "galat")
            return redirect(url_for("auth.masuk",
                                    next=request.full_path.rstrip("?")))
        return fungsi(*args, **kwargs)
    return dibungkus


def izin_wajib(izin):
    """Dekorator: login wajib, dan pengguna harus punya izin tertentu."""
    def penghias(fungsi):
        @wraps(fungsi)
        @login_wajib
        def dibungkus(*args, **kwargs):
            if not g.pengguna.boleh(izin):
                abort(403)
            return fungsi(*args, **kwargs)
        return dibungkus
    return penghias
