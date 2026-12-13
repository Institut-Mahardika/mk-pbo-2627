# cek_deploy.py
# Pemeriksa otomatis Tugas 4 tahap deployment: 45 uji sesuai Tabel 16
# modul. Catatan: berkas ini disusun ulang dari daftar uji pada modul
# karena berkas resmi (Kode Praktik Pertemuan 14) tidak disertakan.
# Selain test client, pemeriksa ini menjalankan proses sungguhan:
# memuat wsgi.py pada subproses, menyalakan server WSGI kecil lalu
# mengirim permintaan HTTP nyata, dan menjalankan buat_admin.py.
# Jalankan dari dalam folder proyek: python cek_deploy.py

import ast
import contextlib
import io
import json
import logging
import os
import re
import subprocess
import sys
import tempfile
import traceback
import urllib.request
from pathlib import Path

from app import create_app
from domain.models import Tiket
from konfigurasi import (KUNCI_BAWAAN, Konfigurasi, KonfigurasiError,
                         Pengembangan, Produksi, _ke_bool, _ke_int,
                         muat_konfigurasi)
from layanan.auth import LayananAuth
from repo.pengguna_repository import PenggunaRepository
from repo.tiket_repository import TiketRepository
from utils.audit import JejakAudit
from utils.konfigurasi_log import siapkan_logging

AKAR = Path(__file__).parent
KUNCI = "0123456789abcdef" * 4                 # 64 karakter, hanya untuk uji
SANDI = "kereta-api-pagi-hari"
logging.getLogger().addHandler(logging.NullHandler())


def klien_baru(tmp, konfigurasi=None, **kw):
    audit = JejakAudit(Path(tmp) / "audit.jsonl", aktor="uji")
    repo = TiketRepository(Path(tmp) / "data.json", audit)
    pengguna = PenggunaRepository(Path(tmp) / "pengguna.json")
    LayananAuth(pengguna, audit).daftar("siti", "Siti Aminah", SANDI)
    konfigurasi = konfigurasi or Pengembangan(secret_key=KUNCI,
                                              folder_data=str(tmp))
    app = create_app(konfigurasi, repo=repo, pengguna_repo=pengguna, **kw)
    app.config["TESTING"] = True
    return app.test_client(), repo, app


def lingkungan(**tambahan):
    """Lingkungan subproses yang bersih dari rahasia milik pengguna."""
    env = {k: v for k, v in os.environ.items()
           if k not in ("SECRET_KEY", "APP_ENV", "COOKIE_AMAN", "DATA_DIR",
                        "TRUSTED_PROXIES", "FLASK_DEBUG", "LOG_LEVEL",
                        "ADMIN_USER", "ADMIN_NAMA", "ADMIN_SANDI")}
    env.update(tambahan)
    return env


def jalankan(argumen, tmp, **env):
    return subprocess.run([sys.executable, *argumen], cwd=AKAR,
                          capture_output=True, text=True, timeout=120,
                          env=lingkungan(DATA_DIR=str(tmp), **env))


def baca(nama):
    return (AKAR / nama).read_text(encoding="utf-8")


def tanpa_komentar(teks):
    return re.sub(r"#.*", "", teks)


def galat_konfigurasi(fungsi, *potongan):
    try:
        fungsi()
    except KonfigurasiError as e:
        for p in potongan:
            assert p in str(e), f"{p!r} tidak ada pada pesan: {e}"
        return str(e)
    raise AssertionError("seharusnya melempar KonfigurasiError")


@contextlib.contextmanager
def server_nyata(tmp, **env):
    """Nyalakan wsgi.py pada server WSGI kecil di port acak."""
    kode = ("from wsgiref.simple_server import WSGIRequestHandler, "
            "make_server\nimport wsgi\n"
            "class Diam(WSGIRequestHandler):\n"
            "    def log_message(self, *a): pass\n"
            "s = make_server('127.0.0.1', 0, wsgi.app, "
            "handler_class=Diam)\n"
            "print(s.server_port, flush=True)\ns.serve_forever()\n")
    proses = subprocess.Popen(
        [sys.executable, "-c", kode], cwd=AKAR, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        env=lingkungan(DATA_DIR=str(tmp), **env))
    try:
        port, keluaran = "", []
        for _ in range(50):                  # log aplikasi ikut ke stdout
            baris = proses.stdout.readline().strip()
            if not baris:
                break
            keluaran.append(baris)
            if baris.isdigit():
                port = baris
                break
        if not port:
            proses.kill()
            raise AssertionError("server tidak mau start: "
                                 + proses.stderr.read()[-200:]
                                 + " ".join(keluaran)[-200:])
        yield f"http://127.0.0.1:{port}"
    finally:
        proses.kill()
        proses.wait()
        proses.stdout.close()
        proses.stderr.close()


