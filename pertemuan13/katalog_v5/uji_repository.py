# uji_repository.py
# Satu set uji dijalankan pada KEDUA implementasi repository.
# Manfaat abstraksi: penguji tidak peduli di mana data disimpan.

import logging
import tempfile
from pathlib import Path

from domain.models import Buku
from repo.buku_repository import (BukuTidakDitemukanError,
                                  JsonBukuRepository,
                                  MemoriBukuRepository)


# Meredam pesan log agar layar pengujian tetap bersih.
logging.getLogger().addHandler(logging.NullHandler())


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


def uji_persistence_json(folder):
    lokasi = Path(folder) / "persist.json"
    isi(JsonBukuRepository(lokasi))
    ulang = JsonBukuRepository(lokasi)   # seolah program dibuka lagi
    assert [b.to_dict() for b in ulang.semua()] == \
        [b.to_dict() for b in contoh()]
    ulang.hapus("B001")
    assert len(JsonBukuRepository(lokasi).semua()) == 2


def uji_file_rusak(folder):
    lokasi = Path(folder) / "rusak.json"
    lokasi.write_text("[{", encoding="utf-8")
    repo = JsonBukuRepository(lokasi)
    assert repo.semua() == [] and len(repo.peringatan) == 1
    assert lokasi.with_suffix(".rusak").exists()


UJI_UMUM = [uji_tambah_dan_semua, uji_kode_ganda_ditolak, uji_cari_kode,
            uji_cari_kata, uji_ubah_stok, uji_hapus]

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        urut = iter(range(1000))

        def repo_json():
            nama_file = f"u{next(urut)}.json"
            return JsonBukuRepository(Path(folder) / nama_file)

        for nama, buat in [("Memori", MemoriBukuRepository),
                           ("JSON", repo_json)]:
            for uji in UJI_UMUM:
                uji(buat())
                print(f"LULUS [{nama:<6}] {uji.__name__}")
        uji_persistence_json(folder)
        print("LULUS [JSON  ] uji_persistence_json")
        uji_file_rusak(folder)
        print("LULUS [JSON  ] uji_file_rusak")
    print("Semua uji lulus.")
