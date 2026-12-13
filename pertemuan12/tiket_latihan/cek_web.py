# cek_web.py
# Pemeriksa otomatis Tugas 4 tahap web (Flask, MVC): 26 uji sesuai
# Tabel 17 modul. Catatan: berkas ini disusun ulang dari daftar uji pada
# modul karena berkas resmi (Kode Praktik Pertemuan 12) tidak disertakan.
# Jalankan dari dalam folder proyek: python cek_web.py

import contextlib
import json
import logging
import re
import tempfile
import traceback
from pathlib import Path

from flask import template_rendered

from app import create_app
from domain.models import RUTE, Tiket
from repo.tiket_repository import TiketRepository
from utils.audit import JejakAudit

AKAR = Path(__file__).parent
JAM = "2026-11-24T08:00:00+07:00"
DATA = {"nama": "Siti Aminah", "rute": "R1", "tanggal": "2026-12-20",
        "kelas": "Eksekutif"}
logging.getLogger().addHandler(logging.NullHandler())


def repo_baru(tmp, nama="data.json", dengan_audit=True):
    audit = JejakAudit(Path(tmp) / "audit.jsonl", aktor="web",
                       waktu=lambda: JAM) if dengan_audit else None
    return TiketRepository(Path(tmp) / nama, audit)


def klien_baru(tmp, **kw):
    repo = repo_baru(tmp, **kw)
    app = create_app(repo=repo)
    app.config["TESTING"] = True
    return app.test_client(), repo, app


@contextlib.contextmanager
def rekam(app):
    """Rekam konteks yang dikirim ke render_template."""
    daftar = []

    def catat(sender, template, context, **extra):
        daftar.append((template.name, dict(context)))

    template_rendered.connect(catat, app)
    try:
        yield daftar
    finally:
        template_rendered.disconnect(catat, app)


def konteks(rekaman, nama):
    for n, c in reversed(rekaman):
        if n == nama:
            return c
    raise AssertionError(f"template {nama} tidak dirender")


def pesan(klien, **ubah):
    return klien.post("/tiket/baru", data=dict(DATA, **ubah))


def teks(jawab):
    return jawab.get_data(as_text=True)


@contextlib.contextmanager
def pulihkan_logging():
    akar = logging.getLogger()
    werk = logging.getLogger("werkzeug")
    lama = (list(akar.handlers), akar.level, list(werk.handlers),
            werk.propagate, werk.level)
    try:
        yield
    finally:
        for h in list(akar.handlers):
            if h not in lama[0]:
                h.close()
        akar.handlers[:] = lama[0]            # pulihkan yang dilepas
        akar.setLevel(lama[1])
        werk.handlers[:] = lama[2]
        werk.propagate, werk.level = lama[3], lama[4]


def uji_01_struktur_proyek(tmp):
    perlu = ["app.py", "controller/tiket_controller.py",
             "domain/models.py", "repo/tiket_repository.py",
             "utils/audit.py", "utils/konfigurasi_log.py",
             "templates/base.html", "templates/404.html",
             "templates/500.html", "templates/audit.html",
             "templates/tiket/daftar.html", "templates/tiket/form.html",
             "templates/tiket/detail.html", "static/gaya.css",
             "requirements.txt", "uji_web.py"]
    hilang = [p for p in perlu if not (AKAR / p).exists()]
    assert not hilang, f"berkas hilang: {hilang}"


def uji_02_pemisahan_lapisan(tmp):
    kode = (AKAR / "controller/tiket_controller.py") \
        .read_text(encoding="utf-8")
    kode = re.sub(r"#.*", "", kode)
    for terlarang in (r"\bopen\(", r"\bimport json", r"\bprint\(",
                      r"\binput\("):
        assert not re.search(terlarang, kode), \
            f"controller memakai {terlarang}"
    for folder in ("domain", "repo", "utils"):
        for berkas in (AKAR / folder).glob("*.py"):
            isi = berkas.read_text(encoding="utf-8")
            assert not re.search(r"^\s*(import|from)\s+flask", isi, re.M), \
                f"{berkas.name} mengenal Flask"


