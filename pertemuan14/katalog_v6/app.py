# app.py
# Titik masuk Katalog Buku versi 6: Flask (MVC) siap deployment.
# Semua pengaturan datang dari variabel lingkungan lewat
# konfigurasi.py; ada /healthz dan header keamanan. Fitur: session,
# login/logout, dan RBAC.
# create_app() adalah application factory: repository disuntikkan dari
# luar, sehingga pengujian dapat memakai data sementara.
# Pengembangan: flask --app app run --debug --port 5001
# Produksi    : gunicorn wsgi:app

import logging
import time
from pathlib import Path

from flask import Flask, render_template
from werkzeug.middleware.proxy_fix import ProxyFix

from controller.auth_controller import auth_bp
from controller.buku_controller import buku_bp
from controller.keamanan import (aktor_sekarang, muat_pengguna,
                                 periksa_csrf, token_csrf)
from controller.sistem import header_keamanan, sistem_bp
from konfigurasi import muat_konfigurasi
from layanan.auth import LayananAuth
from repo.buku_repository import JsonBukuRepository
from repo.pengguna_repository import PenggunaRepository
from utils.audit import JejakAudit
from utils.konfigurasi_log import siapkan_logging

logger = logging.getLogger(__name__)


def buat_repo(folder, level="INFO"):
    """Rakit repository produksi: log, audit trail, dan katalog.json."""
    siapkan_logging(Path(folder) / "log", level)
    # Log akses Werkzeug memuat URL lengkap (termasuk ?q=nama), jadi
    # hanya ditampilkan di konsol dan tidak ikut masuk app.log.
    akses = logging.getLogger("werkzeug")
    akses.setLevel(logging.INFO)
    akses.propagate = False
    akses.addHandler(logging.StreamHandler())
    # Aktor audit diambil dari pengguna yang sedang login (fungsi).
    audit = JejakAudit(Path(folder) / "audit.jsonl",
                       aktor=aktor_sekarang)
    return JsonBukuRepository(Path(folder) / "katalog.json", audit)


def create_app(konfigurasi=None, *, repo=None, pengguna_repo=None,
               folder_data=None, jam=time.monotonic):
    if konfigurasi is None:
        konfigurasi = muat_konfigurasi()
    folder = folder_data or konfigurasi.folder_data
    app = Flask(__name__)
    app.config.update(konfigurasi.untuk_flask())
    app.config["APP_ENV"] = konfigurasi.nama
    if konfigurasi.proxy_dipercaya > 0:
        n = konfigurasi.proxy_dipercaya
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=n, x_proto=n,
                                x_host=n, x_prefix=n)
    app.register_blueprint(sistem_bp)
    app.after_request(header_keamanan)
    app.config["REPO"] = repo if repo is not None \
        else buat_repo(folder, konfigurasi.log_level)
    app.config["PENGGUNA"] = pengguna_repo \
        if pengguna_repo is not None \
        else PenggunaRepository(Path(folder) / "pengguna.json")
    app.config["AUTH"] = LayananAuth(app.config["PENGGUNA"],
                                     app.config["REPO"].audit, jam)
    app.register_blueprint(buku_bp)

    app.before_request(muat_pengguna)
    app.before_request(periksa_csrf)

    @app.context_processor
    def sisipkan_csrf():
        return {"csrf_token": token_csrf}

    app.register_blueprint(auth_bp)

    @app.errorhandler(403)
    def dilarang(galat):
        return render_template("403.html"), 403

    @app.errorhandler(404)
    def tidak_ditemukan(galat):
        return render_template("404.html"), 404

    for pesan in konfigurasi.peringatan():
        logger.warning(pesan)
    return app


if __name__ == "__main__":
    # Hanya untuk pengembangan lokal. Produksi memakai wsgi.py.
    konfig = muat_konfigurasi()
    create_app(konfig).run(port=5001, debug=konfig.debug)
