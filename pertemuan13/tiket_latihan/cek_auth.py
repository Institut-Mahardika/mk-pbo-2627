# cek_auth.py
# Pemeriksa otomatis Tugas 4 tahap login dan RBAC: 35 uji sesuai Tabel 18
# modul. Catatan: berkas ini disusun ulang dari daftar uji pada modul
# karena berkas resmi (Kode Praktik Pertemuan 13) tidak disertakan.
# Jalankan dari dalam folder proyek: python cek_auth.py

import contextlib
import json
import logging
import os
import re
import tempfile
import traceback
from datetime import timedelta
from pathlib import Path

from flask import template_rendered

from app import create_app
from controller.keamanan import aktor_sekarang
from domain.models import Tiket
from domain.pengguna import PERAN, Pengguna
from layanan.auth import (PESAN_GAGAL, AkunTerkunci, GalatAutentikasi,
                          LayananAuth)
from repo.pengguna_repository import PenggunaRepository
from repo.tiket_repository import TiketRepository
from utils.audit import JejakAudit
from utils.sandi import KebijakanSandi, buat_hash, cocok

AKAR = Path(__file__).parent
SANDI = "kereta-api-pagi-hari"
DATA = {"nama": "Siti Aminah", "rute": "R1", "tanggal": "2026-12-20",
        "kelas": "Eksekutif"}
logging.getLogger().addHandler(logging.NullHandler())


class Jam:
    """Jam buatan yang dapat dimajukan tanpa menunggu."""

    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def rakit(tmp, jam=None):
    """Repository dan layanan dengan akun admin, siti, dan budi."""
    audit = JejakAudit(Path(tmp) / "audit.jsonl", aktor=aktor_sekarang)
    repo = TiketRepository(Path(tmp) / "data.json", audit)
    pengguna = PenggunaRepository(Path(tmp) / "pengguna.json")
    layanan = LayananAuth(pengguna, audit, jam or Jam())
    layanan.daftar("admin", "Admin Uji", SANDI, peran="admin")
    layanan.daftar("siti", "Siti Aminah", SANDI)
    layanan.daftar("budi", "Budi Santoso", SANDI)
    return repo, pengguna, audit


def klien_baru(tmp, jam=None):
    jam = jam or Jam()
    repo, pengguna, audit = rakit(tmp, jam)
    app = create_app(repo=repo, pengguna_repo=pengguna, jam=jam)
    app.config["TESTING"] = True
    return app.test_client(), repo, app


def token(klien):
    with klien.session_transaction() as sesi:
        return sesi.get("csrf", "")


def masuk(klien, username, sandi=SANDI, **tambahan):
    klien.get("/masuk")
    data = {"username": username, "sandi": sandi,
            "csrf_token": token(klien)}
    data.update(tambahan)
    return klien.post("/masuk", data=data)


def kirim(klien, url, data=None):
    """POST dengan token CSRF yang sah (token terbit saat halaman dibuka)."""
    if not token(klien):
        klien.get("/")
    if not token(klien):
        klien.get("/masuk")
    data = dict(data or {})
    data["csrf_token"] = token(klien)
    return klien.post(url, data=data)


def teks(jawab):
    return jawab.get_data(as_text=True)


def tiket_milik(nomor, pemilik, nama="Penumpang", kelas="Ekonomi"):
    return Tiket(f"TK-{nomor:04d}", nama, "Cirebon - Purwokerto", 135,
                 "2026-12-21", kelas, pemilik=pemilik)


@contextlib.contextmanager
def rekam(app):
    daftar = []

    def catat(sender, template, context, **extra):
        daftar.append((template.name, dict(context)))

    template_rendered.connect(catat, app)
    try:
        yield daftar
    finally:
        template_rendered.disconnect(catat, app)


def baca_berkas(nama):
    return re.sub(r"#.*", "", (AKAR / nama).read_text(encoding="utf-8"))


def uji_01_struktur_proyek(tmp):
    perlu = ["app.py", "buat_admin.py", "controller/keamanan.py",
             "controller/auth_controller.py",
             "controller/tiket_controller.py", "domain/models.py",
             "domain/pengguna.py", "repo/pengguna_repository.py",
             "repo/tiket_repository.py", "layanan/auth.py",
             "utils/sandi.py", "utils/audit.py", "templates/base.html",
             "templates/masuk.html", "templates/daftar_akun.html",
             "templates/403.html", "templates/404.html",
             "uji_auth.py", "requirements.txt"]
    hilang = [p for p in perlu if not (AKAR / p).exists()]
    assert not hilang, f"berkas hilang: {hilang}"


