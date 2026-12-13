# katalog_v3/coba_log3.py
# Langkah 3: logger.exception dan bahaya baris palsu di log.

import logging
import sys

logging.basicConfig(level=logging.INFO, stream=sys.stdout,
                    format="%(levelname)-8s | %(message)s")
logger = logging.getLogger("percobaan")

print("--- 1. logger.exception menyertakan traceback ---")
try:
    stok = int("dua")
except ValueError:
    logger.exception("Stok tidak valid")

print("--- 2. masukan pengguna berisi baris baru ---")
masukan = "B001\nINFO     | Petugas admin menghapus semua buku"
logger.info("Cari kode %s", masukan)
logger.info("Cari kode %r", masukan)
