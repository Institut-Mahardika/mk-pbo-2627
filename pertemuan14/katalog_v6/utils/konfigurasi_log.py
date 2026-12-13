# utils/konfigurasi_log.py
# Satu tempat untuk mengatur logging seluruh aplikasi.

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path

FORMAT_FILE = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
FORMAT_KONSOL = "[%(levelname)s] %(message)s"


def siapkan_logging(folder="log", level="INFO"):
    """Pasang dua handler pada root logger: stdout dan file app.log.

    Di produksi log ke stdout adalah jalur utama: Gunicorn, systemd
    (journalctl), Docker, dan platform hosting semuanya menangkap
    stdout. File app.log tetap ada sebagai arsip berputar. Tingkat
    log (level) berasal dari konfigurasi, bukan ditulis tetap di kode.
    Aman dipanggil berulang: handler lama dilepas dulu sehingga satu
    pesan tidak tercatat dua kali.
    """
    Path(folder).mkdir(parents=True, exist_ok=True)
    angka = logging.getLevelName(str(level).upper())
    akar = logging.getLogger()
    akar.setLevel(angka)
    for lama in list(akar.handlers):
        akar.removeHandler(lama)
        lama.close()

    berkas = RotatingFileHandler(Path(folder) / "app.log",
                                 maxBytes=200_000, backupCount=3,
                                 encoding="utf-8")
    berkas.setLevel(angka)
    berkas.setFormatter(logging.Formatter(FORMAT_FILE))

    konsol = logging.StreamHandler(sys.stdout)
    konsol.setLevel(angka)
    konsol.setFormatter(logging.Formatter(FORMAT_KONSOL))

    akar.addHandler(berkas)
    akar.addHandler(konsol)
    return Path(folder) / "app.log"