def uji_02_pemisahan_lapisan(tmp):
    for berkas in ("controller/keamanan.py",
                   "controller/auth_controller.py",
                   "controller/tiket_controller.py"):
        kode = baca_berkas(berkas)
        for terlarang in (r"\bopen\(", r"\bimport json", r"\bprint\(",
                          r"\binput\("):
            assert not re.search(terlarang, kode), \
                f"{berkas} memakai {terlarang}"
    for folder in ("domain", "repo", "layanan", "utils"):
        for berkas in (AKAR / folder).glob("*.py"):
            isi = berkas.read_text(encoding="utf-8")
            assert not re.search(r"^\s*(import|from)\s+flask", isi,
                                 re.M), f"{berkas.name} mengenal Flask"
    for berkas in ("utils/sandi.py", "layanan/auth.py",
                   "domain/pengguna.py"):
        assert "hashlib" not in baca_berkas(berkas), \
            f"{berkas} memakai hashlib untuk kata sandi"


def uji_03_hash_sandi(tmp):
    h1, h2 = buat_hash(SANDI), buat_hash(SANDI)
    assert h1 != SANDI and SANDI not in h1
    assert h1 != h2, "salt harus acak"
    assert cocok(SANDI, h1) and cocok(SANDI, h2)
    assert not cocok("sandi-lain-lagi", h1)


def uji_04_hash_bukan_sha256_polos(tmp):
    import hashlib
    h = buat_hash(SANDI)
    assert h.startswith(("scrypt:", "pbkdf2:")), h[:12]
    assert h != hashlib.sha256(SANDI.encode()).hexdigest()


def uji_05_kebijakan_sandi(tmp):
    for salah, username in [("pendek", "ani"), ("budisantoso", "budisantoso"),
                            ("Password123", "ani"), ("1234567890", "ani")]:
        try:
            KebijakanSandi.periksa(salah, username)
        except ValueError:
            continue
        raise AssertionError(f"{salah!r} seharusnya ditolak")
    KebijakanSandi.periksa(SANDI, "ani")          # tidak boleh error
    KebijakanSandi.periksa(SANDI)


def uji_06_izin_peran(tmp):
    semua = ["tiket.pesan", "tiket.lihat_semua", "tiket.ubah",
             "tiket.batalkan_semua", "audit.lihat"]
    admin, pelanggan = PERAN["admin"], PERAN["pelanggan"]
    assert all(admin.boleh(i) for i in semua)
    assert [i for i in semua if pelanggan.boleh(i)] == ["tiket.pesan"]
    akun = Pengguna("siti", "Siti", "pelanggan", "x")
    assert akun.boleh("tiket.pesan") and not akun.boleh("audit.lihat")


def uji_07_pengguna_valid_dan_repr(tmp):
    for args in [("AB", "Ani", "admin", "h"), ("ani", " ", "admin", "h"),
                 ("ani", "Ani", "dewa", "h"), ("a b c", "Ani", "admin", "h")]:
        try:
            Pengguna(*args)
        except ValueError:
            continue
        raise AssertionError(f"{args} seharusnya ditolak")
    akun = Pengguna("  Ani ", "Ani", "pelanggan", "scrypt:RAHASIA")
    assert akun.username == "ani"
    assert "RAHASIA" not in repr(akun) and "scrypt" not in repr(akun)
    assert Pengguna.from_dict(akun.to_dict()).to_dict() == akun.to_dict()


def uji_08_pengguna_repository(tmp):
    repo = PenggunaRepository(Path(tmp) / "p.json")
    assert repo.semua() == [] and not repo.ada_admin()
    repo.tambah(Pengguna("ani", "Ani", "admin", "h"))
    try:
        repo.tambah(Pengguna("ANI", "Lain", "pelanggan", "h"))
    except ValueError:
        pass
    else:
        raise AssertionError("username ganda seharusnya ditolak")
    assert repo.cari(" Ani ").nama == "Ani" and repo.ada_admin()
    ulang = PenggunaRepository(Path(tmp) / "p.json")
    assert [p.username for p in ulang.semua()] == ["ani"]


