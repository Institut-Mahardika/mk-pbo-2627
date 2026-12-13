# katalog_v3/konfigurasi_log.py
# Satu tempat untuk mengatur logging seluruh aplikasi.

import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

# Latihan 1: nama file dan nomor baris pemanggil ikut dicatat.
FORMAT_FILE = ("%(asctime)s | %(levelname)-8s | %(name)s | "
               "%(filename)s:%(lineno)d | %(message)s")
FORMAT_KONSOL = "[%(levelname)s] %(message)s"


class FilterDataPribadi(logging.Filter):
    """Latihan 3: menolak pesan yang memuat kata 'nama'.

    Kelemahan: penyaringan hanya menebak lewat kata kunci, sehingga data
    pribadi tanpa kata itu tetap lolos. Cara paling aman adalah tidak
    pernah memasukkan data pribadi ke pesan log.
    """

    def filter(self, record):
        return "nama" not in record.getMessage().lower()


def siapkan_logging(folder="log", level_konsol=logging.ERROR,
                    level_file=logging.DEBUG):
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
    berkas.setLevel(level_file)               # Latihan 2
    berkas.addFilter(FilterDataPribadi())     # Latihan 3
    berkas.setFormatter(logging.Formatter(FORMAT_FILE))

    konsol = logging.StreamHandler()
    konsol.setLevel(level_konsol)
    konsol.setFormatter(logging.Formatter(FORMAT_KONSOL))

    akar.addHandler(berkas)
    akar.addHandler(konsol)
    return Path(folder) / "app.log"