def uji_01_struktur_proyek(tmp):
    perlu = ["app.py", "konfigurasi.py", "wsgi.py", "buat_admin.py",
             "controller/sistem.py", "utils/konfigurasi_log.py",
             "requirements.txt", ".env.example", ".gitignore", "Procfile",
             "Dockerfile", "deploy/tiket.service",
             "deploy/nginx-tiket.conf", "deploy/pythonanywhere_wsgi.py",
             "uji_deploy.py", "uji_auth.py", "cek_auth.py"]
    hilang = [p for p in perlu if not (AKAR / p).exists()]
    assert not hilang, f"berkas hilang: {hilang}"


def uji_02_konfigurasi_tanpa_flask(tmp):
    kode = baca("konfigurasi.py")
    assert not re.search(r"^\s*(import|from)\s+flask", kode, re.M), \
        "konfigurasi.py tidak boleh mengimpor Flask"


def uji_03_ke_bool(tmp):
    for teks in ("1", "true", "TRUE", "yes", "on", " On "):
        assert _ke_bool(teks) is True, teks
    for teks in ("0", "false", "No", "off"):
        assert _ke_bool(teks, bawaan=True) is False, teks
    assert _ke_bool("", True) is True and _ke_bool(None) is False
    assert _ke_bool("  ", bawaan=True) is True
    for salah in ("mungkin", "YA"):
        galat_konfigurasi(lambda: _ke_bool(salah, nama="COOKIE_AMAN"),
                          "COOKIE_AMAN", salah)


def uji_04_ke_int(tmp):
    assert _ke_int("3") == 3 and _ke_int(" 5 ") == 5 and _ke_int("-2") == -2
    assert _ke_int("", bawaan=7) == 7 and _ke_int(None, 9) == 9
    galat_konfigurasi(lambda: _ke_int("dua", nama="TRUSTED_PROXIES"),
                      "TRUSTED_PROXIES", "dua")


def uji_05_periksa_dasar(tmp):
    galat_konfigurasi(lambda: Konfigurasi(secret_key="").periksa(),
                      "SECRET_KEY")
    galat_konfigurasi(lambda: Konfigurasi(folder_data="").periksa(),
                      "DATA_DIR")
    galat_konfigurasi(lambda: Konfigurasi(log_level="BERISIK").periksa(),
                      "LOG_LEVEL")
    galat_konfigurasi(lambda: Konfigurasi(proxy_dipercaya=-1).periksa(),
                      "TRUSTED_PROXIES")
    konfig = Konfigurasi(secret_key="abc")
    assert konfig.periksa() is konfig, "periksa() harus return self"


def uji_06_pengembangan_longgar(tmp):
    konfig = Pengembangan(debug=True, secret_key=KUNCI_BAWAAN)
    assert konfig.periksa() is konfig
    assert konfig.nama == "development" and konfig.peringatan() == []


def uji_07_produksi_menolak_kunci_bawaan(tmp):
    galat_konfigurasi(lambda: Produksi(secret_key=KUNCI_BAWAAN).periksa(),
                      "SECRET_KEY", "bawaan")


def uji_08_produksi_menolak_kunci_pendek(tmp):
    galat_konfigurasi(lambda: Produksi(secret_key="pendek").periksa(),
                      "SECRET_KEY", "32")


def uji_09_produksi_menolak_debug(tmp):
    galat_konfigurasi(
        lambda: Produksi(secret_key=KUNCI, debug=True).periksa(), "DEBUG")


def uji_10_produksi_memakai_aturan_dasar(tmp):
    galat_konfigurasi(
        lambda: Produksi(secret_key=KUNCI, folder_data="").periksa(),
        "DATA_DIR")
    galat_konfigurasi(
        lambda: Produksi(secret_key=KUNCI, log_level="X").periksa(),
        "LOG_LEVEL")
    konfig = Produksi(secret_key=KUNCI)
    assert konfig.periksa() is konfig


