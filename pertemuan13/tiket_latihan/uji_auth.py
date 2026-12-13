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
from layanan.auth import AkunTerkunci, GalatAutentikasi, LayananAuth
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


class Jam:
    """Jam buatan: dapat dimajukan tanpa menunggu lima menit sungguhan."""

    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


def uji_05_petugas_ubah_tiket_tanpa_audit(folder):     # Latihan 1
    _, repo = klien_baru(folder)
    pengguna = PenggunaRepository(Path(folder) / "pengguna.json")
    LayananAuth(pengguna, repo.audit).daftar(
        "rudi", "Rudi Petugas", SANDI, peran="petugas")
    repo.tambah(Tiket("TK-0001", "Budi", "Cirebon - Purwokerto", 135,
                      "2026-12-21", "Ekonomi", pemilik="budi"))
    app = create_app(repo=repo, pengguna_repo=pengguna)
    app.config["TESTING"] = True
    klien = app.test_client()
    masuk(klien, "rudi")
    assert klien.get("/tiket/TK-0001/ubah").status_code == 200
    jawab = klien.post("/tiket/TK-0001/ubah", data={
        "csrf_token": token(klien), "kelas": "Bisnis"})
    assert jawab.status_code == 302 and repo.cari_id("TK-0001").harga == 69000
    assert klien.get("/audit").status_code == 403


def uji_06_ganti_sandi(folder):                        # Latihan 2
    klien, repo = klien_baru(folder)
    masuk(klien, "siti")
    klien.get("/akun/sandi")
    salah = klien.post("/akun/sandi", data={
        "csrf_token": token(klien), "sandi_lama": "bukan-sandi-saya",
        "sandi_baru": "sandi-baru-yang-panjang",
        "ulang": "sandi-baru-yang-panjang"})
    assert salah.status_code == 400
    ok = klien.post("/akun/sandi", data={
        "csrf_token": token(klien), "sandi_lama": SANDI,
        "sandi_baru": "sandi-baru-yang-panjang",
        "ulang": "sandi-baru-yang-panjang"})
    assert ok.status_code == 302 and "/masuk" in ok.headers["Location"]
    with klien.session_transaction() as sesi:
        assert "uid" not in sesi, "session harus dikosongkan"
    assert masuk(klien, "siti", SANDI).status_code == 401
    assert masuk(klien, "siti", "sandi-baru-yang-panjang").status_code == 302
    aksi = [c["aksi"] for c in repo.audit.baca()]
    assert "GANTI_SANDI" in aksi


def uji_07_filter_audit_gagal(folder):                 # Latihan 3
    klien, repo = klien_baru(folder)
    masuk(klien, "siti", "sandi-salah-sekali")
    masuk(klien, "admin")
    semua = klien.get("/audit").get_data(as_text=True)
    gagal = klien.get("/audit?status=GAGAL").get_data(as_text=True)
    assert "BERHASIL" in semua and "GAGAL" in semua
    assert "GAGAL" in gagal and "BERHASIL" not in gagal.split("</nav>")[1]
    assert {c["status"] for c in repo.audit.saring("GAGAL")} == {"GAGAL"}


def uji_08_penguncian_per_alamat(folder):              # Latihan 4
    jam = Jam()
    audit = JejakAudit(Path(folder) / "a.jsonl", aktor="uji")
    pengguna = PenggunaRepository(Path(folder) / "p.json")
    layanan = LayananAuth(pengguna, audit, jam)
    layanan.daftar("siti", "Siti", SANDI)
    for _ in range(layanan.BATAS_GAGAL):
        try:
            layanan.masuk("siti", "salah-terus-menerus", alamat="10.0.0.9")
        except GalatAutentikasi:
            pass
    try:
        layanan.masuk("siti", SANDI, alamat="10.0.0.9")
    except AkunTerkunci:
        pass
    else:
        raise AssertionError("alamat penebak seharusnya terkunci")
    assert layanan.masuk("siti", SANDI, alamat="10.0.0.5").username == "siti"


def uji_09_profil(folder):                             # Latihan 5
    klien, _ = klien_baru(folder)
    masuk(klien, "siti")
    jawab = klien.get("/saya")
    halaman = jawab.get_data(as_text=True)
    assert jawab.status_code == 200
    assert "Siti Aminah" in halaman and "pelanggan" in halaman
    assert "tiket.pesan" in halaman and "audit.lihat" not in halaman


def uji_10_penguncian_dengan_jam_buatan(folder):       # Latihan 6
    jam = Jam()
    audit = JejakAudit(Path(folder) / "a.jsonl", aktor="uji")
    pengguna = PenggunaRepository(Path(folder) / "p.json")
    layanan = LayananAuth(pengguna, audit, jam)       # jam disuntikkan
    layanan.daftar("siti", "Siti", SANDI)
    for _ in range(layanan.BATAS_GAGAL):
        try:
            layanan.masuk("siti", "salah-terus-menerus")
        except GalatAutentikasi:
            pass
    try:
        layanan.masuk("siti", SANDI)
    except AkunTerkunci:
        pass
    else:
        raise AssertionError("akun seharusnya terkunci")
    jam.t += layanan.DURASI_KUNCI + 1                 # tanpa menunggu
    assert layanan.masuk("siti", SANDI).username == "siti"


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
