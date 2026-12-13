# app.py
# Titik masuk Katalog Buku versi 4: aplikasi web Flask (MVC).
# create_app() adalah application factory: repository disuntikkan dari
# luar, sehingga pengujian dapat memakai data sementara.
# Jalankan: flask --app app run --debug --port 5001

import logging
import os
from pathlib import Path

from flask import Flask, render_template

from controller.buku_controller import buku_bp
from repo.buku_repository import JsonBukuRepository
from utils.audit import JejakAudit
from utils.konfigurasi_log import siapkan_logging

logger = logging.getLogger(__name__)


def buat_repo(folder):
    """Rakit repository produksi: log, audit trail, dan katalog.json."""
    siapkan_logging(Path(folder) / "log")
    # Log akses Werkzeug memuat URL lengkap (termasuk ?q=nama), jadi
    # hanya ditampilkan di konsol dan tidak ikut masuk app.log.
    akses = logging.getLogger("werkzeug")
    akses.setLevel(logging.INFO)
    akses.propagate = False
    akses.addHandler(logging.StreamHandler())
    audit = JejakAudit(Path(folder) / "audit.jsonl", aktor="web")
    return JsonBukuRepository(Path(folder) / "katalog.json", audit)


def create_app(repo=None, folder_data="data"):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "dev-only-ganti-di-produksi")
    app.config["REPO"] = repo if repo is not None \
        else buat_repo(folder_data)
    app.register_blueprint(buku_bp)

    @app.errorhandler(404)
    def tidak_ditemukan(galat):
        return render_template("404.html"), 404

    return app


if __name__ == "__main__":
    create_app().run(port=5001,
                     debug=os.environ.get("FLASK_DEBUG") == "1")