def uji_11_peringatan(tmp):
    assert len(Produksi(secret_key=KUNCI, cookie_aman=False)
               .peringatan()) == 1
    assert Produksi(secret_key=KUNCI, cookie_aman=True).peringatan() == []


def uji_12_repr_dan_untuk_flask(tmp):
    konfig = Produksi(secret_key=KUNCI, cookie_aman=True)
    assert KUNCI not in repr(konfig) and "***" in repr(konfig)
    flask = konfig.untuk_flask()
    assert flask["SECRET_KEY"] == KUNCI
    assert flask["SESSION_COOKIE_SECURE"] is True
    assert flask["SESSION_COOKIE_HTTPONLY"] is True
    assert flask["SESSION_COOKIE_SAMESITE"] == "Lax"


def uji_13_muat_bawaan_development(tmp):
    konfig = muat_konfigurasi({})
    assert isinstance(konfig, Pengembangan)
    assert (konfig.folder_data, konfig.cookie_aman, konfig.log_level,
            konfig.proxy_dipercaya, konfig.debug) == \
        ("data", False, "INFO", 0, False)


def uji_14_muat_semua_variabel(tmp):
    konfig = muat_konfigurasi({
        "APP_ENV": "Production", "SECRET_KEY": KUNCI, "DATA_DIR": "/d",
        "COOKIE_AMAN": "1", "LOG_LEVEL": "warning",
        "TRUSTED_PROXIES": "2", "FLASK_DEBUG": "0"})
    assert isinstance(konfig, Produksi) and konfig.secret_key == KUNCI
    assert konfig.folder_data == "/d" and konfig.cookie_aman is True
    assert konfig.log_level == "WARNING" and konfig.proxy_dipercaya == 2


def uji_15_muat_produksi_tanpa_kunci_gagal(tmp):
    galat_konfigurasi(lambda: muat_konfigurasi({"APP_ENV": "production"}),
                      "SECRET_KEY")
    galat_konfigurasi(lambda: muat_konfigurasi({}, bawaan="production"),
                      "SECRET_KEY")


def uji_16_muat_menolak_nilai_buruk(tmp):
    galat_konfigurasi(lambda: muat_konfigurasi({"COOKIE_AMAN": "mungkin"}),
                      "COOKIE_AMAN")
    galat_konfigurasi(lambda: muat_konfigurasi({"TRUSTED_PROXIES": "dua"}),
                      "TRUSTED_PROXIES")
    galat_konfigurasi(lambda: muat_konfigurasi({"APP_ENV": "staging"}),
                      "development", "production")
    galat_konfigurasi(lambda: muat_konfigurasi({"LOG_LEVEL": "BERISIK"}),
                      "LOG_LEVEL")


def uji_17_muat_membaca_os_environ(tmp):
    asli = dict(os.environ)
    try:
        os.environ.update({"APP_ENV": "production", "SECRET_KEY": KUNCI,
                           "COOKIE_AMAN": "1"})
        konfig = muat_konfigurasi()
        assert isinstance(konfig, Produksi) and konfig.cookie_aman is True
    finally:
        os.environ.clear()
        os.environ.update(asli)


def uji_18_create_app_dari_konfigurasi(tmp):
    konfig = Produksi(secret_key=KUNCI, cookie_aman=True,
                      folder_data=str(tmp))
    _, _, app = klien_baru(tmp, konfig)
    assert app.config["SECRET_KEY"] == KUNCI
    assert app.config["APP_ENV"] == "production"
    assert app.config["SESSION_COOKIE_SECURE"] is True


def uji_19_create_app_membaca_lingkungan(tmp):
    asli = dict(os.environ)
    try:
        os.environ.update({"APP_ENV": "production", "SECRET_KEY": KUNCI,
                           "DATA_DIR": str(tmp), "COOKIE_AMAN": "1"})
        audit = JejakAudit(Path(tmp) / "a.jsonl", aktor="uji")
        repo = TiketRepository(Path(tmp) / "d.json", audit)
        app = create_app(repo=repo, pengguna_repo=PenggunaRepository(
            Path(tmp) / "p.json"))
        assert app.config["APP_ENV"] == "production"
        assert app.config["SECRET_KEY"] == KUNCI
    finally:
        os.environ.clear()
        os.environ.update(asli)


