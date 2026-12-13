# uji_web.py
# Pengujian Katalog Buku v4 dengan test client Flask (tanpa server).
# Jalankan dari folder proyek: python uji_web.py

import logging
import traceback

from app import create_app
from domain.models import Buku
from repo.buku_repository import MemoriBukuRepository

# Meredam pesan log agar layar pengujian tetap bersih.
logging.getLogger().addHandler(logging.NullHandler())


def klien_baru():
    repo = MemoriBukuRepository()
    repo.tambah(Buku("B001", "Laskar Pelangi", "Andrea Hirata", 2005, 3))
    repo.tambah(Buku("B002", "Bumi Manusia", "Pramoedya A. Toer",
                     1980, 2))
    app = create_app(repo=repo)
    app.config["TESTING"] = True
    return app.test_client(), repo


def uji_01_daftar():
    klien, _ = klien_baru()
    jawab = klien.get("/")
    teks = jawab.get_data(as_text=True)
    assert jawab.status_code == 200
    assert "Laskar Pelangi" in teks and "Total stok: 5" in teks


def uji_02_cari():
    klien, _ = klien_baru()
    teks = klien.get("/?q=pram").get_data(as_text=True)
    assert "Bumi Manusia" in teks and "Laskar Pelangi" not in teks


def uji_03_tambah_lalu_redirect():
    klien, repo = klien_baru()
    data = {"kode": "b003", "judul": "Cantik Itu Luka",
            "penulis": "Eka Kurniawan", "tahun": "2002", "stok": "1"}
    jawab = klien.post("/buku/baru", data=data)
    assert jawab.status_code == 302           # Post/Redirect/Get
    assert repo.cari_kode("B003").judul == "Cantik Itu Luka"
    teks = klien.get("/").get_data(as_text=True)
    assert "B003 ditambahkan" in teks


def uji_04_tambah_tidak_sah():
    klien, repo = klien_baru()
    data = {"kode": "B009", "judul": "X", "penulis": "Y",
            "tahun": "1500"}
    jawab = klien.post("/buku/baru", data=data)
    assert jawab.status_code == 400
    assert len(repo.semua()) == 2
    assert "antara 1900 dan 2100" in jawab.get_data(as_text=True)


def uji_05_ubah_stok_dan_hapus():
    klien, repo = klien_baru()
    klien.post("/buku/B001/stok", data={"stok": "10"})
    assert repo.cari_kode("B001").stok == 10
    klien.post("/buku/B001/stok", data={"stok": "-1"})
    assert repo.cari_kode("B001").stok == 10
    assert klien.post("/buku/B001/hapus").status_code == 302
    assert [b.kode for b in repo.semua()] == ["B002"]
    assert klien.post("/buku/B001/hapus").status_code == 404
    assert klien.get("/buku/B002/hapus").status_code == 405


def uji_06_halaman_404():
    klien, _ = klien_baru()
    jawab = klien.get("/tidak-ada")
    assert jawab.status_code == 404
    assert "tidak ditemukan" in jawab.get_data(as_text=True)


if __name__ == "__main__":
    daftar = [f for n, f in sorted(globals().items())
              if n.startswith("uji_")]
    lulus = 0
    for uji in daftar:
        try:
            uji()
            print(f"LULUS  {uji.__name__}")
            lulus += 1
        except Exception as e:
            baris = traceback.extract_tb(e.__traceback__)[-1]
            print(f"GAGAL  {uji.__name__}: {type(e).__name__} "
                  f"{e} (baris {baris.lineno})")
    print(f"Hasil uji_web: {lulus}/{len(daftar)} lulus")
