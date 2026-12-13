# katalog_v3/uji_log.py
# Pengujian logging dan audit trail Katalog v3 tanpa pustaka tambahan.
# Jalankan: python uji_log.py

import contextlib
import json
import logging
import tempfile
from pathlib import Path

from audit import AuditKosong, JejakAudit
from konfigurasi_log import FilterDataPribadi, siapkan_logging
from models import Buku
from repository import BukuTidakDitemukanError, JsonBukuRepository

JAM = "2026-11-24T08:00:00+07:00"


class PenampungLog(logging.Handler):
    """Handler yang menyimpan LogRecord, bukan menulisnya ke file."""

    def __init__(self):
        super().__init__(level=logging.DEBUG)
        self.rekaman = []

    def emit(self, record):
        self.rekaman.append(record)

    def ada(self, level, potongan):
        return any(r.levelname == level and potongan in r.getMessage()
                   for r in self.rekaman)


@contextlib.contextmanager
def tangkap_dengan(penampung):
    akar = logging.getLogger()
    level_lama = akar.level
    akar.addHandler(penampung)
    akar.setLevel(logging.DEBUG)
    try:
        yield penampung
    finally:
        akar.removeHandler(penampung)
        akar.setLevel(level_lama)


@contextlib.contextmanager
def tangkap():
    penampung = PenampungLog()
    akar = logging.getLogger()
    level_lama = akar.level
    akar.addHandler(penampung)
    akar.setLevel(logging.DEBUG)
    try:
        yield penampung
    finally:
        akar.removeHandler(penampung)
        akar.setLevel(level_lama)

def siapkan(folder):
    """Repository JSON dengan audit berjam tetap di folder sementara."""
    audit = JejakAudit(Path(folder) / "audit.jsonl", aktor="rina",
                       waktu=lambda: JAM)
    return JsonBukuRepository(Path(folder) / "k.json", audit), audit


def buku(kode="B001", stok=3):
    return Buku(kode, "Laskar Pelangi", "Andrea Hirata", 2005, stok)


def uji_tambah_tercatat(folder):
    repo, audit = siapkan(folder)
    with tangkap() as log:
        repo.tambah(buku())
    assert log.ada("INFO", "B001 ditambahkan")
    c = audit.baca()[0]
    assert (c["aksi"], c["id"], c["status"]) == \
        ("TAMBAH", "B001", "BERHASIL")
    assert c["aktor"] == "rina" and c["waktu"] == JAM
    assert c["sebelum"] is None and c["sesudah"]["stok"] == 3


def uji_kode_ganda_gagal_tercatat(folder):
    repo, audit = siapkan(folder)
    repo.tambah(buku())
    with tangkap() as log:
        try:
            repo.tambah(buku())
        except ValueError:
            pass
        else:
            raise AssertionError("kode ganda seharusnya ditolak")
    assert log.ada("WARNING", "'B001' gagal")
    c = audit.baca()[-1]
    assert (c["aksi"], c["status"]) == ("TAMBAH", "GAGAL")
    assert "sudah dipakai" in c["alasan"]


def uji_ubah_stok_tercatat(folder):
    repo, audit = siapkan(folder)
    repo.tambah(buku())
    with tangkap() as log:
        repo.ubah_stok("b001", 5)
    assert log.ada("INFO", "Stok B001: 3 menjadi 5")
    c = audit.baca()[-1]
    assert c["aksi"] == "UBAH" and c["status"] == "BERHASIL"
    assert c["sebelum"]["stok"] == 3 and c["sesudah"]["stok"] == 5


def uji_hapus_tercatat(folder):
    repo, audit = siapkan(folder)
    repo.tambah(buku())
    with tangkap() as log:
        repo.hapus("B001")
    assert log.ada("INFO", "B001 dihapus")
    c = audit.baca()[-1]
    assert c["aksi"] == "HAPUS" and c["sebelum"]["kode"] == "B001"
    assert c["sesudah"] is None


def uji_tidak_ditemukan_tercatat(folder):
    repo, audit = siapkan(folder)
    with tangkap() as log:
        try:
            repo.hapus("B999")
        except BukuTidakDitemukanError:
            pass
        else:
            raise AssertionError("seharusnya BukuTidakDitemukanError")
    assert log.ada("WARNING", "HAPUS 'B999' gagal")
    assert audit.baca()[-1]["status"] == "GAGAL"


def uji_file_rusak_dicatat_error(folder):
    lokasi = Path(folder) / "rusak.json"
    lokasi.write_text("[{", encoding="utf-8")
    with tangkap() as log:
        repo = JsonBukuRepository(lokasi)
    assert repo.semua() == [] and log.ada("ERROR", "rusak.json rusak")
    assert lokasi.with_suffix(".rusak").exists()


def uji_data_tidak_sah_dicatat_warning(folder):
    lokasi = Path(folder) / "campur.json"
    baik = buku().to_dict()
    lokasi.write_text(json.dumps([baik, {"kode": "B002"}]),
                      encoding="utf-8")
    with tangkap() as log:
        repo = JsonBukuRepository(lokasi)
    assert len(repo.semua()) == 1
    assert log.ada("WARNING", "Data ke-2 dilewati")
    assert log.ada("INFO", "1 buku dimuat")


