# buat_admin.py
# Membuat akun admin pertama. Interaktif: python buat_admin.py
# Otomatis (deploy): isi ADMIN_USER, ADMIN_NAMA, ADMIN_SANDI, dan
# DATA_DIR di lingkungan, lalu jalankan skrip ini. Skrip ini
# idempotent: dijalankan berulang pada skrip deploy tidak membuat
# galat dan tidak mengubah akun yang sudah ada.

import getpass
import os
import sys
from pathlib import Path

from layanan.auth import LayananAuth
from repo.pengguna_repository import (PenggunaRepository,
                                      PenggunaTidakDitemukanError)
from utils.audit import JejakAudit


def main(folder=None):
    folder = folder or os.environ.get("DATA_DIR") or "data"
    pengguna = PenggunaRepository(Path(folder) / "pengguna.json")
    audit = JejakAudit(Path(folder) / "audit.jsonl", aktor="buat_admin")
    layanan = LayananAuth(pengguna, audit)
    username = os.environ.get("ADMIN_USER") or input("Nama pengguna: ")
    try:
        ada = pengguna.cari(username)
    except PenggunaTidakDitemukanError:
        pass                              # belum ada: lanjut membuat
    else:
        if ada.peran.nama == "admin":
            print(f"Akun admin {ada.username} sudah ada, dilewati.")
            return 0
        print(f"Gagal: akun {ada.username} sudah ada dengan peran "
              f"{ada.peran.nama}, bukan admin. Tidak diubah.")
        return 1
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
