# cek_crud.py
# Pemeriksa otomatis Tugas 3 tahap CRUD: 14 uji sesuai Tabel 11 modul.
# Catatan: berkas ini disusun ulang dari daftar uji pada modul karena
# berkas resmi (Kode Praktik Pertemuan 10) tidak disertakan.
# Jalankan dari dalam folder proyek: python cek_crud.py

import builtins
import contextlib
import io
import json
import logging
import re
import tempfile
import traceback
from pathlib import Path

import main
from models import RUTE, Tiket
from repository.tiket_repository import (TiketRepository,
                                         TiketTidakDitemukanError)

logging.getLogger().addHandler(logging.NullHandler())  # layar bersih

AKAR = Path(__file__).parent
RUTE_JKT = RUTE["R1"]
RUTE_PWT = RUTE["R3"]


def tiket(nomor, nama="Siti Aminah", rute=RUTE_JKT,
          tanggal="2026-12-20", kelas="Ekonomi"):
    return Tiket(f"TK-{nomor:04d}", nama, rute[0], rute[1], tanggal,
                 kelas)


def repo_baru(tmp, nama="data.json"):
    return TiketRepository(tmp / nama)


def baca(tmp, nama="data.json"):
    return json.loads((tmp / nama).read_text(encoding="utf-8"))


def uji_1_file_belum_ada(tmp):
    repo = repo_baru(tmp)
    assert repo.semua() == [] and repo.id_berikutnya() == "TK-0001"


def uji_2_tambah_tersimpan(tmp):
    repo = repo_baru(tmp)
    repo.tambah(tiket(1))
    repo.tambah(tiket(2, "Budi"))
    isi = baca(tmp)
    assert isi["id_terakhir"] == 2 and len(isi["tiket"]) == 2, isi
    assert isi["tiket"][0]["id"] == "TK-0001"


def uji_3_muat_ulang(tmp):
    repo = repo_baru(tmp)
    repo.tambah(tiket(1))
    repo.tambah(tiket(2, "Budi", RUTE_PWT, "2026-12-21", "Bisnis"))
    ulang = repo_baru(tmp)
    assert [t.to_dict() for t in ulang.semua()] == \
        [t.to_dict() for t in repo.semua()]
    assert ulang.id_berikutnya() == "TK-0003"


def uji_4_id_tidak_dipakai_ulang(tmp):
    repo = repo_baru(tmp)
    repo.tambah(tiket(1))
    repo.tambah(tiket(2, "Budi"))
    repo.hapus("TK-0002")
    assert repo.id_berikutnya() == "TK-0003"
    assert repo_baru(tmp).id_berikutnya() == "TK-0003"


def uji_5_id_ganda(tmp):
    repo = repo_baru(tmp)
    repo.tambah(tiket(1))
    try:
        repo.tambah(tiket(1, "Lain"))
    except ValueError:
        assert len(repo.semua()) == 1
        return
    raise AssertionError("ID ganda seharusnya ditolak")


def uji_6_cari_id(tmp):
    repo = repo_baru(tmp)
    repo.tambah(tiket(1))
    assert repo.cari_id("  tk-0001 ").nama_penumpang == "Siti Aminah"
    try:
        repo.cari_id("TK-9999")
    except TiketTidakDitemukanError:
        return
    raise AssertionError("seharusnya TiketTidakDitemukanError")


def uji_7_cari_nama(tmp):
    repo = repo_baru(tmp)
    repo.tambah(tiket(1, "Siti Aminah"))
    repo.tambah(tiket(2, "Budi Santoso"))
    assert [t.id_tiket for t in repo.cari_nama("AMIN")] == ["TK-0001"]
    assert repo.cari_nama("zzz") == []


def uji_8_ubah(tmp):
    repo = repo_baru(tmp)
    repo.tambah(tiket(1))                       # Ekonomi 220 km = 55.000
    baru = repo.ubah("TK-0001", tanggal="2026-12-25", kelas="Eksekutif")
    assert baru.tanggal == "2026-12-25" and baru.harga == 162000
    simpan = baca(tmp)["tiket"][0]
    assert simpan["kelas"] == "Eksekutif" and simpan["harga"] == 162000


