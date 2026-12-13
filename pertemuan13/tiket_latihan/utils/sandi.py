# utils/sandi.py
# Kata sandi: hash yang aman dan kebijakan kata sandi.
# Kata sandi asli TIDAK PERNAH disimpan atau dicatat di log atau audit.
# Hash dibuat oleh werkzeug.security (scrypt dengan salt acak), bukan
# SHA-256 polos: SHA-256 terlalu cepat sehingga mudah ditebak massal.

from werkzeug.security import check_password_hash, generate_password_hash

MIN_PANJANG = 10
SANDI_UMUM = {"1234567890", "password123", "qwerty12345",
              "iloveyou123", "admin12345", "katasandi123"}


def buat_hash(sandi):
    """Hash kata sandi (sudah berisi salt) untuk disimpan."""
    return generate_password_hash(sandi)


def cocok(sandi, hash_tersimpan):
    """True bila sandi yang diketik sesuai dengan hash tersimpan."""
    return check_password_hash(hash_tersimpan, sandi)


class KebijakanSandi:
    """Aturan kata sandi yang layak (ringkas dari NIST SP 800-63B)."""

    @staticmethod
    def periksa(sandi, username=""):
        """Lempar ValueError bila sandi tidak memenuhi kebijakan."""
        if len(sandi) < MIN_PANJANG:
            raise ValueError(
                f"Kata sandi minimal {MIN_PANJANG} karakter")
        if sandi.lower() == str(username).strip().lower():
            raise ValueError("Kata sandi tidak boleh sama dengan "
                             "nama pengguna")
        if sandi.lower() in SANDI_UMUM:
            raise ValueError("Kata sandi terlalu umum, pilih yang lain")
