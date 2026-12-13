# uji_web.py
# Pengujian Katalog Buku v5 dengan test client Flask (tanpa server).
# Mencakup login, logout, RBAC (admin dan anggota), dan CSRF.
# Jalankan dari folder proyek: python uji_web.py

import logging
import tempfile
import traceback
from pathlib import Path

from werkzeug.security import generate_password_hash

from app import create_app
from controller.keamanan import KUNCI_CSRF, KUNCI_SESI, aktor_sekarang
from domain.models import Buku
from domain.pengguna import Pengguna
from repo.buku_repository import JsonBukuRepository
from repo.pengguna_repository import PenggunaRepository
from utils.audit import JejakAudit

# Meredam pesan log agar layar pengujian tetap bersih.
logging.getLogger().addHandler(logging.NullHandler())

SANDI = "kereta-api-pagi-hari"
HASH = generate_password_hash(SANDI)     # dibuat sekali agar cepat
TOKEN = "token-uji"


def aplikasi_baru(folder):
    audit = JejakAudit(Path(folder) / "audit.jsonl",
                       aktor=aktor_sekarang)
    repo = JsonBukuRepository(Path(folder) / "katalog.json", audit)
    repo.tambah(Buku("B001", "Laskar Pelangi", "Andrea Hirata", 2005, 3))
    repo.tambah(Buku("B002", "Bumi Manusia", "Pramoedya A. Toer",
                     1980, 2))
    pengguna = PenggunaRepository(Path(folder) / "pengguna.json")
    pengguna.tambah(Pengguna("admin", "Admin Uji", "admin", HASH))
    pengguna.tambah(Pengguna("sari", "Sari Dewi", "anggota", HASH))
    app = create_app(repo=repo, pengguna_repo=pengguna)
    app.config["TESTING"] = True
    return app, repo


def sebagai(app, username=None):
    """Klien yang session-nya sudah berisi pengguna (tanpa form login)."""
    klien = app.test_client()
    with klien.session_transaction() as sesi:
        sesi[KUNCI_CSRF] = TOKEN
        if username:
            sesi[KUNCI_SESI] = username
    return klien


def kirim(klien, url, data=None):
    return klien.post(url, data=dict(data or {}, csrf_token=TOKEN))


def teks(jawab):
    return jawab.get_data(as_text=True)


def uji_01_tamu_dialihkan_ke_masuk(app, repo):
    jawab = app.test_client().get("/")
    assert jawab.status_code == 302
    assert "/masuk" in jawab.headers["Location"]


def uji_02_admin_melihat_katalog(app, repo):
    jawab = sebagai(app, "admin").get("/")
    assert jawab.status_code == 200
    assert "Laskar Pelangi" in teks(jawab)
    assert "Total stok: 5" in teks(jawab)


def uji_03_cari(app, repo):
    isi = teks(sebagai(app, "sari").get("/?q=pram"))
    assert "Bumi Manusia" in isi and "Laskar Pelangi" not in isi


def uji_04_anggota_tidak_melihat_tombol_kelola(app, repo):
    isi = teks(sebagai(app, "sari").get("/"))
    assert "Hapus" not in isi and "Tambah Buku" not in isi
    isi = teks(sebagai(app, "admin").get("/"))
    assert "Hapus" in isi and "Tambah Buku" in isi


def uji_05_admin_tambah_lalu_redirect(app, repo):
    data = {"kode": "b003", "judul": "Cantik Itu Luka",
            "penulis": "Eka Kurniawan", "tahun": "2002", "stok": "1"}
    jawab = kirim(sebagai(app, "admin"), "/buku/baru", data)
    assert jawab.status_code == 302           # Post/Redirect/Get
    assert repo.cari_kode("B003").judul == "Cantik Itu Luka"
    assert repo.audit.baca()[-1]["aktor"] == "admin", \
        "aktor audit harus pengguna yang login"


def uji_06_tambah_tidak_sah(app, repo):
    data = {"kode": "B009", "judul": "X", "penulis": "Y",
            "tahun": "1500"}
    jawab = kirim(sebagai(app, "admin"), "/buku/baru", data)
    assert jawab.status_code == 400
    assert len(repo.semua()) == 2
    assert "antara 1900 dan 2100" in teks(jawab)


def uji_07_anggota_ditolak_mengelola(app, repo):
    sari = sebagai(app, "sari")
    assert sari.get("/buku/baru").status_code == 403
    assert kirim(sari, "/buku/B001/stok", {"stok": "99"}
                 ).status_code == 403
    assert kirim(sari, "/buku/B001/hapus").status_code == 403
    assert repo.cari_kode("B001").stok == 3
    assert len(repo.semua()) == 2


def uji_08_admin_ubah_stok_dan_hapus(app, repo):
    admin = sebagai(app, "admin")
    kirim(admin, "/buku/B001/stok", {"stok": "10"})
    assert repo.cari_kode("B001").stok == 10
    kirim(admin, "/buku/B001/stok", {"stok": "-1"})
    assert repo.cari_kode("B001").stok == 10
    assert kirim(admin, "/buku/B001/hapus").status_code == 302
    assert [b.kode for b in repo.semua()] == ["B002"]
    assert kirim(admin, "/buku/B001/hapus").status_code == 404
    assert admin.get("/buku/B002/hapus").status_code == 405


def uji_09_post_tanpa_token_csrf_ditolak(app, repo):
    admin = sebagai(app, "admin")
    assert admin.post("/buku/B001/hapus").status_code == 403
    jawab = admin.post("/buku/B001/hapus",
                       data={"csrf_token": "palsu"})
    assert jawab.status_code == 403
    assert len(repo.semua()) == 2


def uji_10_masuk_dan_keluar(app, repo):
    klien = app.test_client()
    klien.get("/masuk")
    with klien.session_transaction() as sesi:
        token = sesi[KUNCI_CSRF]
    jawab = klien.post("/masuk", data={"username": "Sari",
                                       "sandi": SANDI,
                                       "csrf_token": token})
    assert jawab.status_code == 302
    assert klien.get("/").status_code == 200
    with klien.session_transaction() as sesi:
        token = sesi[KUNCI_CSRF]
    klien.post("/keluar", data={"csrf_token": token})
    assert klien.get("/").status_code == 302


def uji_11_sandi_salah_pesan_umum(app, repo):
    klien = app.test_client()
    klien.get("/masuk")
    with klien.session_transaction() as sesi:
        token = sesi[KUNCI_CSRF]
    for user in ("sari", "hantu"):
        jawab = klien.post("/masuk", data={
            "username": user, "sandi": "salah-salah-salah",
            "csrf_token": token})
        assert jawab.status_code == 401
        assert "Nama pengguna atau kata sandi salah" in teks(jawab)


def uji_12_halaman_404(app, repo):
    jawab = sebagai(app, "sari").get("/tidak-ada")
    assert jawab.status_code == 404
    assert "tidak ditemukan" in teks(jawab)


if __name__ == "__main__":
    daftar = [f for n, f in sorted(globals().items())
              if n.startswith("uji_")]
    lulus = 0
    for uji in daftar:
        with tempfile.TemporaryDirectory() as folder:
            app, repo = aplikasi_baru(folder)
            try:
                uji(app, repo)
                print(f"LULUS  {uji.__name__}")
                lulus += 1
            except Exception as e:
                baris = traceback.extract_tb(e.__traceback__)[-1]
                print(f"GAGAL  {uji.__name__}: {type(e).__name__} "
                      f"{e} (baris {baris.lineno})")
    print(f"Hasil uji_web: {lulus}/{len(daftar)} lulus")