def uji_20_create_app_produksi_fail_fast(tmp):
    asli = dict(os.environ)
    try:
        os.environ.pop("SECRET_KEY", None)
        os.environ["APP_ENV"] = "production"
        os.environ["DATA_DIR"] = str(tmp)
        galat_konfigurasi(create_app, "SECRET_KEY")
    finally:
        os.environ.clear()
        os.environ.update(asli)


def _tambah_rute_alamat(app):
    from flask import request

    @app.route("/alamat")
    def alamat():
        return f"{request.remote_addr}|{request.scheme}"


def uji_21_proxyfix_mati_tanpa_proxy(tmp):
    _, _, app = klien_baru(tmp)
    _tambah_rute_alamat(app)
    from werkzeug.middleware.proxy_fix import ProxyFix
    assert not isinstance(app.wsgi_app, ProxyFix)
    jawab = app.test_client().get(
        "/alamat", headers={"X-Forwarded-For": "203.0.113.9",
                            "X-Forwarded-Proto": "https"})
    assert jawab.get_data(as_text=True) == "127.0.0.1|http", \
        "header X-Forwarded-* dari klien harus diabaikan"


def uji_22_proxyfix_aktif_dengan_proxy(tmp):
    konfig = Pengembangan(secret_key=KUNCI, folder_data=str(tmp),
                          proxy_dipercaya=1)
    _, _, app = klien_baru(tmp, konfig)
    _tambah_rute_alamat(app)
    jawab = app.test_client().get(
        "/alamat", headers={"X-Forwarded-For": "203.0.113.9",
                            "X-Forwarded-Proto": "https"})
    assert jawab.get_data(as_text=True) == "203.0.113.9|https"


def uji_23_healthz_ok(tmp):
    klien, repo, _ = klien_baru(tmp)
    repo.tambah(Tiket("TK-0001", "Budi", "Cirebon - Purwokerto", 135,
                      "2026-12-21", "Ekonomi", pemilik="budi"))
    jawab = klien.get("/healthz")          # tanpa login
    assert jawab.status_code == 200 and jawab.mimetype == "application/json"
    assert jawab.get_json() == {"status": "ok", "tiket": 1}


def uji_24_healthz_hanya_get(tmp):
    klien, _, _ = klien_baru(tmp)
    assert klien.post("/healthz").status_code in (403, 405)
    assert klien.put("/healthz").status_code in (403, 405)
    assert klien.delete("/healthz").status_code in (403, 405)


class RepoRusak:
    audit = None

    def semua(self):
        raise RuntimeError("gagal membuka /rahasia/jalur/data.json")


def uji_25_healthz_503_bila_repo_rusak(tmp):
    klien, _, app = klien_baru(tmp)
    app.config["REPO"] = RepoRusak()
    jawab = klien.get("/healthz")
    assert jawab.status_code == 503, jawab.status_code
    assert jawab.get_json() == {"status": "gagal"}


def uji_26_healthz_tanpa_rahasia(tmp):
    klien, repo, app = klien_baru(tmp)
    isi = klien.get("/healthz").get_data(as_text=True)
    assert KUNCI not in isi and str(tmp) not in isi
    app.config["REPO"] = RepoRusak()
    isi = klien.get("/healthz").get_data(as_text=True)
    for bocor in ("rahasia", "data.json", "RuntimeError", "Traceback",
                  KUNCI):
        assert bocor not in isi, f"health check membocorkan {bocor!r}"


def _periksa_header(jawab, sebut):
    for nama, nilai in [("X-Content-Type-Options", "nosniff"),
                        ("X-Frame-Options", "DENY"),
                        ("Referrer-Policy",
                         "strict-origin-when-cross-origin")]:
        assert jawab.headers.get(nama) == nilai, f"{sebut}: {nama}"
    assert "default-src 'self'" in jawab.headers.get(
        "Content-Security-Policy", ""), sebut


