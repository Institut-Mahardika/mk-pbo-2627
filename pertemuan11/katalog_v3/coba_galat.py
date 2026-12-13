# katalog_v3/coba_galat.py
# Menyuntikkan galat tak terduga untuk melihat logger.exception bekerja.

import main
from audit import JejakAudit
from konfigurasi_log import siapkan_logging
from repository import JsonBukuRepository


class RepoRusak(JsonBukuRepository):
    """Repository palsu: total_stok selalu gagal."""

    def total_stok(self):
        raise RuntimeError("simulasi galat di repository")


siapkan_logging("log")
audit = JejakAudit("data/audit.jsonl", aktor="uji")
main.main(RepoRusak("data/katalog.json", audit))