def uji_09_daftar_menyimpan_hash(tmp):
    _, pengguna, audit = rakit(tmp)
    baru = LayananAuth(pengguna, audit).daftar("dewi", "Dewi Lestari", SANDI)
    assert baru.peran.nama == "pelanggan", "peran bawaan harus pelanggan"
    assert cocok(SANDI, pengguna.cari("dewi").hash_sandi)
    for berkas in ("pengguna.json", "audit.jsonl"):
        isi = (Path(tmp) / berkas).read_text(encoding="utf-8")
        assert SANDI not in isi, f"kata sandi asli ada di {berkas}"
    c = [x for x in audit.baca() if x["id"] == "dewi"][-1]
    assert c["aksi"] == "DAFTAR" and c["aktor"] == "dewi"


def uji_10_daftar_tidak_sah(tmp):
    _, pengguna, audit = rakit(tmp)
    layanan = LayananAuth(pengguna, audit)
    for args in [("baru1", "Baru", "pendek"), ("siti", "Siti Dua", SANDI),
                 ("AB", "Ani", SANDI), ("baru2", " ", SANDI),
                 ("baru3", "Baru", "Password123")]:
        try:
            layanan.daftar(*args)
        except ValueError:
            continue
        raise AssertionError(f"{args[0]} seharusnya ditolak")
    assert sorted(p.username for p in pengguna.semua()) == \
        ["admin", "budi", "siti"]


def uji_11_masuk_berhasil_tercatat(tmp):
    _, pengguna, audit = rakit(tmp)
    layanan = LayananAuth(pengguna, audit)
    akun = layanan.masuk(" SITI ", SANDI)
    assert akun.username == "siti"
    c = audit.baca()[-1]
    assert (c["aksi"], c["id"], c["status"], c["aktor"]) == \
        ("MASUK", "siti", "BERHASIL", "siti")


def uji_12_pesan_galat_sama(tmp):
    _, pengguna, audit = rakit(tmp)
    layanan = LayananAuth(pengguna, audit)
    pesan = []
    for username in ("siti", "tidak_ada"):
        try:
            layanan.masuk(username, "sandi-yang-salah")
        except GalatAutentikasi as e:
            assert not isinstance(e, AkunTerkunci)
            pesan.append(str(e))
        else:
            raise AssertionError("login salah seharusnya ditolak")
    assert pesan[0] == pesan[1] == PESAN_GAGAL
    gagal = [c for c in audit.baca() if c["aksi"] == "MASUK"]
    assert [c["status"] for c in gagal] == ["GAGAL", "GAGAL"]
    assert "sandi-yang-salah" not in json.dumps(gagal)


def uji_13_penguncian_akun(tmp):
    jam = Jam()
    _, pengguna, audit = rakit(tmp, jam)
    layanan = LayananAuth(pengguna, audit, jam)
    for _ in range(layanan.BATAS_GAGAL):
        try:
            layanan.masuk("siti", "salah-terus-menerus")
        except GalatAutentikasi:
            pass
    try:
        layanan.masuk("siti", SANDI)                # sandi benar pun ditolak
    except AkunTerkunci:
        pass
    else:
        raise AssertionError("akun seharusnya terkunci")
    jam.t += layanan.DURASI_KUNCI + 1
    assert layanan.masuk("siti", SANDI).username == "siti"
    # keberhasilan menghapus hitungan: satu salah tidak langsung mengunci
    try:
        layanan.masuk("siti", "salah-sekali-saja")
    except GalatAutentikasi:
        pass
    assert layanan.masuk("siti", SANDI).username == "siti"


def uji_14_create_app_aman(tmp):
    _, _, app = klien_baru(tmp)
    assert app.config["SESSION_COOKIE_HTTPONLY"] is True
    assert app.config["SESSION_COOKIE_SAMESITE"] == "Lax"
    assert app.config["PERMANENT_SESSION_LIFETIME"] == timedelta(hours=2)
    asli = os.environ.get("COOKIE_AMAN")
    try:
        os.environ["COOKIE_AMAN"] = "1"
        (Path(tmp) / "aman").mkdir()
        _, _, aman = klien_baru(Path(tmp) / "aman")
        assert aman.config["SESSION_COOKIE_SECURE"] is True
    finally:
        if asli is None:
            os.environ.pop("COOKIE_AMAN", None)
        else:
            os.environ["COOKIE_AMAN"] = asli
    assert app.config["SESSION_COOKIE_SECURE"] is False


def uji_15_tamu_dialihkan(tmp):
    klien, _, _ = klien_baru(tmp)
    for url in ("/", "/tiket/baru", "/tiket/TK-0001", "/audit",
                "/tiket/TK-0001/ubah"):
        jawab = klien.get(url)
        assert jawab.status_code == 302, (url, jawab.status_code)
        assert "/masuk" in jawab.headers["Location"], url