def uji_03_factory_menyuntik_repo(tmp):
    repo = repo_baru(tmp)
    app = create_app(repo=repo)
    assert app.config["REPO"] is repo
    assert app.config["SECRET_KEY"]


def uji_04_dua_aplikasi_terpisah(tmp):
    (Path(tmp) / "a").mkdir()
    (Path(tmp) / "b").mkdir()
    k1, r1, _ = klien_baru(Path(tmp) / "a")
    k2, r2, _ = klien_baru(Path(tmp) / "b")
    pesan(k1)
    assert len(r1.semua()) == 1 and r2.semua() == []
    assert "Belum ada tiket" in teks(k2.get("/"))


def uji_05_repo_bawaan_membuat_berkas(tmp):
    folder = Path(tmp) / "data"
    with pulihkan_logging():
        app = create_app(folder_data=folder)
        app.config["TESTING"] = True
        pesan(app.test_client())
    assert (folder / "data.json").exists(), "data.json tidak dibuat"
    assert (folder / "audit.jsonl").exists(), "audit.jsonl tidak dibuat"


def uji_06_filter_rupiah(tmp):
    _, _, app = klien_baru(tmp)
    rupiah = app.jinja_env.filters.get("rupiah")
    assert rupiah is not None, "filter rupiah belum didaftarkan"
    assert rupiah(162000) == "Rp162.000" and rupiah(0) == "Rp0"


def uji_07_halaman_404(tmp):
    klien, _, _ = klien_baru(tmp)
    jawab = klien.get("/tidak-ada")
    assert jawab.status_code == 404
    assert "tidak ditemukan" in teks(jawab)
    assert "Traceback" not in teks(jawab)


def uji_08_halaman_500(tmp):
    repo = repo_baru(tmp)
    app = create_app(repo=repo)
    app.config["PROPAGATE_EXCEPTIONS"] = False

    @app.route("/rusak")
    def rusak():
        return 1 / 0

    app.logger.handlers.clear()
    app.logger.propagate = True               # log ke handler root saja
    jawab = app.test_client().get("/rusak")
    isi = teks(jawab)
    assert jawab.status_code == 500, jawab.status_code
    assert "Traceback" not in isi and "ZeroDivisionError" not in isi
    assert "kesalahan" in isi.lower()


def uji_09_daftar_konteks(tmp):
    klien, repo, app = klien_baru(tmp)
    pesan(klien)
    pesan(klien, nama="Budi Santoso", rute="R3", kelas="Ekonomi")
    with rekam(app) as r:
        assert klien.get("/").status_code == 200
    c = konteks(r, "tiket/daftar.html")
    assert [t.id_tiket for t in c["daftar"]] == ["TK-0001", "TK-0002"]
    assert c["q"] == "" and c["total"] == 162000 + 35000


def uji_10_daftar_cari(tmp):
    klien, _, app = klien_baru(tmp)
    pesan(klien)
    pesan(klien, nama="Budi Santoso", rute="R3", kelas="Ekonomi")
    with rekam(app) as r:
        klien.get("/?q=%20BUDI%20")
    c = konteks(r, "tiket/daftar.html")
    assert [t.id_tiket for t in c["daftar"]] == ["TK-0002"]
    assert c["q"] == "BUDI" and c["total"] == 162000 + 35000


def uji_11_pesan_get(tmp):
    klien, _, app = klien_baru(tmp)
    with rekam(app) as r:
        jawab = klien.get("/tiket/baru")
    assert jawab.status_code == 200
    c = konteks(r, "tiket/form.html")
    assert c["mode"] == "baru" and set(c["rute"]) == set(RUTE)


def uji_12_pesan_post_sah(tmp):
    klien, repo, _ = klien_baru(tmp)
    jawab = pesan(klien)
    assert jawab.status_code == 302, jawab.status_code
    assert jawab.headers["Location"].endswith("/tiket/TK-0001")
    t = repo.cari_id("TK-0001")
    assert t.harga == 162000 and t.nama_penumpang == "Siti Aminah"


