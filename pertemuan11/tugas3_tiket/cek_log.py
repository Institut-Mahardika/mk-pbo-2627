# cek_log.py
# Pemeriksa otomatis Tugas 3 tahap logging dan audit trail: 21 uji
# sesuai Tabel 15 modul. Catatan: berkas ini disusun ulang dari daftar
# uji pada modul karena berkas resmi (Kode Praktik Pertemuan 11) tidak
# disertakan. Jalankan dari dalam folder proyek: python cek_log.py

import builtins
import contextlib
import io
import json
import logging
import re
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

import audit as modul_audit
import main
from audit import AuditKosong, JejakAudit
from konfigurasi_log import siapkan_logging
from models import RUTE, Tiket
from repository.tiket_repository import (TiketRepository,
                                         TiketTidakDitemukanError)

AKAR = Path(__file__).parent
JAM = "2026-11-24T08:00:00+07:00"
logging.getLogger().addHandler(logging.NullHandler())


class Penampung(logging.Handler):
    """Menyimpan LogRecord untuk diperiksa isinya."""

    def __init__(self):
        super().__init__(level=logging.DEBUG)
        self.rekaman = []

    def emit(self, record):
        self.rekaman.append(record)

    def ada(self, level, potongan):
        return any(r.levelname == level and potongan in r.getMessage()
                   for r in self.rekaman)

    def teks(self):
        return " ".join(r.getMessage() for r in self.rekaman)


@contextlib.contextmanager
def tangkap():
    penampung = Penampung()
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
def pulihkan_handler():
    akar = logging.getLogger()
    lama, level = list(akar.handlers), akar.level
    try:
        yield akar
    finally:
        for h in list(akar.handlers):
            if h not in lama:
                akar.removeHandler(h)
                h.close()
        akar.setLevel(level)


def jejak(tmp, nama="audit.jsonl", aktor="dewi"):
    return JejakAudit(tmp / nama, aktor=aktor, waktu=lambda: JAM)


def repo_baru(tmp, nama="data.json"):
    return TiketRepository(tmp / nama, jejak(tmp))


def tiket(nomor=1, nama="Siti Aminah", kelas="Eksekutif"):
    return Tiket(f"TK-{nomor:04d}", nama, RUTE["R1"][0], RUTE["R1"][1],
                 "2026-12-20", kelas)


def uji_01_siapkan_logging(tmp):
    with pulihkan_handler() as akar:
        lokasi = siapkan_logging(tmp)
        baru = list(akar.handlers)
        assert len(baru) == 2, f"jumlah handler: {len(baru)}"
        assert len({h.level for h in baru}) == 2, "ambang harus berbeda"
        assert akar.level == logging.DEBUG
        logging.getLogger("cek").debug("uji debug")
        assert lokasi.name == "app.log" and lokasi.exists()
        assert "uji debug" in lokasi.read_text(encoding="utf-8")


def uji_02_siapkan_logging_berulang(tmp):
    with pulihkan_handler() as akar:
        siapkan_logging(tmp)
        siapkan_logging(tmp)
        assert len(akar.handlers) == 2, \
            f"handler lama tidak dilepas: {len(akar.handlers)}"
        logging.getLogger("cek").info("sekali saja")
        teks = (tmp / "app.log").read_text(encoding="utf-8")
        assert teks.count("sekali saja") == 1


