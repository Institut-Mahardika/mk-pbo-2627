# katalog_v3/coba_log2.py
# Langkah 2: Logger, Handler, dan Formatter dirakit sendiri.

import logging
import sys
from pathlib import Path

logger = logging.getLogger("toko")
logger.setLevel(logging.DEBUG)

konsol = logging.StreamHandler(sys.stdout)
konsol.setLevel(logging.WARNING)
konsol.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))

berkas = logging.FileHandler("percobaan.log", mode="w",
                             encoding="utf-8")
berkas.setLevel(logging.DEBUG)
berkas.setFormatter(logging.Formatter(
    "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"))

logger.addHandler(konsol)
logger.addHandler(berkas)

logger.debug("Memeriksa stok buku %s", "B001")
logger.info("Stok %s diubah menjadi %d", "B001", 5)
logger.warning("Stok %s tinggal %d", "B002", 1)
logger.error("Berkas %s tidak bisa dibaca", "katalog.json")

print("--- isi percobaan.log ---")
print(Path("percobaan.log").read_text(encoding="utf-8"), end="")