def uji_27_header_pada_semua_respons(tmp):
    klien, _, _ = klien_baru(tmp)
    _periksa_header(klien.get("/masuk"), "200")
    _periksa_header(klien.get("/tidak-ada"), "404")
    _periksa_header(klien.get("/"), "302")
    _periksa_header(klien.post("/masuk", data={"username": "a"}), "403")
    _periksa_header(klien.get("/healthz"), "healthz")


def uji_28_hsts_hanya_bila_cookie_aman(tmp):
    klien, _, _ = klien_baru(tmp)
    assert "Strict-Transport-Security" not in klien.get("/masuk").headers
    (Path(tmp) / "aman").mkdir()
    konfig = Produksi(secret_key=KUNCI, cookie_aman=True,
                      folder_data=str(Path(tmp) / "aman"))
    klien, _, _ = klien_baru(Path(tmp) / "aman", konfig)
    hsts = klien.get("/masuk").headers.get("Strict-Transport-Security", "")
    assert "max-age" in hsts


def uji_29_galat_500_tidak_bocor(tmp):
    _, _, app = klien_baru(tmp)
    app.config["TESTING"] = False
    app.config["PROPAGATE_EXCEPTIONS"] = False
    app.logger.handlers.clear()
    app.logger.propagate = True

    @app.route("/rusak")
    def rusak():
        raise RuntimeError("rahasia internal di /srv/tiket/data.json")

    jawab = app.test_client().get("/rusak")
    isi = jawab.get_data(as_text=True)
    assert jawab.status_code == 500, jawab.status_code
    for bocor in ("Traceback", "RuntimeError", "rahasia", "/srv/tiket"):
        assert bocor not in isi, f"halaman 500 membocorkan {bocor!r}"
    _periksa_header(jawab, "halaman galat pun harus membawa header")


def uji_30_wsgi_tanpa_app_run(tmp):
    kode = baca("wsgi.py")
    pohon = ast.parse(kode)
    nama = {t.id for n in pohon.body if isinstance(n, ast.Assign)
            for t in n.targets if isinstance(t, ast.Name)}
    assert "app" in nama, "wsgi.py harus punya variabel app"
    bersih = tanpa_komentar(kode)
    assert "app.run(" not in bersih and "__main__" not in bersih, \
        "wsgi.py tidak boleh memakai app.run() atau __main__"


def uji_31_wsgi_gagal_tanpa_secret(tmp):
    hasil = jalankan(["-c", "import wsgi"], tmp)
    assert hasil.returncode != 0, "wsgi harus GAGAL start tanpa SECRET_KEY"
    assert "SECRET_KEY" in hasil.stderr


def uji_32_wsgi_berhasil_dengan_secret(tmp):
    hasil = jalankan(["-c", "import wsgi; print(type(wsgi.app).__name__)"],
                     tmp, SECRET_KEY=KUNCI)
    assert hasil.returncode == 0, hasil.stderr[-300:]
    assert "Flask" in hasil.stdout


def uji_33_server_wsgi_nyata(tmp):
    with server_nyata(tmp, SECRET_KEY=KUNCI) as dasar:
        with urllib.request.urlopen(dasar + "/healthz", timeout=15) as r:
            data = json.loads(r.read())
            assert r.status == 200 and data["status"] == "ok"
            assert r.headers["X-Frame-Options"] == "DENY"
        with urllib.request.urlopen(dasar + "/masuk", timeout=15) as r:
            assert "Masuk" in r.read().decode()


def uji_34_server_wsgi_cookie_tanpa_secure(tmp):
    with server_nyata(tmp, SECRET_KEY=KUNCI) as dasar:
        with urllib.request.urlopen(dasar + "/masuk", timeout=15) as r:
            kuki = r.headers.get("Set-Cookie", "")
        assert "HttpOnly" in kuki and "SameSite=Lax" in kuki, kuki
        assert "Secure" not in kuki, "COOKIE_AMAN belum aktif"
    (Path(tmp) / "aman").mkdir()
    with server_nyata(Path(tmp) / "aman", SECRET_KEY=KUNCI,
                      COOKIE_AMAN="1") as dasar:
        with urllib.request.urlopen(dasar + "/masuk", timeout=15) as r:
            kuki = r.headers.get("Set-Cookie", "")
            assert "Secure" in kuki, kuki
            assert "Strict-Transport-Security" in r.headers


