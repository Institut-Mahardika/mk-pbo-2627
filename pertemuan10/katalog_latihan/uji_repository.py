# katalog_v2/uji_repository.py
# Satu set uji dijalankan pada KEDUA implementasi repository.
# Manfaat abstraksi: penguji tidak peduli di mana data disimpan.

import tempfile
from pathlib import Path

from models import Buku
from repository import (BukuTidakDitemukanError, CsvBukuRepository,
                        JsonBukuRepository, MemoriBukuRepository)


def contoh():
    return [Buku("B001", "Laskar Pelangi", "Andrea Hirata", 2005, 3),
            Buku("B002", "Bumi Manusia", "Pramoedya A. Toer", 1980, 2),
            Buku("B003", "Cantik Itu Luka", "Eka Kurniawan", 2002, 1)]


def isi(repo):
    for buku in contoh():
        repo.tambah(buku)
    return repo


def uji_tambah_dan_semua(repo):
    isi(repo)
    assert [b.kode for b in repo.semua()] == ["B001", "B002", "B003"]
    assert repo.total_stok() == 6


def uji_kode_ganda_ditolak(repo):
    isi(repo)
    try:
        repo.tambah(Buku("b001", "Duplikat", "X", 2020))
    except ValueError:
        return
    raise AssertionError("kode ganda seharusnya ditolak")


def uji_cari_kode(repo):
    isi(repo)
    assert repo.cari_kode(" b002 ").judul == "Bumi Manusia"
    try:
        repo.cari_kode("B999")
    except BukuTidakDitemukanError:
        return
    raise AssertionError("seharusnya BukuTidakDitemukanError")


def uji_cari_kata(repo):
    isi(repo)
    assert [b.kode for b in repo.cari("pram")] == ["B002"]
    assert repo.cari("tidak ada") == []


def uji_ubah_stok(repo):
    isi(repo)
    assert repo.ubah_stok("B001", 10).stok == 10
    try:
        repo.ubah_stok("B001", -1)
    except ValueError:
        assert repo.cari_kode("B001").stok == 10
        return
    raise AssertionError("stok negatif seharusnya ditolak")


def uji_hapus(repo):
    isi(repo)
    assert repo.hapus("B002").kode == "B002"
    assert [b.kode for b in repo.semua()] == ["B001", "B003"]


def uji_cari_tahun(repo):
    isi(repo)
    assert [b.kode for b in repo.cari_tahun(2000, 2010)] == ["B001", "B003"]
    assert repo.cari_tahun(1900, 1950) == []


def uji_ubah_judul_penulis(repo):
    isi(repo)
    buku = repo.ubah("b001", judul="Laskar Pelangi (Edisi Baru)")
    assert buku.judul == "Laskar Pelangi (Edisi Baru)"
    assert buku.penulis == "Andrea Hirata"
    for salah in ({"judul": "  "}, {"judul": "Baru", "penulis": ""}):
        try:
            repo.ubah("B001", **salah)
        except ValueError:
            assert repo.cari_kode("B001").judul == \
                "Laskar Pelangi (Edisi Baru)"       # tidak berubah
            continue
        raise AssertionError("nilai kosong seharusnya ditolak")


def uji_terbanyak(repo):
    assert repo.terbanyak() is None
    isi(repo)
    assert repo.terbanyak().kode == "B001"


def uji_persistence_json(folder):
    lokasi = Path(folder) / "persist.json"
    isi(JsonBukuRepository(lokasi))
    ulang = JsonBukuRepository(lokasi)   # seolah program dibuka lagi
    assert [b.to_dict() for b in ulang.semua()] == \
        [b.to_dict() for b in contoh()]
    ulang.hapus("B001")
    assert len(JsonBukuRepository(lokasi).semua()) == 2


def uji_persistence_csv(folder):
    lokasi = Path(folder) / "persist.csv"
    isi(CsvBukuRepository(lokasi))
    ulang = CsvBukuRepository(lokasi)
    assert [b.to_dict() for b in ulang.semua()] == \
        [b.to_dict() for b in contoh()]
    ulang.ubah("B002", judul="Bumi, Manusia")  # judul berkoma aman
    assert CsvBukuRepository(lokasi).cari_kode("B002").judul == \
        "Bumi, Manusia"


def uji_file_rusak(folder):
    lokasi = Path(folder) / "rusak.json"
    lokasi.write_text("[{", encoding="utf-8")
    repo = JsonBukuRepository(lokasi)
    assert repo.semua() == [] and len(repo.peringatan) == 1
    assert lokasi.with_suffix(".rusak").exists()


UJI_UMUM = [uji_tambah_dan_semua, uji_kode_ganda_ditolak, uji_cari_kode,
            uji_cari_kata, uji_ubah_stok, uji_hapus, uji_cari_tahun,
            uji_ubah_judul_penulis, uji_terbanyak]

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        urut = iter(range(1000))

        def repo_json():
            nama_file = f"u{next(urut)}.json"
            return JsonBukuRepository(Path(folder) / nama_file)

        def repo_csv():
            nama_file = f"u{next(urut)}.csv"
            return CsvBukuRepository(Path(folder) / nama_file)

        for nama, buat in [("Memori", MemoriBukuRepository),
                           ("JSON", repo_json), ("CSV", repo_csv)]:
            for uji in UJI_UMUM:
                uji(buat())
                print(f"LULUS [{nama:<6}] {uji.__name__}")
        uji_persistence_json(folder)
        print("LULUS [JSON  ] uji_persistence_json")
        uji_persistence_csv(folder)
        print("LULUS [CSV   ] uji_persistence_csv")
        uji_file_rusak(folder)
        print("LULUS [JSON  ] uji_file_rusak")
    print("Semua uji lulus.")