def uji_16_halaman_masuk(tmp):
    klien, _, _ = klien_baru(tmp)
    jawab = klien.get("/masuk?next=/tiket/baru")
    halaman = teks(jawab)
    assert jawab.status_code == 200
    assert 'name="csrf_token"' in halaman and 'type="hidden"' in halaman
    assert 'name="username"' in halaman
    sandi = re.search(r'<input[^>]*name="sandi"[^>]*>', halaman).group(0)
    assert 'type="password"' in sandi and "value=" not in sandi
    assert 'value="/tiket/baru"' in halaman


def uji_17_masuk_berhasil_web(tmp):
    klien, _, _ = klien_baru(tmp)
    klien.get("/masuk")
    sebelum = token(klien)
    jawab = masuk(klien, "siti")
    assert jawab.status_code == 302
    assert jawab.headers["Location"].endswith("/")
    with klien.session_transaction() as sesi:
        assert sesi.get("uid") == "siti"
    assert token(klien) != sebelum, "token CSRF harus berganti"
    assert "Selamat datang" in teks(klien.get("/"))


def uji_18_masuk_gagal_web(tmp):
    klien, _, _ = klien_baru(tmp)
    hasil = []
    for username in ("siti", "tidak_ada"):
        jawab = masuk(klien, username, "sandi-yang-salah")
        halaman = teks(jawab)
        assert jawab.status_code == 401, jawab.status_code
        assert PESAN_GAGAL in halaman
        assert "sandi-yang-salah" not in halaman, "sandi diisi ulang"
        assert f'value="{username}"' in halaman
        hasil.append(PESAN_GAGAL in halaman)
    with klien.session_transaction() as sesi:
        assert "uid" not in sesi


def uji_19_next_aman(tmp):
    kasus = [("/tiket/baru", "/tiket/baru"),
             ("https://jahat.example", "/"),
             ("//jahat.example", "/"),
             ("/\\jahat.example", "/"),
             ("javascript:alert(1)", "/")]
    for nomor, (tujuan, harapan) in enumerate(kasus):
        folder = Path(tmp) / f"n{nomor}"
        folder.mkdir()
        klien, _, _ = klien_baru(folder)
        jawab = masuk(klien, "siti", next=tujuan)
        lokasi = jawab.headers["Location"]
        assert lokasi.endswith(harapan) and "jahat" not in lokasi, \
            (tujuan, lokasi)
    (Path(tmp) / "t").mkdir()
    klien, _, _ = klien_baru(Path(tmp) / "t")
    asal = klien.get("/tiket/baru")
    assert "next=" in asal.headers["Location"]


def uji_20_penguncian_web(tmp):
    jam = Jam()
    klien, _, _ = klien_baru(tmp, jam)
    for _ in range(5):
        masuk(klien, "siti", "sandi-salah-terus")
    jawab = masuk(klien, "siti")                  # sandi benar tetap ditolak
    assert jawab.status_code == 429, jawab.status_code
    assert "Terlalu banyak percobaan" in teks(jawab)
    jam.t += 301
    assert masuk(klien, "siti").status_code == 302


def uji_21_keluar(tmp):
    klien, _, _ = klien_baru(tmp)
    masuk(klien, "siti")
    assert klien.get("/keluar").status_code == 405
    jawab = kirim(klien, "/keluar")
    assert jawab.status_code == 302 and "/masuk" in jawab.headers["Location"]
    with klien.session_transaction() as sesi:
        assert "uid" not in sesi
    assert klien.get("/").status_code == 302


def uji_22_daftar_akun_web(tmp):
    klien, _, app = klien_baru(tmp)
    assert klien.get("/daftar").status_code == 200
    data = {"username": "dewi", "nama": "Dewi", "sandi": SANDI,
            "ulang": SANDI, "peran": "admin"}
    jawab = kirim(klien, "/daftar", data)
    assert jawab.status_code == 302 and "/masuk" in jawab.headers["Location"]
    assert app.config["PENGGUNA"].cari("dewi").peran.nama == "pelanggan"
    with klien.session_transaction() as sesi:
        assert "uid" not in sesi, "tidak boleh login otomatis"
    salah = kirim(klien, "/daftar", dict(data, username="dewi2",
                                         ulang="beda-beda-beda"))
    assert salah.status_code == 400 and "tidak sama" in teks(salah)
    assert 'value="dewi2"' in teks(salah)