def uji_03_audit_catat(tmp):
    a = jejak(tmp)
    c = a.catat("TAMBAH", "tiket", "TK-0001", sesudah={"x": 1})
    baris = (tmp / "audit.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(baris) == 1
    isi = json.loads(baris[0])
    for kunci in ("no", "waktu", "aktor", "aksi", "entitas", "id",
                  "status", "alasan", "sebelum", "sesudah",
                  "hash_sebelumnya", "hash"):
        assert kunci in isi, f"field {kunci} tidak ada"
    assert isi["no"] == 1 and isi["aktor"] == "dewi"
    assert isi["waktu"] == JAM and isi["status"] == "BERHASIL"
    assert isi["hash_sebelumnya"] == modul_audit.HASH_AWAL
    assert c == isi


def uji_04_audit_berantai_dan_baca(tmp):
    a = jejak(tmp)
    a.catat("TAMBAH", "tiket", "TK-0001")
    a.catat("UBAH", "tiket", "TK-0001")
    c1, c2 = a.baca()
    assert c2["hash_sebelumnya"] == c1["hash"]
    b = jejak(tmp, aktor="budi")             # seolah program dibuka lagi
    c3 = b.catat("HAPUS", "tiket", "TK-0001")
    assert c3["no"] == 3 and c3["hash_sebelumnya"] == c2["hash"]
    assert [c["no"] for c in b.baca()] == [1, 2, 3]


def uji_05_verifikasi_utuh(tmp):
    a = jejak(tmp)
    assert a.verifikasi() == (True, None)      # file belum ada
    for aksi in ("TAMBAH", "UBAH", "HAPUS"):
        a.catat(aksi, "tiket", "TK-0001")
    assert a.verifikasi() == (True, None)


def uji_06_verifikasi_isi_diubah(tmp):
    a = jejak(tmp)
    a.catat("TAMBAH", "tiket", "TK-0001", sesudah={"harga": 162000})
    a.catat("UBAH", "tiket", "TK-0001", sesudah={"harga": 103000})
    teks = (tmp / "audit.jsonl").read_text(encoding="utf-8")
    (tmp / "audit.jsonl").write_text(
        teks.replace("103000", "1000"), encoding="utf-8")
    assert a.verifikasi() == (False, 2), a.verifikasi()


def uji_07_verifikasi_hapus_dan_rusak(tmp):
    a = jejak(tmp)
    for aksi in ("TAMBAH", "UBAH", "HAPUS"):
        a.catat(aksi, "tiket", "TK-0001")
    baris = (tmp / "audit.jsonl").read_text(encoding="utf-8").splitlines()
    (tmp / "audit.jsonl").write_text(
        "\n".join([baris[0], baris[2]]) + "\n", encoding="utf-8")
    assert a.verifikasi() == (False, 2), "baris dihapus"
    (tmp / "audit.jsonl").write_text(
        "\n".join([baris[0], "{rusak", baris[2]]) + "\n",
        encoding="utf-8")
    assert a.verifikasi() == (False, 2), "baris rusak"


def uji_08_log_saat_memuat(tmp):
    with tangkap() as log:
        TiketRepository(tmp / "belum_ada.json")
    assert log.ada("INFO", "belum_ada.json"), "file belum ada"
    (tmp / "rusak.json").write_text("{", encoding="utf-8")
    with tangkap() as log:
        TiketRepository(tmp / "rusak.json")
    assert log.ada("ERROR", "rusak.json"), "file rusak"
    assert (tmp / "rusak.rusak").exists()
    baik = tiket().to_dict()
    (tmp / "campur.json").write_text(json.dumps(
        {"id_terakhir": 2, "tiket": [baik, {"id": "TK-0002"}]}),
        encoding="utf-8")
    with tangkap() as log:
        TiketRepository(tmp / "campur.json")
    assert log.ada("WARNING", "Data ke-2 dilewati"), "data tidak sah"
    assert log.ada("INFO", "1 tiket dimuat"), "jumlah dimuat"


def uji_09_tambah_tercatat(tmp):
    repo = repo_baru(tmp)
    with tangkap() as log:
        repo.tambah(tiket())
    assert log.ada("INFO", "TK-0001") and log.ada("INFO", "Eksekutif")
    c = repo.audit.baca()[-1]
    assert (c["aksi"], c["entitas"], c["id"], c["status"]) == \
        ("TAMBAH", "tiket", "TK-0001", "BERHASIL")
    assert c["sebelum"] is None and c["sesudah"]["harga"] == 162000


def uji_10_ubah_hapus_tercatat(tmp):
    repo = repo_baru(tmp)
    repo.tambah(tiket())
    with tangkap() as log:
        repo.ubah("tk-0001", kelas="Bisnis")
        repo.hapus("TK-0001")
    assert log.ada("INFO", "TK-0001 diubah")
    assert log.ada("INFO", "TK-0001 dibatalkan")
    ubah, hapus = repo.audit.baca()[-2:]
    assert ubah["aksi"] == "UBAH" and ubah["id"] == "TK-0001"
    assert ubah["sebelum"]["harga"] == 162000
    assert ubah["sesudah"]["harga"] == 103000
    assert hapus["aksi"] == "HAPUS" and hapus["sebelum"]["harga"] == 103000
    assert hapus["sesudah"] is None


def uji_11_kegagalan_tercatat(tmp):
    repo = repo_baru(tmp)
    repo.tambah(tiket())
    kasus = [("TAMBAH", lambda: repo.tambah(tiket())),
             ("UBAH", lambda: repo.ubah("TK-9999", kelas="Bisnis")),
             ("UBAH", lambda: repo.ubah("TK-0001", tanggal="besok")),
             ("HAPUS", lambda: repo.hapus("TK-9999"))]
    for aksi, panggil in kasus:
        with tangkap() as log:
            try:
                panggil()
            except (ValueError, TiketTidakDitemukanError):
                pass
        assert log.ada("WARNING", f"{aksi} "), f"WARNING {aksi}"
        c = repo.audit.baca()[-1]
        assert c["aksi"] == aksi and c["status"] == "GAGAL"
        assert c["alasan"]


def uji_12_exception_tetap_dilempar(tmp):
    repo = repo_baru(tmp)
    repo.tambah(tiket())
    with tangkap():                    # redam peringatan di layar
        _periksa_exception(repo)
    assert len(repo.semua()) == 1


def _periksa_exception(repo):
    for galat, panggil in [
            (ValueError, lambda: repo.tambah(tiket())),
            (TiketTidakDitemukanError, lambda: repo.hapus("TK-9999")),
            (TiketTidakDitemukanError,
             lambda: repo.ubah("TK-9999", kelas="Bisnis")),
            (ValueError, lambda: repo.ubah("TK-0001", kelas="VIP"))]:
        try:
            panggil()
        except galat:
            continue
        raise AssertionError(f"{galat.__name__} tidak dilempar")


def uji_13_log_tanpa_nama_penumpang(tmp):
    repo = repo_baru(tmp)
    with tangkap() as log:
        repo.tambah(tiket(1, "Rahasia Penumpang"))
        repo.ubah("TK-0001", kelas="Bisnis")
        try:
            repo.tambah(tiket(1, "Rahasia Penumpang"))
        except ValueError:
            pass
        repo.hapus("TK-0001")
        repo_baru(tmp)
    assert "rahasia" not in log.teks().lower(), \
        "nama penumpang ada di log"


def uji_14_baris_baru_tidak_lolos(tmp):
    repo = repo_baru(tmp)
    with tangkap() as log:
        for id_palsu in ("TK-1\nINFO | palsu", "TK-2\r\nERROR | palsu"):
            try:
                repo.hapus(id_palsu)
            except TiketTidakDitemukanError:
                pass
    for r in log.rekaman:
        if r.levelname == "WARNING":
            pesan = r.getMessage()
            assert "\n" not in pesan and "\r" not in pesan, \
                "log memuat baris baru"


def uji_15_tanpa_print_dan_input(tmp):
    for berkas in ("audit.py", "repository/tiket_repository.py"):
        kode = (AKAR / berkas).read_text(encoding="utf-8")
        assert "print(" not in kode, f"{berkas} memakai print("
        assert "input(" not in kode, f"{berkas} memakai input("


def jalankan_main(tmp, masukan, repo=None):
    """Jalankan main.main() dengan input terskrip, kembalikan keluarannya."""
    nilai = iter(masukan)

    def palsu(_=""):
        try:
            return next(nilai)
        except StopIteration:
            raise AssertionError("program meminta input lebih banyak")

    asli = (builtins.input, main.FILE_DATA, main.FILE_AUDIT,
            main.FOLDER_LOG)
    builtins.input = palsu
    main.FILE_DATA = str(tmp / "data.json")
    main.FILE_AUDIT = str(tmp / "audit.jsonl")
    main.FOLDER_LOG = str(tmp)
    keluar = io.StringIO()
    try:
        with contextlib.redirect_stdout(keluar), pulihkan_handler():
            main.main(repo)
    finally:
        (builtins.input, main.FILE_DATA, main.FILE_AUDIT,
         main.FOLDER_LOG) = asli
    return keluar.getvalue()


def uji_16_main_bootstrap(tmp):
    keluar = jalankan_main(tmp, ["Dewi", "1", "Ani", "R1", "2026-12-20",
                                 "Ekonomi", "0"])
    assert (tmp / "app.log").exists(), "app.log tidak dibuat"
    assert "Aplikasi dimulai, petugas Dewi" in \
        (tmp / "app.log").read_text(encoding="utf-8")
    catatan = JejakAudit(tmp / "audit.jsonl").baca()
    assert catatan and catatan[0]["aktor"] == "Dewi"
    assert "Tiket TK-0001 dipesan" in keluar


def uji_17_menu_riwayat(tmp):
    repo = repo_baru(tmp)
    repo.tambah(tiket())
    repo.ubah("TK-0001", kelas="Bisnis")
    keluar = jalankan_main(tmp, ["6", "tk-0001", "6", "TK-7777", "0"],
                           repo)
    assert "#1" in keluar and "#2" in keluar and "TAMBAH" in keluar
    assert "dewi" in keluar and "BERHASIL" in keluar
    assert "belum ada catatan audit" in keluar


def uji_18_menu_periksa_audit(tmp):
    repo = repo_baru(tmp)
    repo.tambah(tiket())
    repo.ubah("TK-0001", kelas="Bisnis")
    keluar = jalankan_main(tmp, ["7", "0"], repo)
    assert "Jejak audit utuh" in keluar
    teks = (tmp / "audit.jsonl").read_text(encoding="utf-8")
    (tmp / "audit.jsonl").write_text(teks.replace("103000", "1"),
                                     encoding="utf-8")
    keluar = jalankan_main(tmp, ["7", "0"], repo)
    assert "PERINGATAN" in keluar and "baris 2" in keluar


def uji_19_galat_tak_terduga(tmp):
    class RepoRusak(TiketRepository):
        def total_pendapatan(self):
            raise RuntimeError("simulasi galat")

    repo = RepoRusak(tmp / "data.json", jejak(tmp))
    with tangkap() as log:
        keluar = jalankan_main(tmp, ["2", "0"], repo)
    assert "Terjadi kesalahan" in keluar
    galat = [r for r in log.rekaman if r.levelname == "ERROR"]
    assert galat and galat[0].exc_info, "traceback tidak tercatat"
    assert "menu 2" in galat[0].getMessage()


def uji_20_menu_tanpa_audit(tmp):
    repo = TiketRepository(tmp / "data.json")        # AuditKosong
    repo.tambah(tiket())
    keluar = jalankan_main(tmp, ["6", "TK-0001", "7", "0"], repo)
    assert "belum ada catatan audit" in keluar
    assert "Jejak audit utuh" in keluar
    assert "Terjadi kesalahan" not in keluar


def uji_21_uji_crud_buatan_sendiri(tmp):
    hasil = subprocess.run([sys.executable, str(AKAR / "uji_crud.py")],
                           capture_output=True, text=True, cwd=AKAR)
    assert "Hasil uji_crud: 4/4 lulus" in hasil.stdout, hasil.stdout
    kode = (AKAR / "uji_crud.py").read_text(encoding="utf-8")
    assert "NotImplementedError" not in kode
    for nama in ("uji_create", "uji_read", "uji_update", "uji_delete"):
        assert f"def {nama}" in kode and kode.count("assert") >= 12


if __name__ == "__main__":
    daftar = [f for n, f in sorted(
        globals().items(),
        key=lambda x: int(x[0].split("_")[1])
        if x[0].startswith("uji_") else 0) if n.startswith("uji_")]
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
