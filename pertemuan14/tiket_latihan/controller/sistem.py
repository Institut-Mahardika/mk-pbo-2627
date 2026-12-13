# controller/sistem.py
# Endpoint dan pengaman tingkat sistem untuk lingkungan produksi:
# health check (dipanggil mesin, bukan manusia) dan header keamanan
# yang dipasang pada setiap respons. Tidak memuat logika bisnis tiket.

import tempfile
from pathlib import Path

from flask import Blueprint, current_app, jsonify

sistem_bp = Blueprint("sistem", __name__)

KEBIJAKAN_KONTEN = ("default-src 'self'; frame-ancestors 'none'; "
                    "form-action 'self'; base-uri 'self'")
HSTS = "max-age=31536000; includeSubDomains"


@sistem_bp.route("/healthz")
def healthz():
    """Pemeriksaan kesehatan: 200 bila data dapat dibaca, 503 bila tidak.

    Dipakai load balancer, Docker HEALTHCHECK, atau monitoring. Tidak
    memerlukan login dan TIDAK boleh membocorkan rahasia, jalur berkas,
    maupun detail galat. Hanya metode GET yang diterima.
    """
    try:
        jumlah = len(current_app.config["REPO"].semua())
    except Exception:
        current_app.logger.exception("Health check gagal")
        return jsonify(status="gagal"), 503
    return jsonify(status="ok", tiket=jumlah), 200


@sistem_bp.route("/readyz")
def readyz():
    """Latihan 3: siap melayani bila folder data dapat ditulis.

    /healthz menjawab "proses hidup dan data terbaca" (bila gagal,
    mulai ulang). /readyz menjawab "siap menerima lalu lintas" (bila
    gagal, cabut dari load balancer tanpa mematikan proses). Platform
    memakai keduanya untuk keputusan yang berbeda.
    """
    folder = Path(current_app.config["FOLDER_DATA"])
    try:
        folder.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=folder, prefix=".siap-"):
            pass                              # dibuat lalu dihapus
    except OSError:
        current_app.logger.exception("Readiness check gagal")
        return jsonify(status="belum siap"), 503
    return jsonify(status="siap"), 200


def header_keamanan(respons):
    """after_request: pasang header pengaman pada semua respons."""
    kepala = respons.headers
    kepala.setdefault("X-Content-Type-Options", "nosniff")
    kepala.setdefault("X-Frame-Options", "DENY")
    kepala.setdefault("Referrer-Policy",
                      "strict-origin-when-cross-origin")
    kepala.setdefault("Content-Security-Policy", KEBIJAKAN_KONTEN)
    if current_app.config.get("SESSION_COOKIE_SECURE"):
        kepala.setdefault("Strict-Transport-Security", HSTS)
    return respons