ADMIN = dict(ADMIN_USER="admin", ADMIN_NAMA="Admin Uji",
             ADMIN_SANDI=SANDI)


def uji_35_buat_admin_lewat_lingkungan(tmp):
    hasil = jalankan(["buat_admin.py"], tmp, **ADMIN)
    assert hasil.returncode == 0, hasil.stdout + hasil.stderr[-200:]
    akun = json.loads((Path(tmp) / "pengguna.json")
                      .read_text(encoding="utf-8"))["pengguna"]
    assert [(a["username"], a["peran"]) for a in akun] == \
        [("admin", "admin")]
    assert SANDI not in (Path(tmp) / "pengguna.json").read_text()


def uji_36_buat_admin_idempotent(tmp):
    pertama = jalankan(["buat_admin.py"], tmp, **ADMIN)
    kedua = jalankan(["buat_admin.py"], tmp, **ADMIN)
    assert pertama.returncode == 0 and kedua.returncode == 0, \
        "menjalankan dua kali tidak boleh gagal"
    assert "sudah ada" in kedua.stdout
    akun = json.loads((Path(tmp) / "pengguna.json")
                      .read_text(encoding="utf-8"))["pengguna"]
    assert len(akun) == 1


def uji_37_buat_admin_tidak_menaikkan_peran(tmp):
    pengguna = PenggunaRepository(Path(tmp) / "pengguna.json")
    audit = JejakAudit(Path(tmp) / "audit.jsonl", aktor="uji")
    LayananAuth(pengguna, audit).daftar("siti", "Siti", SANDI)
    hasil = jalankan(["buat_admin.py"], tmp, ADMIN_USER="siti",
                     ADMIN_NAMA="Siti", ADMIN_SANDI=SANDI)
    assert hasil.returncode == 1, hasil.stdout
    ulang = PenggunaRepository(Path(tmp) / "pengguna.json")
    assert ulang.cari("siti").peran.nama == "pelanggan"


def uji_38_logging_stdout_dan_level(tmp):
    akar = logging.getLogger()
    lama, level = list(akar.handlers), akar.level
    keluar = io.StringIO()
    try:
        with contextlib.redirect_stdout(keluar):
            lokasi = siapkan_logging(tmp, "WARNING")
            logging.getLogger("cek").info("pesan-info")
            logging.getLogger("cek").warning("pesan-peringatan")
            siapkan_logging(tmp, "WARNING")     # aman dipanggil berulang
            logging.getLogger("cek").error("pesan-galat")
        for h in akar.handlers:
            h.flush()
    finally:
        for h in list(akar.handlers):
            if h not in lama:
                h.close()
        akar.handlers[:] = lama
        akar.setLevel(level)
    layar = keluar.getvalue()
    assert "pesan-peringatan" in layar and "pesan-info" not in layar
    assert layar.count("pesan-galat") == 1
    isi = Path(lokasi).read_text(encoding="utf-8")
    assert "pesan-peringatan" in isi and "pesan-info" not in isi


def uji_39_requirements_lengkap(tmp):
    teks = baca("requirements.txt").lower()
    baris = [b.strip() for b in teks.splitlines()
             if b.strip() and not b.startswith("#")]
    for paket in ("flask", "waitress", "gunicorn"):
        assert any(b.startswith(paket) for b in baris), \
            f"requirements.txt belum memuat {paket}"
    assert any("win32" in b for b in baris if b.startswith("gunicorn"))


def uji_40_env_contoh_tanpa_rahasia(tmp):
    isi = {}
    for b in baca(".env.example").splitlines():
        if b.strip() and not b.startswith("#") and "=" in b:
            k, _, v = b.partition("=")
            isi[k.strip()] = v.strip()
    for nama in ("APP_ENV", "SECRET_KEY", "DATA_DIR", "COOKIE_AMAN",
                 "LOG_LEVEL", "TRUSTED_PROXIES", "ADMIN_USER",
                 "ADMIN_NAMA", "ADMIN_SANDI"):
        assert nama in isi, f"{nama} belum ada di .env.example"
    assert isi["SECRET_KEY"] == "" and isi["ADMIN_SANDI"] == ""
    assert isi["APP_ENV"] == "production"
    assert not re.search(r"\b[0-9a-f]{32,}\b", baca(".env.example")), \
        ".env.example tidak boleh berisi kunci sungguhan"


