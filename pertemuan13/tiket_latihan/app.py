# app.py
# Titik masuk aplikasi web Sistem Tiket Kereta Api (Flask, MVC),
# kini dengan login, session, dan kontrol akses berbasis peran.
# create_app() adalah application factory: tiap pemanggilan membuat
# aplikasi baru, sehingga uji dapat menyuntikkan repository sendiri.
# Jalankan: flask --app app run --debug --port 5001 (hanya lokal)
# Akun admin pertama: python buat_admin.py

import logging
import os
import time
from datetime import timedelta
from pathlib import Path

from flask import Flask, render_template

from controller.auth_controller import auth_bp
from controller.keamanan import (aktor_sekarang, muat_pengguna,
                                 periksa_csrf, token_csrf)
from controller.tiket_controller import tiket_bp
from domain.models import rupiah
from layanan.auth import LayananAuth
from repo.pengguna_repository import PenggunaRepository
from repo.tiket_repository import TiketRepository
from utils.audit import JejakAudit
from utils.konfigurasi_log import siapkan_logging

logger = logging.getLogger(__name__)


def buat_repo(folder):
    """Rakit repository produksi: log, audit trail, dan data.json."""
    siapkan_logging(folder)
    # Log akses Werkzeug memuat URL lengkap (termasuk ?q=nama), jadi
    # hanya ditampilkan di konsol dan tidak ikut masuk app.log.
    akses = logging.getLogger("werkzeug")
    akses.setLevel(logging.INFO)
    akses.propagate = False
    akses.addHandler(logging.StreamHandler())
    # Aktor audit diambil dari pengguna yang sedang login (fungsi).
    audit = JejakAudit(Path(folder) / "audit.jsonl",
                       aktor=aktor_sekarang)
    return TiketRepository(Path(folder) / "data.json", audit)


def create_app(repo=None, pengguna_repo=None, folder_data="data",
               jam=time.monotonic):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "dev-only-ganti-di-produksi")
    app.config["REPO"] = repo if repo is not None \
        else buat_repo(folder_data)
    app.config["PENGGUNA"] = pengguna_repo \
        if pengguna_repo is not None \
        else PenggunaRepository(Path(folder_data) / "pengguna.json")
    app.config["AUTH"] = LayananAuth(app.config["PENGGUNA"],
                                     app.config["REPO"].audit, jam)
    app.jinja_env.filters["rupiah"] = rupiah
    app.register_blueprint(tiket_bp)

    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config["SESSION_COOKIE_SECURE"] = (
        os.environ.get("COOKIE_AMAN") == "1")
    app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(hours=2)
    app.before_request(muat_pengguna)        # urutan ini penting:
    app.before_request(periksa_csrf)         # identitas dulu, lalu CSRF

    @app.context_processor
    def sisipkan_csrf():
        return {"csrf_token": token_csrf}    # fungsi, bukan nilainya

    app.register_blueprint(auth_bp)

    @app.errorhandler(403)
    def dilarang(galat):
        return render_template("403.html"), 403

    @app.errorhandler(404)
    def tidak_ditemukan(galat):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def galat_server(galat):
        logger.error("Galat server: %r", galat)
        return render_template("500.html"), 500

    return app


if __name__ == "__main__":
    create_app().run(port=5001,
                     debug=os.environ.get("FLASK_DEBUG") == "1")
