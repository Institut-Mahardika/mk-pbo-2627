# layanan/auth.py
# Layanan autentikasi: mendaftarkan akun dan memeriksa login.
# Class ini tidak mengenal Flask (tidak ada request atau session);
# controller yang memutuskan cara menyimpan hasil login ke session.
# Pencatatan ke audit trail dilakukan di sini, di lapisan layanan.

import logging
import time

from domain.pengguna import Pengguna
from repo.pengguna_repository import PenggunaTidakDitemukanError
from utils.sandi import KebijakanSandi, buat_hash, cocok

logger = logging.getLogger(__name__)

PESAN_GAGAL = "Nama pengguna atau kata sandi salah"


class GalatAutentikasi(Exception):
    """Login gagal. Pesannya sengaja tidak membedakan sebabnya."""


class AkunTerkunci(GalatAutentikasi):
    """Terlalu banyak percobaan gagal; coba lagi beberapa menit lagi."""


class LayananAuth:
    BATAS_GAGAL = 5
    DURASI_KUNCI = 300                    # detik

    def __init__(self, repo_pengguna, audit, jam=time.monotonic):
        self.repo = repo_pengguna
        self.audit = audit
        self._jam = jam                   # fungsi jam, bisa diganti uji
        self._gagal = {}                  # username -> [jumlah, sampai]
        # Hash palsu: dipakai agar waktu respons sama baik akun ada
        # maupun tidak (mencegah menebak akun lewat selisih waktu).
        self._hash_palsu = buat_hash("bukan-kata-sandi-sungguhan")

    def daftar(self, username, nama, sandi, peran="pelanggan"):
        """Buat akun baru. Lempar ValueError bila data tidak sah."""
        KebijakanSandi.periksa(sandi, username)
        pengguna = Pengguna(username, nama, peran, buat_hash(sandi))
        self.repo.tambah(pengguna)
        self.audit.catat("DAFTAR", "pengguna", pengguna.username,
                         sesudah={"peran": peran},
                         aktor=pengguna.username)
        return pengguna

    def _terkunci(self, kunci):
        catatan = self._gagal.get(kunci)
        if not catatan:
            return False
        jumlah, sampai = catatan
        if sampai and self._jam() < sampai:
            return True
        if sampai:                        # masa kunci sudah lewat
            del self._gagal[kunci]
        return False

    def _catat_gagal(self, kunci, alasan):
        jumlah, sampai = self._gagal.get(kunci, [0, 0])
        jumlah += 1
        if jumlah >= self.BATAS_GAGAL:
            sampai = self._jam() + self.DURASI_KUNCI
        self._gagal[kunci] = [jumlah, sampai]
        nama = kunci.split("|")[0]
        logger.warning("Login %r gagal (%s)", nama, alasan)
        self.audit.catat("MASUK", "pengguna", nama, status="GAGAL",
                         alasan=alasan, aktor=nama)

    def masuk(self, username, sandi, alamat=""):
        """Kembalikan Pengguna bila benar; lempar GalatAutentikasi.

        Latihan 4: penghitung gagal memakai kunci gabungan nama pengguna
        dan alamat, sehingga orang lain dari alamat berbeda tidak dapat
        mengunci akun korban. Konsekuensinya: penebak yang berganti
        alamat mendapat jatah baru, dan semua pengguna di balik satu
        alamat (jaringan kampus, reverse proxy) berbagi satu jatah.
        """
        nama = str(username).strip().lower()
        kunci = f"{nama}|{alamat}" if alamat else nama
        if self._terkunci(kunci):
            self._catat_gagal(kunci, "akun terkunci")
            raise AkunTerkunci("Terlalu banyak percobaan, coba lagi "
                               "beberapa menit lagi")
        try:
            pengguna = self.repo.cari(nama)
        except PenggunaTidakDitemukanError:
            pengguna = None
        hash_cek = pengguna.hash_sandi if pengguna else self._hash_palsu
        benar = cocok(sandi, hash_cek)
        if pengguna is None or not benar:
            self._catat_gagal(kunci, "sandi salah atau akun tidak ada")
            raise GalatAutentikasi(PESAN_GAGAL)
        self._gagal.pop(kunci, None)
        logger.info("Login %r berhasil", nama)
        self.audit.catat("MASUK", "pengguna", nama, aktor=nama)
        return pengguna

    def ganti_sandi(self, pengguna, sandi_lama, sandi_baru):
        """Latihan 2: ganti kata sandi setelah memeriksa yang lama.

        Kata sandi lama diminta lagi walau pengguna sudah login: sesi
        yang dibajak (komputer ditinggal, cookie dicuri) tidak boleh
        cukup untuk mengambil alih akun secara permanen.
        """
        if not cocok(sandi_lama, pengguna.hash_sandi):
            self.audit.catat("GANTI_SANDI", "pengguna", pengguna.username,
                             status="GAGAL", alasan="sandi lama salah",
                             aktor=pengguna.username)
            raise ValueError("Kata sandi lama salah")
        KebijakanSandi.periksa(sandi_baru, pengguna.username)
        self.repo.ubah_sandi(pengguna.username, buat_hash(sandi_baru))
        self.audit.catat("GANTI_SANDI", "pengguna", pengguna.username,
                         aktor=pengguna.username)

    def keluar(self, pengguna):
        """Catat logout. Penghapusan session dilakukan controller."""
        logger.info("Logout %r", pengguna.username)
        self.audit.catat("KELUAR", "pengguna", pengguna.username,
                         aktor=pengguna.username)
