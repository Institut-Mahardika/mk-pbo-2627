# katalog_v3/konfigurasi_log.py
# Satu tempat untuk mengatur logging seluruh aplikasi.

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

FORMAT_FILE = "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
FORMAT_KONSOL = "[%(levelname)s] %(message)s"


def siapkan_logging(folder="log", level_konsol=logging.ERROR):
    """Pasang dua handler pada root logger: file app.log dan konsol.

    File menerima semua level (DEBUG ke atas) untuk dibaca nanti,
    konsol hanya menampilkan hal yang perlu perhatian segera.
    Aman dipanggil berulang: handler lama dilepas dulu sehingga
    satu pesan tidak tercatat dua kali.
    """
    Path(folder).mkdir(parents=True, exist_ok=True)
    akar = logging.getLogger()
    akar.setLevel(logging.DEBUG)
    for lama in list(akar.handlers):
        akar.removeHandler(lama)
        lama.close()

    berkas = RotatingFileHandler(Path(folder) / "app.log",
                                 maxBytes=200_000, backupCount=3,
                                 encoding="utf-8")
    berkas.setLevel(logging.DEBUG)
    berkas.setFormatter(logging.Formatter(FORMAT_FILE))

    konsol = logging.StreamHandler()
    konsol.setLevel(level_konsol)
    konsol.setFormatter(logging.Formatter(FORMAT_KONSOL))

    akar.addHandler(berkas)
    akar.addHandler(konsol)
    return Path(folder) / "app.log"
