# uji_deploy.py
# Pengujian otomatis Tugas 4 tahap deployment: konfigurasi, health
# check, dan header keamanan. Memakai test client Flask dan folder
# sementara, sehingga server tidak perlu dijalankan dan data asli aman.
# Jalankan dari folder proyek: python uji_deploy.py

import logging
import tempfile
import traceback
from pathlib import Path

from app import create_app
from datetime import timedelta

from konfigurasi import (KonfigurasiError, Pengembangan, Pengujian,
                         Produksi, muat_konfigurasi)
from repo.pengguna_repository import PenggunaRepository
from repo.tiket_repository import TiketRepository
from utils.audit import JejakAudit

# Pesan log pada pengujian ini sengaja diredam agar layar tetap bersih.
logging.getLogger().addHandler(logging.NullHandler())

KUNCI = "0123456789abcdef" * 4                # 64 karakter, hanya untuk uji


def klien_baru(folder, konfigurasi=None):
    """Aplikasi dengan repository di folder sementara."""
    audit = JejakAudit(Path(folder) / "audit.jsonl", aktor="uji")
    repo = TiketRepository(Path(folder) / "data.json", audit)
    pengguna = PenggunaRepository(Path(folder) / "pengguna.json")
    konfigurasi = konfigurasi or Pengembangan(secret_key=KUNCI,
                                              folder_data=str(folder))
    app = create_app(konfigurasi, repo=repo, pengguna_repo=pengguna)
    app.config["TESTING"] = True
    return app.test_client(), app


def uji_01_development_bawaan(folder):
    konfig = muat_konfigurasi({})
    assert isinstance(konfig, Pengembangan), type(konfig)
    assert konfig.debug is False
    assert konfig.folder_data == "data"


def uji_02_produksi_tanpa_secret_ditolak(folder):
    try:
        muat_konfigurasi({"APP_ENV": "production"})
    except KonfigurasiError as e:
        assert "SECRET_KEY" in str(e), str(e)
    else:
        raise AssertionError("produksi tanpa SECRET_KEY harus ditolak")
    konfig = muat_konfigurasi({"APP_ENV": "production",
                               "SECRET_KEY": KUNCI})
    assert isinstance(konfig, Produksi)


def uji_03_healthz_ok(folder):
    klien, _ = klien_baru(folder)
    jawab = klien.get("/healthz")
    assert jawab.status_code == 200, jawab.status_code
    assert jawab.get_json()["status"] == "ok"
    assert klien.post("/healthz").status_code in (403, 405)


def uji_04_header_keamanan(folder):
    klien, _ = klien_baru(folder)
    jawab = klien.get("/masuk")
    assert jawab.headers["X-Content-Type-Options"] == "nosniff"
    assert jawab.headers["X-Frame-Options"] == "DENY"
    assert "Strict-Transport-Security" not in jawab.headers


def uji_05_lingkungan_pengujian(folder):               # Latihan 1
    konfig = muat_konfigurasi({"APP_ENV": "testing"})
    assert isinstance(konfig, Pengujian) and konfig.nama == "testing"
    klien, app = klien_baru(folder, Pengujian(secret_key=KUNCI,
                                              folder_data=str(folder)))
    assert app.config["APP_ENV"] == "testing"
    assert klien.get("/healthz").status_code == 200


def uji_06_masa_sesi_dari_lingkungan(folder):          # Latihan 2
    konfig = muat_konfigurasi({"MASA_SESI_JAM": "5"})
    assert konfig.untuk_flask()["PERMANENT_SESSION_LIFETIME"] == \
        timedelta(hours=5)
    assert muat_konfigurasi({}).masa_sesi_jam == 2
    try:
        muat_konfigurasi({"MASA_SESI_JAM": "abc"})
    except KonfigurasiError as e:
        assert "MASA_SESI_JAM" in str(e) and "abc" in str(e)
    else:
        raise AssertionError("nilai abc seharusnya ditolak")


def uji_07_readyz(folder):                             # Latihan 3
    klien, app = klien_baru(folder)
    jawab = klien.get("/readyz")
    assert jawab.status_code == 200 and jawab.get_json()["status"] == "siap"
    berkas = Path(folder) / "bukan_folder"
    berkas.write_text("x", encoding="utf-8")
    app.config["FOLDER_DATA"] = str(berkas)           # berkas, bukan folder
    assert klien.get("/readyz").status_code == 503


def uji_08_rotasi_kunci(folder):                       # Latihan 5
    lama, _ = klien_baru(folder, Pengembangan(secret_key=KUNCI,
                                              folder_data=str(folder)))
    lama.get("/masuk")
    kuki = lama.get_cookie("session").value
    (Path(folder) / "b").mkdir()
    baru, _ = klien_baru(Path(folder) / "b", Pengembangan(
        secret_key="kunci-baru-" + KUNCI, folder_data=str(folder)))
    baru.set_cookie("session", kuki)
    baru.get("/masuk")
    with baru.session_transaction() as sesi:
        assert dict(sesi).keys() == {"csrf"}, "cookie lama harus ditolak"
    assert baru.get_cookie("session").value != kuki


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
