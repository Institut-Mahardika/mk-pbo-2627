# uji_auth.py
# Pengujian otomatis Tugas 4 tahap autentikasi dan RBAC: memakai test
# client Flask, sehingga server tidak perlu dijalankan dan data asli
# aman. Jalankan dari folder proyek: python uji_auth.py

import logging
import tempfile
import traceback
from pathlib import Path

from app import create_app
from domain.models import Tiket
from layanan.auth import LayananAuth
from repo.pengguna_repository import PenggunaRepository
from repo.tiket_repository import TiketRepository
from utils.audit import JejakAudit

# Pesan log pada pengujian ini sengaja diredam agar layar tetap bersih.
logging.getLogger().addHandler(logging.NullHandler())

SANDI = "kereta-api-pagi-hari"


def klien_baru(folder):
    """Aplikasi dengan akun admin dan siti, dan repository kosong."""
    audit = JejakAudit(Path(folder) / "audit.jsonl", aktor="uji")
    repo = TiketRepository(Path(folder) / "data.json", audit)
    pengguna = PenggunaRepository(Path(folder) / "pengguna.json")
    layanan = LayananAuth(pengguna, audit)
    layanan.daftar("admin", "Admin Uji", SANDI, peran="admin")
    layanan.daftar("siti", "Siti Aminah", SANDI)
    app = create_app(repo=repo, pengguna_repo=pengguna)
    app.config["TESTING"] = True
    return app.test_client(), repo


def token(klien):
    """Token CSRF yang dimiliki session klien ini."""
    with klien.session_transaction() as sesi:
        return sesi.get("csrf", "")


def masuk(klien, username, sandi=SANDI):
    """Login lewat form sungguhan (GET dulu agar token CSRF terbit)."""
    klien.get("/masuk")
    return klien.post("/masuk", data={"username": username,
                                      "sandi": sandi,
                                      "csrf_token": token(klien)})


def uji_01_tamu_dialihkan_ke_masuk(folder):
    klien, _ = klien_baru(folder)
    jawab = klien.get("/")
    assert jawab.status_code == 302, jawab.status_code
    assert "/masuk" in jawab.headers["Location"]


def uji_02_sandi_salah_ditolak(folder):
    klien, _ = klien_baru(folder)
    jawab = masuk(klien, "siti", "sandi-yang-salah")
    assert jawab.status_code == 401, jawab.status_code
    with klien.session_transaction() as sesi:
        assert "uid" not in sesi


def uji_03_admin_masuk_lalu_buka_audit(folder):
    klien, _ = klien_baru(folder)
    jawab = masuk(klien, "admin")
    assert jawab.status_code == 302, jawab.status_code
    jawab = klien.get("/audit")
    assert jawab.status_code == 200, jawab.status_code
    assert "Jejak Audit" in jawab.get_data(as_text=True)


def uji_04_pelanggan_dibatasi(folder):
    klien, repo = klien_baru(folder)
    repo.tambah(Tiket("TK-0001", "Budi", "Cirebon - Purwokerto", 135,
                      "2026-12-21", "Ekonomi", pemilik="budi"))
    masuk(klien, "siti")
    assert klien.get("/audit").status_code == 403
    jawab = klien.post("/tiket/TK-0001/batalkan",
                       data={"csrf_token": token(klien)})
    assert jawab.status_code == 404, jawab.status_code
    assert len(repo.semua()) == 1, "tiket orang lain tidak boleh hilang"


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
    print(f"Hasil uji_auth: {lulus}/{len(daftar)} lulus")
