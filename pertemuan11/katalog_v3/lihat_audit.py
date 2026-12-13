# katalog_v3/lihat_audit.py
# Menampilkan satu catatan audit dengan rapi: python lihat_audit.py 2

import json
import sys

from audit import JejakAudit

nomor = int(sys.argv[1]) if len(sys.argv) > 1 else 1
audit = JejakAudit("data/audit.jsonl")
catatan = [c for c in audit.baca() if c["no"] == nomor]
if not catatan:
    print(f"Catatan nomor {nomor} tidak ada.")
else:
    print(json.dumps(catatan[0], indent=2, ensure_ascii=False))