def uji_9_ubah_tidak_sah(tmp):
    repo = repo_baru(tmp)
    repo.tambah(tiket(1))
    sebelum = repo.cari_id("TK-0001").to_dict()
    for salah in ({"tanggal": "25-12-2026"}, {"kelas": "Premium"},
                  {"tanggal": "2026-12-30", "kelas": "Premium"}):
        try:
            repo.ubah("TK-0001", **salah)
        except ValueError:
            assert repo.cari_id("TK-0001").to_dict() == sebelum
            assert baca(tmp)["tiket"][0] == sebelum
            continue
        raise AssertionError(f"{salah} seharusnya ditolak")


def uji_10_hapus(tmp):
    repo = repo_baru(tmp)
    repo.tambah(tiket(1))
    assert repo.hapus("tk-0001").id_tiket == "TK-0001"
    assert baca(tmp)["tiket"] == []
    try:
        repo.hapus("TK-0001")
    except TiketTidakDitemukanError:
        return
    raise AssertionError("hapus ID tidak ada seharusnya error")


def uji_11_total_pendapatan(tmp):
    repo = repo_baru(tmp)
    assert repo.total_pendapatan() == 0
    repo.tambah(tiket(1))                       # 55.000
    repo.tambah(tiket(2, "Budi", RUTE_PWT))     # 35.000
    assert repo.total_pendapatan() == 90000


def uji_12_file_rusak_dan_data_tidak_sah(tmp):
    rusak = tmp / "rusak.json"
    rusak.write_text('{"id_terakhir": 1, "tiket": [', encoding="utf-8")
    repo = TiketRepository(rusak)
    assert repo.semua() == [] and len(repo.peringatan) == 1
    assert rusak.with_suffix(".rusak").exists()
    campur = tmp / "campur.json"
    baik = tiket(1).to_dict()
    jelek = dict(baik, id="TK-0002", tanggal="besok")
    campur.write_text(json.dumps(
        {"id_terakhir": 2, "tiket": [baik, jelek, {"id": "TK-0003"}]}),
        encoding="utf-8")
    repo = TiketRepository(campur)
    assert [t.id_tiket for t in repo.semua()] == ["TK-0001"]
    assert len(repo.peringatan) == 2, repo.peringatan


def uji_13_pola_repository(tmp):
    kode_main = (AKAR / "main.py").read_text(encoding="utf-8")
    kode_main = re.sub(r"#.*", "", kode_main)
    kode_main = re.sub(r'""".*?"""', "", kode_main, flags=re.S)
    assert not re.search(r"import json|\bjson\.", kode_main), \
        "main.py memakai modul json"
    assert "open(" not in kode_main, "main.py memakai open("
    kode_repo = (AKAR / "repository" / "tiket_repository.py") \
        .read_text(encoding="utf-8")
    kode_repo = re.sub(r"#.*", "", kode_repo)
    assert "print(" not in kode_repo and "input(" not in kode_repo, \
        "repository mencetak atau meminta input"


def uji_14_alur_menu(tmp):
    masukan = iter([
        "1", "ani", "R1", "2026-12-20", "Ekonomi",       # pesan
        "1", "budi", "R3", "2026-12-21", "Bisnis",       # pesan
        "2",                                             # lihat
        "3", "budi",                                     # cari nama
        "4", "TK-0001", "2026-12-25", "Eksekutif",       # ubah
        "4", "TK-0001", "25-12-2026", "",                # ubah gagal
        "5", "TK-0002", "n",                             # batal: tidak
        "5", "TK-0002", "y",                             # batal: ya
        "5", "TK-9999",                                  # ID tidak ada
        "0"])

    def palsu(_=""):
        try:
            return next(masukan)
        except StopIteration:
            raise AssertionError("program meminta input lebih banyak")

    asli = builtins.input
    builtins.input = palsu
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            main.main(repo_baru(tmp))
    finally:
        builtins.input = asli
    sisa = list(masukan)
    assert not sisa, f"masih ada input tersisa: {sisa}"
    isi = baca(tmp)
    assert isi["id_terakhir"] == 2, isi
    assert [t["id"] for t in isi["tiket"]] == ["TK-0001"], isi
    assert isi["tiket"][0]["kelas"] == "Eksekutif"
    assert isi["tiket"][0]["harga"] == 162000


if __name__ == "__main__":
    daftar = [f for n, f in sorted(globals().items(),
                                   key=lambda x: int(x[0].split("_")[1])
                                   if x[0].startswith("uji_") else 0)
              if n.startswith("uji_")]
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