def uji_41_gitignore_melindungi_rahasia(tmp):
    pola = [b.strip() for b in baca(".gitignore").splitlines()
            if b.strip() and not b.startswith("#")]
    for wajib in (".env", "data/", "__pycache__/", "*.pyc", "venv/",
                  "*.log"):
        assert wajib in pola, f".gitignore belum memuat {wajib}"
    assert ".env.example" not in pola
    assert ".env*" not in pola and "*.example" not in pola


def uji_42_tidak_ada_rahasia_di_kode(tmp):
    pola_kunci = re.compile(
        r"SECRET_KEY\s*=\s*[\"']([^\"']{12,})[\"']")
    pola_hex = re.compile(r"[\"'][0-9a-f]{40,}[\"']")
    bermasalah = []
    for berkas in AKAR.rglob("*"):
        rel = berkas.relative_to(AKAR).as_posix()
        if (berkas.suffix not in (".py", ".html", ".txt", ".service",
                                  ".conf", "") or "__pycache__" in rel
                or rel.startswith(("data/", "bukti/"))
                or berkas.name.startswith(("cek_", "uji_"))
                or not berkas.is_file()):
            continue
        isi = berkas.read_text(encoding="utf-8", errors="ignore")
        for m in pola_kunci.finditer(isi):
            if m.group(1) != KUNCI_BAWAAN:
                bermasalah.append(f"{rel}: SECRET_KEY tertulis")
        if pola_hex.search(isi):
            bermasalah.append(f"{rel}: teks heksadesimal panjang")
        if "scrypt:" in isi and berkas.suffix != ".html":
            bermasalah.append(f"{rel}: hash kata sandi")
    assert not bermasalah, bermasalah


def uji_43_regresi_login_dan_rbac(tmp):
    hasil = subprocess.run([sys.executable, "cek_auth.py"], cwd=AKAR,
                           capture_output=True, text=True, timeout=300,
                           env=lingkungan())
    assert "Skor pemeriksa: 35/35" in hasil.stdout, hasil.stdout[-300:]


def uji_44_uji_deploy_siswa(tmp):
    hasil = subprocess.run([sys.executable, "uji_deploy.py"], cwd=AKAR,
                           capture_output=True, text=True, timeout=120,
                           env=lingkungan())
    cocok = re.search(r"Hasil uji_deploy: (\d+)/(\d+) lulus", hasil.stdout)
    assert cocok and cocok.group(1) == cocok.group(2) \
        and int(cocok.group(2)) >= 4, \
        f"uji_deploy.py: {hasil.stdout.strip().splitlines()[-1:]}"
    kode = baca("uji_deploy.py")
    assert "NotImplementedError" not in kode


def uji_45_head_bukan_percobaan_login(tmp):
    klien, repo, _ = klien_baru(tmp)
    for _ in range(8):
        assert klien.head("/masuk").status_code == 200
        assert klien.head("/daftar").status_code == 200
    aksi = [c["aksi"] for c in repo.audit.baca()]
    assert "MASUK" not in aksi and "DAFTAR" not in aksi[1:], aksi
    klien.get("/masuk")
    with klien.session_transaction() as sesi:
        token = sesi["csrf"]
    jawab = klien.post("/masuk", data={"username": "siti", "sandi": SANDI,
                                       "csrf_token": token})
    assert jawab.status_code == 302, "HEAD tidak boleh mengunci akun"


if __name__ == "__main__":
    daftar = [f for n, f in sorted(
        globals().items(),
        key=lambda x: int(x[0].split("_")[1])
        if x[0].startswith("uji_") else 0) if n.startswith("uji_")]
    lulus = 0
    for uji in daftar:
        with tempfile.TemporaryDirectory() as folder:
            try:
                uji(Path(folder))
                print(f"LULUS  {uji.__name__}")
                lulus += 1
            except Exception as e:
                baris = traceback.extract_tb(e.__traceback__)[-1]
                print(f"GAGAL  {uji.__name__}: {type(e).__name__} "
                      f"{e} (baris {baris.lineno})")
    print(f"Skor pemeriksa: {lulus}/{len(daftar)}")
