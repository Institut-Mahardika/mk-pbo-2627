# nilai_kuliah/uji_praktikum.py
# Uji otomatis Praktikum Pertemuan 9. Jangan diubah.
# Jalankan: python uji_praktikum.py

import json
import tempfile
import traceback
from pathlib import Path

import main
from laporan import ekspor_transkrip
from models import MataKuliah, hitung_ipk
from penyimpanan import PenyimpananNilai


def contoh():
    return [
        MataKuliah("IF14", "Pemrograman Berorientasi Objek", 3, "A"),
        MataKuliah("IF13", "Jaringan Komputer", 3, "B"),
        MataKuliah("UM01", "Pancasila", 2, "AB"),
    ]


def uji_1_mutu(tmp):
    assert MataKuliah("X1", "Uji", 3, "b").mutu() == 9.0
    assert MataKuliah("X2", "Uji", 2, "BC").mutu() == 5.0


def uji_2_to_dict(tmp):
    d = MataKuliah("if14", " PBO ", 3, "a").to_dict()
    assert d == {"kode": "IF14", "nama": "PBO", "sks": 3,
                 "nilai_huruf": "A"}, d
    json.dumps(d)


def uji_3_from_dict(tmp):
    mk = MataKuliah.from_dict({"kode": "IF13", "nama": "Jarkom",
                               "sks": 3, "nilai_huruf": "C"})
    assert isinstance(mk, MataKuliah) and mk.nilai_huruf == "C"
    assert mk.to_dict()["nama"] == "Jarkom"


def uji_4_ipk(tmp):
    assert hitung_ipk([]) == 0.0
    assert hitung_ipk(contoh()) == 3.5, hitung_ipk(contoh())


def uji_5_muat(tmp):
    assert PenyimpananNilai(tmp / "tidak_ada.json").muat() == []
    rusak = tmp / "rusak.json"
    rusak.write_text("[{", encoding="utf-8")
    assert PenyimpananNilai(rusak).muat() == []


def uji_6_simpan_muat(tmp):
    gudang = PenyimpananNilai(tmp / "sub" / "nilai.json")
    gudang.simpan(contoh())
    teks = (tmp / "sub" / "nilai.json").read_text(encoding="utf-8")
    assert '"nilai_huruf"' in teks and "\n  " in teks
    hasil = [mk.to_dict() for mk in gudang.muat()]
    assert hasil == [mk.to_dict() for mk in contoh()]


def uji_7_transkrip(tmp):
    lokasi = ekspor_transkrip(contoh(), tmp / "t.txt", "Ani", "123")
    teks = Path(lokasi).read_text(encoding="utf-8")
    for kata in ["TRANSKRIP NILAI SEMENTARA", "Ani", "123",
                 "Jaringan Komputer", "Total SKS: 8", "IPK: 3.50"]:
        assert kata in teks, f"tidak ditemukan: {kata}"


def uji_8_identitas(tmp):
    assert "ISI" not in main.NAMA and "ISI" not in main.NIM, \
        "isi NAMA dan NIM di main.py"


if __name__ == "__main__":
    daftar_uji = [f for n, f in sorted(globals().items())
                  if n.startswith("uji_")]
    lulus = 0
    with tempfile.TemporaryDirectory() as folder:
        for uji in daftar_uji:
            try:
                uji(Path(folder))
                print(f"LULUS  {uji.__name__}")
                lulus += 1
            except Exception as e:
                baris = traceback.extract_tb(e.__traceback__)[-1]
                print(f"GAGAL  {uji.__name__}: {type(e).__name__} "
                      f"{e} (baris {baris.lineno})")
    print(f"Skor uji otomatis: {lulus}/{len(daftar_uji)}")
