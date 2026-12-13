# katalog_v3/coba_konfigurasi.py
# Langkah 4: mencoba siapkan_logging(): satu pesan, dua tujuan.

import logging

from konfigurasi_log import siapkan_logging

siapkan_logging("log")
logger = logging.getLogger("percobaan")
logger.info("halo dari konfigurasi")
logger.debug("rincian untuk file saja")
logger.error("ini muncul di konsol dan file")