def uji_23_csrf_form_login(tmp):
    klien, _, _ = klien_baru(tmp)
    assert klien.post("/masuk", data={"username": "siti",
                                      "sandi": SANDI}).status_code == 403
    klien.get("/masuk")
    assert klien.post("/masuk", data={"username": "siti", "sandi": SANDI,
                                      "csrf_token": "palsu"}
                      ).status_code == 403
    with klien.session_transaction() as sesi:
        assert "uid" not in sesi


def uji_24_csrf_aksi_pengubah(tmp):
    klien, repo, _ = klien_baru(tmp)
    repo.tambah(tiket_milik(1, "siti"))
    masuk(klien, "siti")
    assert klien.post("/tiket/baru", data=DATA).status_code == 403
    assert klien.post("/tiket/TK-0001/batalkan").status_code == 403
    assert klien.post("/keluar").status_code == 403
    assert len(repo.semua()) == 1
    assert klien.get("/").status_code == 200       # GET tidak dijaga CSRF


def uji_25_dua_aplikasi_terpisah(tmp):
    (Path(tmp) / "a").mkdir()
    (Path(tmp) / "b").mkdir()
    k1, r1, a1 = klien_baru(Path(tmp) / "a")
    k2, r2, a2 = klien_baru(Path(tmp) / "b")
    assert a1.config["REPO"] is not a2.config["REPO"]
    assert a1.config["PENGGUNA"] is not a2.config["PENGGUNA"]
    masuk(k1, "siti")
    kirim(k1, "/tiket/baru", DATA)
    assert len(r1.semua()) == 1 and r2.semua() == []
    assert k2.get("/").status_code == 302          # session k1 tak berlaku


def uji_26_token_per_session(tmp):
    k1, _, _ = klien_baru(tmp)
    k2 = k1.application.test_client()
    k1.get("/masuk")
    k2.get("/masuk")
    t1, t2 = token(k1), token(k2)
    assert t1 and t2 and t1 != t2, "token harus berbeda per session"
    k1.get("/masuk")
    assert token(k1) == t1, "token harus stabil dalam satu session"


def uji_27_daftar_menurut_peran(tmp):
    klien, repo, app = klien_baru(tmp)
    repo.tambah(tiket_milik(1, "siti"))            # Ekonomi 35.000
    repo.tambah(tiket_milik(2, "budi", kelas="Bisnis"))   # 69.000
    masuk(klien, "admin")
    with rekam(app) as r:
        klien.get("/")
    c = [c for n, c in r if n == "tiket/daftar.html"][-1]
    assert [t.id_tiket for t in c["daftar"]] == ["TK-0001", "TK-0002"]
    assert c["total"] == 35000 + 69000
    assert c["judul_total"] == "Total pendapatan"
    kirim(klien, "/keluar")
    masuk(klien, "siti")
    with rekam(app) as r:
        halaman = teks(klien.get("/"))
    c = [c for n, c in r if n == "tiket/daftar.html"][-1]
    assert [t.id_tiket for t in c["daftar"]] == ["TK-0001"]
    assert c["total"] == 35000, "total harus dari daftar hasil saringan"
    assert c["judul_total"] == "Total pembelian Anda"
    assert "Total pembelian Anda" in halaman and "TK-0002" not in halaman


def uji_28_detail_milik_sendiri(tmp):
    klien, repo, _ = klien_baru(tmp)
    repo.tambah(tiket_milik(1, "siti"))
    repo.tambah(tiket_milik(2, "budi"))
    masuk(klien, "siti")
    assert klien.get("/tiket/TK-0001").status_code == 200
    orang_lain = klien.get("/tiket/TK-0002")
    tidak_ada = klien.get("/tiket/TK-9999")
    assert orang_lain.status_code == 404 and tidak_ada.status_code == 404
    assert teks(orang_lain) == teks(tidak_ada), "404 harus identik"
    kirim(klien, "/keluar")
    masuk(klien, "admin")
    assert klien.get("/tiket/TK-0002").status_code == 200


def uji_29_pemilik_dari_login(tmp):
    klien, repo, _ = klien_baru(tmp)
    masuk(klien, "budi")
    jawab = kirim(klien, "/tiket/baru", dict(DATA, pemilik="siti"))
    assert jawab.status_code == 302, jawab.status_code
    assert repo.cari_id("TK-0001").pemilik == "budi"


