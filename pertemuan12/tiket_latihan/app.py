# app.py
# Titik masuk aplikasi web Sistem Tiket Kereta Api (Flask, MVC).
# create_app() adalah application factory: tiap pemanggilan membuat
# aplikasi baru, sehingga uji dapat menyuntikkan repository sendiri.
# Jalankan: flask --app app run --debug --port 5001 (hanya lokal)

import logging
import os
from pathlib import Path

from flask import Flask, render_template

from controller.tiket_controller import tiket_bp
from domain.models import rupiah
from repo.tiket_repository import TiketRepository
from utils.audit import JejakAudit
from utils.format_tanggal import tanggal_indonesia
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
    audit = JejakAudit(Path(folder) / "audit.jsonl", aktor="web")
    return TiketRepository(Path(folder) / "data.json", audit)


def create_app(repo=None, folder_data="data"):
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "dev-only-ganti-di-produksi")
    app.config["REPO"] = repo if repo is not None \
        else buat_repo(folder_data)
    app.jinja_env.filters["rupiah"] = rupiah
    app.jinja_env.filters["tanggal_indonesia"] = tanggal_indonesia   # Latihan 4

    app.register_blueprint(tiket_bp)

    @app.errorhandler(404)
    def tidak_ditemukan(galat):
        return render_template("404.html"), 404

    @app.errorhandler(405)
    def metode_tidak_diizinkan(galat):             # Latihan 5
        return render_template("405.html"), 405

    @app.errorhandler(500)
    def galat_server(galat):
        logger.error("Galat server: %r", galat)
        return render_template("500.html"), 500

    return app


if __name__ == "__main__":
    create_app().run(port=5001,
                     debug=os.environ.get("FLASK_DEBUG") == "1")
