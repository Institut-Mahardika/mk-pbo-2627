# uji_crud.py
# Pengujian otomatis Tugas 3: minimal satu uji assert untuk setiap
# operasi CRUD, memakai folder sementara agar data.json asli aman.
# Jalankan dari folder proyek: python uji_crud.py

import logging
import tempfile
import traceback
from pathlib import Path

from models import Tiket
from repository.tiket_repository import (TiketRepository,
                                         TiketTidakDitemukanError)

# Pesan log pada pengujian ini sengaja diredam agar layar tetap bersih.
logging.getLogger().addHandler(logging.NullHandler())


def repo_baru(folder):
    """Repository kosong yang menulis ke folder sementara."""
    return TiketRepository(Path(folder) / "uji.json")


def pesan(repo, nama="Siti Aminah", kelas="Eksekutif"):
    """Pesan satu tiket Cirebon - Jakarta Gambir (220 km)."""
    return repo.tambah(Tiket(repo.id_berikutnya(), nama,
                             "Cirebon - Jakarta Gambir", 220,
                             "2026-12-20", kelas))


def uji_create(folder):
    repo = repo_baru(folder)
    tiket = pesan(repo)
    assert tiket.id_tiket == "TK-0001", tiket.id_tiket
    assert tiket.harga == 162000, tiket.harga
    assert len(repo.semua()) == 1
    ulang = repo_baru(folder)             # seolah program dibuka lagi
    assert len(ulang.semua()) == 1, "data tidak tersimpan"
    assert ulang.cari_id("TK-0001").harga == 162000


def uji_read(folder):
    repo = repo_baru(folder)
    pesan(repo)
    pesan(repo, "Budi Santoso", "Ekonomi")
    assert repo.cari_id("  tk-0002 ").nama_penumpang == "Budi Santoso"
    try:
        repo.cari_id("TK-9999")
    except TiketTidakDitemukanError:
        pass
    else:
        raise AssertionError("ID tidak ada seharusnya error")
    assert [t.id_tiket for t in repo.cari_nama("SANT")] == ["TK-0002"]
    assert repo.cari_nama("tidak ada") == []


def uji_update(folder):
    repo = repo_baru(folder)
    pesan(repo)
    ubah = repo.ubah("TK-0001", kelas="Bisnis")
    assert ubah.kelas == "Bisnis" and ubah.harga == 103000, ubah.harga
    simpan = repo_baru(folder).cari_id("TK-0001")
    assert simpan.kelas == "Bisnis" and simpan.harga == 103000
    try:
        repo.ubah("TK-0001", tanggal="besok")
    except ValueError:
        pass
    else:
        raise AssertionError("tanggal tidak sah seharusnya ditolak")
    assert repo.cari_id("TK-0001").tanggal == "2026-12-20"
    assert repo_baru(folder).cari_id("TK-0001").tanggal == "2026-12-20"


def uji_delete(folder):
    repo = repo_baru(folder)
    pesan(repo)
    pesan(repo, "Budi Santoso", "Ekonomi")
    dihapus = repo.hapus("TK-0001")
    assert dihapus.id_tiket == "TK-0001"
    assert [t.id_tiket for t in repo.semua()] == ["TK-0002"]
    assert [t.id_tiket for t in repo_baru(folder).semua()] == ["TK-0002"]
    assert repo.id_berikutnya() == "TK-0003", "ID dipakai ulang"
    try:
        repo.hapus("TK-0001")
    except TiketTidakDitemukanError:
        pass
    else:
        raise AssertionError("hapus ulang seharusnya error")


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
    print(f"Hasil uji_crud: {lulus}/{len(daftar)} lulus")