def uji_tanpa_audit_tetap_jalan(folder):
    repo = JsonBukuRepository(Path(folder) / "k.json")
    assert isinstance(repo.audit, AuditKosong)
    repo.tambah(buku())
    repo.ubah_stok("B001", 1)
    assert repo.audit.baca() == [] and repo.audit.verifikasi() == (True, None)


def uji_hash_berantai(folder):
    repo, audit = siapkan(folder)
    repo.tambah(buku())
    repo.ubah_stok("B001", 2)
    c1, c2 = audit.baca()
    assert c1["hash_sebelumnya"] == "0" * 64
    assert c2["hash_sebelumnya"] == c1["hash"]
    assert audit.verifikasi() == (True, None)


def uji_deteksi_isi_diubah(folder):
    repo, audit = siapkan(folder)
    repo.tambah(buku())
    repo.ubah_stok("B001", 2)
    teks = audit.lokasi.read_text(encoding="utf-8")
    audit.lokasi.write_text(teks.replace('"stok": 2', '"stok": 20'),
                            encoding="utf-8")
    assert audit.verifikasi() == (False, 2)


def uji_deteksi_baris_dihapus(folder):
    repo, audit = siapkan(folder)
    repo.tambah(buku())
    repo.ubah_stok("B001", 2)
    repo.hapus("B001")
    baris = audit.lokasi.read_text(encoding="utf-8").splitlines()
    audit.lokasi.write_text("\n".join([baris[0], baris[2]]) + "\n",
                            encoding="utf-8")
    assert audit.verifikasi() == (False, 2)


def uji_nomor_berlanjut_setelah_restart(folder):
    repo, audit = siapkan(folder)
    repo.tambah(buku())
    ulang = JejakAudit(audit.lokasi, aktor="budi", waktu=lambda: JAM)
    ulang.catat("UBAH", "buku", "B001")
    assert [c["no"] for c in ulang.baca()] == [1, 2]
    assert ulang.verifikasi() == (True, None)


def uji_riwayat_per_buku(folder):
    repo, audit = siapkan(folder)
    repo.tambah(buku("B001"))
    repo.tambah(buku("B002"))
    repo.ubah_stok("B001", 9)
    assert [c["aksi"] for c in audit.riwayat("B001")] == ["TAMBAH", "UBAH"]
    assert [c["aksi"] for c in audit.riwayat("B002")] == ["TAMBAH"]


def uji_ringkasan(folder):
    repo, audit = siapkan(folder)
    repo.tambah(buku())
    repo.ubah_stok("B001", 2)
    with tangkap():                    # redam peringatan di layar
        try:
            repo.tambah(buku())
        except ValueError:
            pass
    r = audit.ringkasan()
    assert r["aksi"] == {"TAMBAH": 2, "UBAH": 1}, r
    assert r["status"] == {"BERHASIL": 2, "GAGAL": 1}, r
    assert AuditKosong().ringkasan() == {"aksi": {}, "status": {}}


def uji_deteksi_ujung_dipotong(folder):
    repo, audit = siapkan(folder)
    repo.tambah(buku())
    repo.ubah_stok("B001", 2)
    repo.hapus("B001")
    baris = audit.lokasi.read_text(encoding="utf-8").splitlines()
    audit.lokasi.write_text("\n".join(baris[:2]) + "\n",
                            encoding="utf-8")
    assert audit.verifikasi() == (False, 3)


def uji_filter_data_pribadi(folder):
    penampung = PenampungLog()
    penampung.addFilter(FilterDataPribadi())
    with tangkap_dengan(penampung):
        logging.getLogger("uji").info("Penumpang bernama Siti")
        logging.getLogger("uji").info("Tiket TK-0001 dipesan")
    pesan = [r.getMessage() for r in penampung.rekaman]
    assert pesan == ["Tiket TK-0001 dipesan"], pesan


def uji_siapkan_logging(folder):
    akar = logging.getLogger()
    lama = list(akar.handlers)
    try:
        lokasi = siapkan_logging(folder)
        siapkan_logging(folder)               # aman dipanggil berulang
        assert lokasi.name == "app.log"
        baru = [h for h in akar.handlers if h not in lama]
        assert len(baru) == 2, f"handler: {len(baru)}"
        logging.getLogger("uji").info("halo")
        assert "halo" in lokasi.read_text(encoding="utf-8")
    finally:
        for h in list(akar.handlers):
            if h not in lama:
                akar.removeHandler(h)
                h.close()


def uji_baris_baru_tidak_memalsukan_log(folder):
    repo, _ = siapkan(folder)
    with tangkap() as log:
        try:
            repo.hapus("B9\nINFO | palsu")
        except BukuTidakDitemukanError:
            pass
    pesan = [r.getMessage() for r in log.rekaman
             if r.levelname == "WARNING"][0]
    assert "\n" not in pesan, "pesan log memuat baris baru"


if __name__ == "__main__":
    daftar = [f for n, f in sorted(globals().items(),
                                   key=lambda x: x[0])
              if n.startswith("uji_")]
    urut = [f for f in daftar]
    gagal = 0
    for uji in urut:
        with tempfile.TemporaryDirectory() as folder:
            try:
                uji(folder)
                print(f"LULUS {uji.__name__}")
            except AssertionError as e:
                gagal += 1
                print(f"GAGAL {uji.__name__}: {e}")
    print("Semua uji lulus." if not gagal else f"{gagal} uji gagal.")
