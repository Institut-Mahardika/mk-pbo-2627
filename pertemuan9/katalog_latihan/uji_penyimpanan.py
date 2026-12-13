# katalog_buku/uji_penyimpanan.py
# Uji otomatis: data yang disimpan harus sama saat dimuat ulang.

import tempfile
from pathlib import Path

from models import Buku
from penyimpanan import PenyimpananJSON


def uji_round_trip(folder):
    gudang = PenyimpananJSON(Path(folder) / "uji.json")
    awal = [Buku("U01", "Buku Uji", "Penulis A", 2020, 4),
            Buku("U02", "Kopi dan Kode", "Penulis B", 2021, 0)]
    gudang.simpan(awal)
    dimuat = gudang.muat()
    assert [b.to_dict() for b in dimuat] == [b.to_dict() for b in awal]
    print("LULUS uji_round_trip")


def uji_file_belum_ada(folder):
    gudang = PenyimpananJSON(Path(folder) / "tidak_ada.json")
    assert gudang.muat() == []
    print("LULUS uji_file_belum_ada")


def uji_file_rusak(folder):
    lokasi = Path(folder) / "rusak.json"
    lokasi.write_text('[{"kode": ', encoding="utf-8")
    assert PenyimpananJSON(lokasi).muat() == []
    assert lokasi.with_suffix(".rusak").exists()
    print("LULUS uji_file_rusak")


def uji_data_tidak_lengkap(folder):
    lokasi = Path(folder) / "campur.json"
    lokasi.write_text('[{"kode": "A1", "judul": "Sah", "penulis": "X",'
                      ' "tahun": 2020}, {"kode": "A2"}]',
                      encoding="utf-8")
    hasil = PenyimpananJSON(lokasi).muat()
    assert len(hasil) == 1 and hasil[0].stok == 1
    print("LULUS uji_data_tidak_lengkap")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        uji_round_trip(folder)
        uji_file_belum_ada(folder)
        uji_file_rusak(folder)
        uji_data_tidak_lengkap(folder)
    print("Semua uji lulus.")
