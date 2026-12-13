# uji_web.py
# Pengujian otomatis Tugas 4 tahap web: memakai test client Flask,
# sehingga tidak perlu menjalankan server dan data.json asli aman.
# Jalankan dari folder proyek: python uji_web.py

import logging
import tempfile
import traceback
from pathlib import Path

from app import create_app
from repo.tiket_repository import TiketRepository

# Pesan log pada pengujian ini sengaja diredam agar layar tetap bersih.
logging.getLogger().addHandler(logging.NullHandler())

DATA_PESAN = {"nama": "Siti Aminah", "rute": "R1",
              "tanggal": "2026-12-20", "kelas": "Eksekutif"}


def klien_baru(folder):
    """Aplikasi dengan repository kosong di folder sementara."""
    repo = TiketRepository(Path(folder) / "uji.json")
    app = create_app(repo=repo)
    app.config["TESTING"] = True
    return app.test_client(), repo


def uji_01_halaman_awal_kosong(folder):
    klien, _ = klien_baru(folder)
    jawab = klien.get("/")
    assert jawab.status_code == 200, jawab.status_code
    assert "Belum ada tiket" in jawab.get_data(as_text=True)


def uji_02_url_tidak_dikenal(folder):
    klien, _ = klien_baru(folder)
    jawab = klien.get("/halaman-yang-tidak-ada")
    assert jawab.status_code == 404, jawab.status_code
    assert "tidak ditemukan" in jawab.get_data(as_text=True)


def uji_03_pesan_lalu_lihat(folder):
    klien, _ = klien_baru(folder)
    jawab = klien.post("/tiket/baru", data=DATA_PESAN,
                       follow_redirects=True)
    teks = jawab.get_data(as_text=True)
    assert jawab.status_code == 200, jawab.status_code
    assert "TK-0001" in teks and "Rp162.000" in teks
    assert "Siti Aminah" in klien.get("/").get_data(as_text=True)


def uji_04_batalkan(folder):
    klien, repo = klien_baru(folder)
    klien.post("/tiket/baru", data=DATA_PESAN)
    assert len(repo.semua()) == 1
    jawab = klien.post("/tiket/TK-0001/batalkan")
    assert jawab.status_code == 302, jawab.status_code
    assert repo.semua() == []
    assert klien.post("/tiket/TK-0001/batalkan").status_code == 404
    assert klien.get("/tiket/TK-0001/batalkan").status_code == 405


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
    print(f"Hasil uji_web: {lulus}/{len(daftar)} lulus")
