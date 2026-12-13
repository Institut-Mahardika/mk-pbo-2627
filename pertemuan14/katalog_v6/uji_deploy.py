# uji_deploy.py
# Pengujian Katalog Buku v6: konfigurasi, health check, dan header
# keamanan, dengan test client Flask (tanpa server).
# Jalankan dari folder proyek: python uji_deploy.py

import logging
import tempfile
import traceback
from pathlib import Path

from app import create_app
from konfigurasi import (KonfigurasiError, Pengembangan, Produksi,
                         muat_konfigurasi)
from domain.models import Buku
from repo.buku_repository import JsonBukuRepository
from repo.pengguna_repository import PenggunaRepository
from utils.audit import JejakAudit

logging.getLogger().addHandler(logging.NullHandler())
KUNCI = "0123456789abcdef" * 4                # hanya untuk uji


def klien_baru(folder, konfigurasi=None):
    audit = JejakAudit(Path(folder) / "audit.jsonl", aktor="uji")
    repo = JsonBukuRepository(Path(folder) / "katalog.json", audit)
    repo.tambah(Buku("B001", "Laskar Pelangi", "Andrea Hirata", 2005, 3))
    pengguna = PenggunaRepository(Path(folder) / "pengguna.json")
    konfigurasi = konfigurasi or Pengembangan(secret_key=KUNCI,
                                              folder_data=str(folder))
    app = create_app(konfigurasi, repo=repo, pengguna_repo=pengguna)
    app.config["TESTING"] = True
    return app.test_client()


def uji_01_development_bawaan(folder):
    konfig = muat_konfigurasi({})
    assert isinstance(konfig, Pengembangan) and konfig.debug is False


def uji_02_produksi_tanpa_secret_ditolak(folder):
    try:
        muat_konfigurasi({"APP_ENV": "production"})
    except KonfigurasiError as e:
        assert "SECRET_KEY" in str(e)
    else:
        raise AssertionError("harus ditolak")
    assert isinstance(muat_konfigurasi(
        {"APP_ENV": "production", "SECRET_KEY": KUNCI}), Produksi)


def uji_03_healthz_ok(folder):
    jawab = klien_baru(folder).get("/healthz")
    assert jawab.status_code == 200
    assert jawab.get_json() == {"status": "ok", "buku": 1}


def uji_04_header_keamanan(folder):
    kepala = klien_baru(folder).get("/masuk").headers
    assert kepala.get("X-Content-Type-Options") == "nosniff"
    assert kepala.get("X-Frame-Options") == "DENY"
    assert "Strict-Transport-Security" not in kepala


if __name__ == "__main__":
    daftar = [f for n, f in sorted(globals().items())
              if n.startswith("uji_")]
    lulus = 0
    for uji in daftar:
        with tempfile.TemporaryDirectory() as folder:
            try:
                uji(folder)
                print(f"LULUS  {uji.__name__}")
                lulus += 1
            except Exception as e:
                baris = traceback.extract_tb(e.__traceback__)[-1]
                print(f"GAGAL  {uji.__name__}: {type(e).__name__} "
                      f"{e} (baris {baris.lineno})")
    print(f"Hasil uji_deploy: {lulus}/{len(daftar)} lulus")