def uji_13_pesan_post_tidak_sah(tmp):
    klien, repo, _ = klien_baru(tmp)
    for salah in ({"nama": "  "}, {"tanggal": "besok"},
                  {"kelas": "Premium"}):
        jawab = pesan(klien, **salah)
        assert jawab.status_code == 400, (salah, jawab.status_code)
        assert 'role="alert"' in teks(jawab)
    assert repo.semua() == []


def uji_14_pesan_rute_tidak_dikenal(tmp):
    klien, repo, _ = klien_baru(tmp)
    jawab = pesan(klien, rute="R9")
    assert jawab.status_code == 400
    assert "Pilih rute yang tersedia" in teks(jawab)
    assert repo.semua() == []


def uji_15_detail_ada(tmp):
    klien, repo, app = klien_baru(tmp)
    pesan(klien)
    with rekam(app) as r:
        jawab = klien.get("/tiket/tk-0001")
    assert jawab.status_code == 200
    c = konteks(r, "tiket/detail.html")
    assert c["tiket"].id_tiket == "TK-0001"
    assert [x["aksi"] for x in c["riwayat"]] == ["TAMBAH"]


def uji_16_detail_tidak_ada(tmp):
    klien, _, _ = klien_baru(tmp)
    assert klien.get("/tiket/TK-9999").status_code == 404
    assert klien.get("/tiket/TK-9999/ubah").status_code == 404


def uji_17_ubah_get(tmp):
    klien, _, app = klien_baru(tmp)
    pesan(klien)
    with rekam(app) as r:
        jawab = klien.get("/tiket/TK-0001/ubah")
    assert jawab.status_code == 200
    c = konteks(r, "tiket/form.html")
    assert c["mode"] == "ubah" and c["aksi"].endswith("/tiket/TK-0001/ubah")
    assert c["nilai"]["nama"] == "Siti Aminah"
    assert c["nilai"]["kelas"] == "Eksekutif"
    assert c["nilai"]["tanggal"] == "2026-12-20"


def uji_18_ubah_post_sah(tmp):
    klien, repo, _ = klien_baru(tmp)
    pesan(klien)
    jawab = klien.post("/tiket/TK-0001/ubah",
                       data={"tanggal": "", "kelas": "Bisnis"})
    assert jawab.status_code == 302, jawab.status_code
    t = repo.cari_id("TK-0001")
    assert t.kelas == "Bisnis" and t.harga == 103000
    assert t.tanggal == "2026-12-20"          # kosong berarti tetap


def uji_19_ubah_post_tidak_sah(tmp):
    klien, repo, _ = klien_baru(tmp)
    pesan(klien)
    for data in ({"tanggal": "20-12-2026", "kelas": ""},
                 {"tanggal": "", "kelas": "Premium"}):
        jawab = klien.post("/tiket/TK-0001/ubah", data=data)
        assert jawab.status_code == 400, jawab.status_code
        assert 'role="alert"' in teks(jawab)
    t = repo.cari_id("TK-0001")
    assert t.kelas == "Eksekutif" and t.tanggal == "2026-12-20"


def uji_20_batalkan(tmp):
    klien, repo, _ = klien_baru(tmp)
    pesan(klien)
    pesan(klien, nama="Budi", rute="R3", kelas="Ekonomi")
    jawab = klien.post("/tiket/TK-0001/batalkan")
    assert jawab.status_code == 302
    assert [t.id_tiket for t in repo.semua()] == ["TK-0002"]
    assert "TK-0001 dibatalkan" in teks(klien.get("/"))
    assert repo.id_berikutnya() == "TK-0003"      # ID tidak dipakai ulang


def uji_21_batalkan_tidak_ada_dan_get(tmp):
    klien, _, _ = klien_baru(tmp)
    pesan(klien)
    assert klien.post("/tiket/TK-9999/batalkan").status_code == 404
    assert klien.get("/tiket/TK-0001/batalkan").status_code == 405


