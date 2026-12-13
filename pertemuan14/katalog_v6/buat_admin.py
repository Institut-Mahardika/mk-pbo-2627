# buat_admin.py
# Membuat akun admin pertama. Jalankan sekali: python buat_admin.py
# Kata sandi dibaca lewat getpass (tidak tampil di layar). Untuk
# otomatisasi (misalnya saat deploy) isi variabel lingkungan
# ADMIN_USER, ADMIN_NAMA, dan ADMIN_SANDI.

import getpass
import os
import sys
from pathlib import Path

from layanan.auth import LayananAuth
from repo.pengguna_repository import PenggunaRepository
from utils.audit import JejakAudit


def main(folder="data"):
    pengguna = PenggunaRepository(Path(folder) / "pengguna.json")
    audit = JejakAudit(Path(folder) / "audit.jsonl", aktor="buat_admin")
    layanan = LayananAuth(pengguna, audit)
    username = os.environ.get("ADMIN_USER") or input("Nama pengguna: ")
    nama = os.environ.get("ADMIN_NAMA") or input("Nama lengkap: ")
    sandi = os.environ.get("ADMIN_SANDI")
    if not sandi:
        sandi = getpass.getpass("Kata sandi: ")
        if sandi != getpass.getpass("Ulangi kata sandi: "):
            print("Kata sandi dan ulangannya tidak sama.")
            return 1
    try:
        layanan.daftar(username, nama, sandi, peran="admin")
    except ValueError as e:
        print(f"Gagal: {e}")
        return 1
    print(f"Akun admin {username.strip().lower()} dibuat.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
