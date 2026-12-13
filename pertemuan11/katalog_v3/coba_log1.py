# katalog_v3/coba_log1.py
# Langkah 1: lima level logging dan level bawaan Python.

import logging

logger = logging.getLogger("percobaan")

print("--- tanpa konfigurasi (level bawaan WARNING) ---")
logger.debug("Ini DEBUG")
logger.info("Ini INFO")
logger.warning("Ini WARNING")
logger.error("Ini ERROR")
logger.critical("Ini CRITICAL")

print("--- setelah basicConfig(level=DEBUG) ---")
logging.basicConfig(level=logging.DEBUG,
                    format="%(levelname)-8s | %(name)s | %(message)s")
logger.debug("Ini DEBUG")
logger.info("Ini INFO")
logger.warning("Ini WARNING")
logger.error("Ini ERROR")
logger.critical("Ini CRITICAL")
