# konfigurasi.py
# Konfigurasi aplikasi dari variabel lingkungan (12-factor). Satu
# hierarki class: tiap lingkungan punya aturannya sendiri, dan
# muat_konfigurasi() memilih kelasnya dari kamus PETA tanpa if per
# lingkungan. File ini tidak mengenal Flask.

import os
from datetime import timedelta

KUNCI_BAWAAN = "dev-only-ganti-di-produksi"
MIN_PANJANG_KUNCI = 32
LEVEL_SAH = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
BENAR = {"1", "true", "yes", "on"}
SALAH = {"0", "false", "no", "off"}


class KonfigurasiError(ValueError):
    """Konfigurasi tidak sah. Aplikasi harus berhenti (fail fast)."""


def _ke_bool(nilai, bawaan=False, nama="nilai"):
    """Ubah teks lingkungan menjadi bool.

    None atau teks kosong memberi bawaan. Teks 1, true, yes, on
    (huruf besar kecil tidak dibedakan) memberi True; 0, false, no,
    off memberi False. Selain itu lempar KonfigurasiError yang
    menyebut nama variabelnya.
    """
    if nilai is None or not str(nilai).strip():
        return bawaan
    teks = str(nilai).strip().lower()
    if teks in BENAR:
        return True
    if teks in SALAH:
        return False
    raise KonfigurasiError(
        f"{nama} harus berisi 1 atau 0, bukan {nilai!r}")


def _ke_int(nilai, bawaan=0, nama="nilai"):
    """Ubah teks lingkungan menjadi int (None atau kosong: bawaan)."""
    if nilai is None or not str(nilai).strip():
        return bawaan
    try:
        return int(str(nilai).strip())
    except ValueError:
        raise KonfigurasiError(
            f"{nama} harus berupa bilangan bulat, bukan {nilai!r}"
        ) from None


class Konfigurasi:
    """Nilai konfigurasi umum. Subclass menentukan aturan per lingkungan."""

    nama = "dasar"

    def __init__(self, secret_key=KUNCI_BAWAAN, folder_data="data",
                 cookie_aman=False, log_level="INFO",
                 proxy_dipercaya=0, debug=False, masa_sesi_jam=2):
        self.secret_key = secret_key
        self.folder_data = folder_data
        self.cookie_aman = cookie_aman
        self.log_level = str(log_level).strip().upper()
        self.proxy_dipercaya = proxy_dipercaya
        self.debug = debug
        self.masa_sesi_jam = masa_sesi_jam            # Latihan 2

    def periksa(self):
        """Lempar KonfigurasiError bila ada nilai yang tidak sah."""
        if not self.secret_key:
            raise KonfigurasiError("SECRET_KEY tidak boleh kosong")
        if not self.folder_data:
            raise KonfigurasiError("DATA_DIR tidak boleh kosong")
        if self.log_level not in LEVEL_SAH:
            raise KonfigurasiError(
                f"LOG_LEVEL harus salah satu dari {', '.join(LEVEL_SAH)}")
        if self.proxy_dipercaya < 0:
            raise KonfigurasiError("TRUSTED_PROXIES tidak boleh negatif")
        if self.masa_sesi_jam < 1:
            raise KonfigurasiError("MASA_SESI_JAM minimal 1")
        return self

    def peringatan(self):
        """Daftar peringatan (bukan galat) untuk dicatat saat start."""
        return []

    def untuk_flask(self):
        """Kamus yang diisikan ke app.config."""
        return {
            "SECRET_KEY": self.secret_key,
            "SESSION_COOKIE_HTTPONLY": True,
            "SESSION_COOKIE_SAMESITE": "Lax",
            "SESSION_COOKIE_SECURE": self.cookie_aman,
            "PERMANENT_SESSION_LIFETIME": timedelta(hours=self.masa_sesi_jam),
        }

    def __repr__(self):
        # Rahasia tidak boleh ikut tercetak ke log atau layar.
        return (f"<{type(self).__name__} data={self.folder_data!r} "
                f"cookie_aman={self.cookie_aman} "
                f"log={self.log_level} proxy={self.proxy_dipercaya} "
                f"debug={self.debug} secret_key=***>")


class Pengembangan(Konfigurasi):
    """Laptop sendiri: kunci bawaan dan debug diperbolehkan."""

    nama = "development"


class Produksi(Konfigurasi):
    """Server sungguhan: aturannya ketat dan melanggar berarti berhenti."""

    nama = "production"

    def periksa(self):
        super().periksa()
        if self.secret_key == KUNCI_BAWAAN:
            raise KonfigurasiError(
                "SECRET_KEY masih kunci bawaan: isi dengan nilai acak")
        if len(self.secret_key) < MIN_PANJANG_KUNCI:
            raise KonfigurasiError(
                f"SECRET_KEY minimal {MIN_PANJANG_KUNCI} karakter")
        if self.debug:
            raise KonfigurasiError(
                "FLASK_DEBUG tidak boleh aktif di produksi")
        return self

    def peringatan(self):
        hasil = []
        if not self.cookie_aman:
            hasil.append("COOKIE_AMAN belum aktif: cookie session "
                         "belum ditandai Secure (wajib bila HTTPS)")
        return hasil


class Pengujian(Konfigurasi):
    """Latihan 1: lingkungan pengujian otomatis (kunci tetap, ringan).

    Cukup satu class baru dan satu entri PETA: muat_konfigurasi() dan
    create_app() tidak berubah sama sekali (nol baris).
    """

    nama = "testing"


PETA = {"development": Pengembangan, "production": Produksi,
        "testing": Pengujian}


def muat_konfigurasi(env=None, bawaan="development"):
    """Bangun objek konfigurasi dari variabel lingkungan.

    env adalah kamus (bawaannya os.environ) sehingga uji dapat
    memberi kamus sendiri tanpa menyentuh lingkungan sungguhan.
    Variabel: APP_ENV, SECRET_KEY, DATA_DIR, COOKIE_AMAN, LOG_LEVEL,
    TRUSTED_PROXIES, dan FLASK_DEBUG.
    """
    if env is None:
        env = os.environ
    nama = (env.get("APP_ENV") or bawaan).strip().lower()
    if nama not in PETA:
        raise KonfigurasiError(
            f"APP_ENV harus salah satu dari {', '.join(PETA)}, "
            f"bukan {nama!r}")
    return PETA[nama](
        secret_key=env.get("SECRET_KEY") or KUNCI_BAWAAN,
        folder_data=env.get("DATA_DIR") or "data",
        cookie_aman=_ke_bool(env.get("COOKIE_AMAN"), nama="COOKIE_AMAN"),
        log_level=env.get("LOG_LEVEL") or "INFO",
        proxy_dipercaya=_ke_int(env.get("TRUSTED_PROXIES"),
                                nama="TRUSTED_PROXIES"),
        debug=_ke_bool(env.get("FLASK_DEBUG"), nama="FLASK_DEBUG"),
        masa_sesi_jam=_ke_int(env.get("MASA_SESI_JAM"), 2,
                              nama="MASA_SESI_JAM"),
    ).periksa()