def uji_30_ubah_hanya_admin(tmp):
    klien, repo, _ = klien_baru(tmp)
    repo.tambah(tiket_milik(1, "siti"))
    masuk(klien, "siti")
    assert klien.get("/tiket/TK-0001/ubah").status_code == 403
    jawab = kirim(klien, "/tiket/TK-0001/ubah", {"kelas": "Bisnis"})
    assert jawab.status_code == 403
    assert repo.cari_id("TK-0001").kelas == "Ekonomi"
    kirim(klien, "/keluar")
    masuk(klien, "admin")
    assert klien.get("/tiket/TK-0001/ubah").status_code == 200
    jawab = kirim(klien, "/tiket/TK-0001/ubah", {"kelas": "Bisnis"})
    assert jawab.status_code == 302
    assert repo.cari_id("TK-0001").kelas == "Bisnis"


def uji_31_batalkan_menurut_hak(tmp):
    klien, repo, _ = klien_baru(tmp)
    for n, pemilik in enumerate(["siti", "budi", "budi"], start=1):
        repo.tambah(tiket_milik(n, pemilik))
    masuk(klien, "siti")
    assert kirim(klien, "/tiket/TK-0002/batalkan").status_code == 404
    assert len(repo.semua()) == 3, "tiket orang lain tidak boleh hilang"
    assert kirim(klien, "/tiket/TK-0001/batalkan").status_code == 302
    assert [t.id_tiket for t in repo.semua()] == ["TK-0002", "TK-0003"]
    kirim(klien, "/keluar")
    masuk(klien, "admin")
    assert kirim(klien, "/tiket/TK-0003/batalkan").status_code == 302
    assert [t.id_tiket for t in repo.semua()] == ["TK-0002"]


def uji_32_audit_hanya_berizin(tmp):
    klien, _, _ = klien_baru(tmp)
    assert klien.get("/audit").status_code == 302          # tamu
    masuk(klien, "siti")
    assert klien.get("/audit").status_code == 403           # pelanggan
    kirim(klien, "/keluar")
    masuk(klien, "admin")
    jawab = klien.get("/audit")
    assert jawab.status_code == 200 and "Jejak Audit" in teks(jawab)


def uji_33_aktor_audit_dari_login(tmp):
    klien, repo, _ = klien_baru(tmp)
    masuk(klien, "siti")
    kirim(klien, "/tiket/baru", DATA)
    kirim(klien, "/keluar")
    masuk(klien, "admin")
    kirim(klien, "/tiket/TK-0001/ubah", {"kelas": "Bisnis"})
    catatan = repo.audit.baca()
    tambah = [c for c in catatan if c["aksi"] == "TAMBAH"
              and c["entitas"] == "tiket"][-1]
    ubah = [c for c in catatan if c["aksi"] == "UBAH"][-1]
    assert tambah["aktor"] == "siti" and ubah["aktor"] == "admin"
    masuk_siti = [c for c in catatan if c["aksi"] == "MASUK"
                  and c["id"] == "siti"][-1]
    assert masuk_siti["aktor"] == "siti"
    assert repo.audit.verifikasi() == (True, None)


def uji_34_menu_menurut_peran(tmp):
    klien, _, _ = klien_baru(tmp)
    tamu = teks(klien.get("/masuk"))
    assert "Masuk" in tamu and "Daftar Akun" in tamu
    assert "Keluar" not in tamu and 'href="/audit"' not in tamu
    masuk(klien, "siti")
    siti = teks(klien.get("/"))
    assert "Keluar" in siti and "Siti Aminah" in siti
    assert "pelanggan" in siti and 'href="/audit"' not in siti
    assert 'href="/tiket/baru"' in siti
    kirim(klien, "/keluar")
    masuk(klien, "admin")
    admin = teks(klien.get("/"))
    assert 'href="/audit"' in admin and "admin" in admin
    assert "Masuk" not in admin.split("</nav>")[0]


def uji_35_autoescape_dan_tanpa_rahasia(tmp):
    klien, _, app = klien_baru(tmp)
    serangan = "<script>alert(1)</script>"
    data = {"username": "dewi", "nama": serangan, "sandi": SANDI,
            "ulang": SANDI}
    assert kirim(klien, "/daftar", data).status_code == 302
    masuk(klien, "dewi")
    halaman = teks(klien.get("/"))
    assert serangan not in halaman and "&lt;script&gt;" in halaman
    for url in ("/", "/masuk", "/daftar", "/tiket/baru"):
        isi = teks(klien.get(url))
        assert "scrypt:" not in isi and "pbkdf2:" not in isi, url
        assert SANDI not in isi and "hash_sandi" not in isi, url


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