def uji_22_halaman_audit(tmp):
    klien, repo, app = klien_baru(tmp)
    pesan(klien)
    klien.post("/tiket/TK-0001/ubah", data={"tanggal": "", "kelas": "Bisnis"})
    with rekam(app) as r:
        jawab = klien.get("/audit")
    assert jawab.status_code == 200
    c = konteks(r, "audit.html")
    assert c["utuh"] is True and c["baris"] is None
    assert [x["no"] for x in c["catatan"]] == [2, 1]     # terbaru dahulu
    berkas = Path(tmp) / "audit.jsonl"
    berkas.write_text(berkas.read_text(encoding="utf-8")
                      .replace("103000", "1"), encoding="utf-8")
    with rekam(app) as r:
        jawab = klien.get("/audit")
    c = konteks(r, "audit.html")
    assert c["utuh"] is False and c["baris"] == 2
    assert "PERINGATAN" in teks(jawab) and "baris 2" in teks(jawab)


def uji_23_navigasi_dan_flash(tmp):
    klien, _, _ = klien_baru(tmp)
    halaman = teks(klien.get("/"))
    for tujuan in ('href="/"', 'href="/tiket/baru"', 'href="/audit"'):
        assert tujuan in halaman, f"tautan {tujuan} tidak ada"
    pesan(klien)
    pertama = teks(klien.get("/"))
    kedua = teks(klien.get("/"))
    assert pertama.count("TK-0001 dipesan") == 1 and 'role="alert"' in pertama
    assert "TK-0001 dipesan" not in kedua, "flash tampil lebih dari sekali"


def uji_24_daftar_html(tmp):
    klien, _, _ = klien_baru(tmp)
    kosong = teks(klien.get("/"))
    assert "Belum ada tiket" in kosong and "<table" not in kosong
    assert "Total pendapatan: Rp0" in kosong
    pesan(klien)
    pesan(klien, nama="Budi Santoso", rute="R3", kelas="Ekonomi")
    halaman = teks(klien.get("/"))
    assert halaman.count("<tr") == 3, "satu baris judul + dua tiket"
    assert "Rp162.000" in halaman and "Rp35.000" in halaman
    assert "Total pendapatan: Rp197.000" in halaman
    assert 'href="/tiket/TK-0001"' in halaman
    cari = teks(klien.get("/?q=budi"))
    assert 'name="q"' in cari and 'value="budi"' in cari
    assert cari.count("<tr") == 2


def uji_25_form_html(tmp):
    klien, _, _ = klien_baru(tmp)
    baru = teks(klien.get("/tiket/baru"))
    for nama in ('name="nama"', 'name="rute"', 'name="tanggal"',
                 'name="kelas"', 'type="submit"'):
        assert nama in baru, f"{nama} tidak ada pada form baru"
    for kode in RUTE:
        assert f'value="{kode}"' in baru
    for kelas in ("Ekonomi", "Bisnis", "Eksekutif"):
        assert f'value="{kelas}"' in baru
    terisi = teks(pesan(klien, rute="R4", tanggal="besok"))
    assert 'value="R4" selected' in terisi, "rute tidak terpilih ulang"
    assert 'value="besok"' in terisi and 'value="Siti Aminah"' in terisi
    pesan(klien)
    ubah = teks(klien.get("/tiket/TK-0001/ubah"))
    assert 'name="nama"' not in ubah and 'name="rute"' not in ubah
    assert 'name="tanggal"' in ubah and 'value="2026-12-20"' in ubah
    assert 'value="Eksekutif" selected' in ubah


def uji_26_autoescape(tmp):
    klien, _, _ = klien_baru(tmp)
    serangan = "<script>alert(1)</script>"
    galat = teks(pesan(klien, kelas=serangan))
    assert serangan not in galat and "&lt;script&gt;" in galat
    pesan(klien, nama=serangan)
    daftar = teks(klien.get("/"))
    assert serangan not in daftar and "&lt;script&gt;" in daftar
    assert serangan not in teks(klien.get("/?q=" + serangan))


if __name__ == "__main__":
    daftar = [f for n, f in sorted(
        globals().items(),
        key=lambda x: int(x[0].split("_")[1])
        if x[0].startswith("uji_") else 0) if n.startswith("uji_")]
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
    print(f"Skor pemeriksa: {lulus}/{len(daftar)}")
