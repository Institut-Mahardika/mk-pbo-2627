# Isi berkas WSGI pada tab Web di PythonAnywhere (ganti seluruh isinya).
# Ganti USERNAME dengan nama akun PythonAnywhere Anda.
import os
import sys

JALUR = "/home/USERNAME/tiket"
if JALUR not in sys.path:
    sys.path.insert(0, JALUR)

# Variabel lingkungan diisi SEBELUM aplikasi diimpor.
os.environ["APP_ENV"] = "production"
os.environ["SECRET_KEY"] = "ISI-DENGAN-HASIL-secrets.token_hex(32)"
os.environ["DATA_DIR"] = "/home/USERNAME/tiket-data"
os.environ["COOKIE_AMAN"] = "1"

from wsgi import app as application  # noqa: E402
