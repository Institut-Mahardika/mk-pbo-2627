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


def isi(klien, jumlah):
    """Pesan sejumlah tiket Ekonomi/Bisnis bergantian."""
    for n in range(jumlah):
        data = dict(DATA_PESAN, nama=f"Penumpang {n + 1}",
                    kelas="Bisnis" if n % 2 else "Ekonomi")
        klien.post("/tiket/baru", data=data)


def uji_05_konfirmasi_batal(folder):                  # Latihan 1
    klien, repo = klien_baru(folder)
    klien.post("/tiket/baru", data=DATA_PESAN)
    jawab = klien.get("/tiket/TK-0001/konfirmasi-batal")
    teks = jawab.get_data(as_text=True)
    assert jawab.status_code == 200 and "Siti Aminah" in teks
    assert "Ya, batalkan" in teks
    assert len(repo.semua()) == 1, "GET tidak boleh menghapus"
    assert klien.get("/tiket/TK-9999/konfirmasi-batal").status_code == 404


def uji_06_filter_kelas(folder):                      # Latihan 2
    klien, repo = klien_baru(folder)
    isi(klien, 4)
    assert [t.kelas for t in repo.cari(kelas="Bisnis")] == ["Bisnis"] * 2
    assert len(repo.cari("penumpang 1", "Ekonomi")) == 1
    teks = klien.get("/?kelas=Bisnis").get_data(as_text=True)
    assert "Penumpang 2" in teks and "Penumpang 1" not in teks


def uji_07_api_json(folder):                          # Latihan 3
    klien, _ = klien_baru(folder)
    klien.post("/tiket/baru", data=DATA_PESAN)
    jawab = klien.get("/api/tiket")
    assert jawab.status_code == 200
    assert jawab.mimetype == "application/json"
    data = jawab.get_json()
    assert data[0]["id"] == "TK-0001" and data[0]["harga"] == 162000


def uji_08_filter_tanggal_indonesia(folder):          # Latihan 4
    from utils.format_tanggal import tanggal_indonesia
    assert tanggal_indonesia("2026-12-20") == "20 Desember 2026"
    assert tanggal_indonesia("2026-01-05") == "5 Januari 2026"
    klien, _ = klien_baru(folder)
    klien.post("/tiket/baru", data=DATA_PESAN)
    assert "20 Desember 2026" in klien.get("/").get_data(as_text=True)
    assert "20 Desember 2026" in klien.get(
        "/tiket/TK-0001").get_data(as_text=True)


def uji_09_halaman_405(folder):                       # Latihan 5
    klien, _ = klien_baru(folder)
    klien.post("/tiket/baru", data=DATA_PESAN)
    jawab = klien.get("/tiket/TK-0001/batalkan")
    assert jawab.status_code == 405
    assert "Metode tidak diizinkan" in jawab.get_data(as_text=True)


def uji_10_pagination(folder):                        # Latihan 6
    klien, repo = klien_baru(folder)
    isi(klien, 12)
    assert len(repo.semua()) == 12
    hal1 = klien.get("/").get_data(as_text=True)
    hal3 = klien.get("/?hal=3").get_data(as_text=True)
    assert hal1.count("<tr") == 6, "lima tiket + baris judul"
    assert "Halaman 1 dari 3" in hal1 and "Penumpang 6" not in hal1
    assert hal3.count("<tr") == 3 and "Penumpang 12" in hal3
    assert "Halaman 3 dari 3" in klien.get("/?hal=99").get_data(as_text=True)
    assert "Halaman 1 dari 3" in klien.get("/?hal=abc").get_data(as_text=True)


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
