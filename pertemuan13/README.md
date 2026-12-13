# Pertemuan 13: Session, Login, dan RBAC (IF14-WA)

| Folder | Isi |
|--------|-----|
| `katalog_v5/` | Live coding Langkah 1 sampai 10: `coba_sesi`, `coba_sandi`, `coba_kebijakan`, `coba_peran`, `LayananAuth`, penjaga akses, CSRF, `buat_admin.py`, `uji_web.py` (12 uji) |
| `tiket_auth/` | Tugas Praktikum: TODO 1 sampai 14 selesai, `cek_auth.py` 35/35, `uji_auth.py` 4/4, folder `bukti/` |
| `tiket_latihan/` | Latihan mandiri 1 sampai 6 di atas `tiket_auth` (peran Petugas, ganti kata sandi, filter audit gagal, penguncian per alamat, halaman profil, uji dengan jam buatan), `uji_auth.py` 10/10 dan `cek_auth.py` tetap 35/35 |

Persiapan: `pip install -r requirements.txt` (Flask). Jalankan:

```bash
cd tiket_auth
python cek_auth.py
python uji_auth.py
ADMIN_USER=admin ADMIN_NAMA="Admin Loket" ADMIN_SANDI="isi-sandi-sendiri" python buat_admin.py
flask --app app run --debug --port 5001
```

## Catatan

- `tiket_auth/cek_auth.py` disusun ulang dari Tabel 18 modul (35 uji) karena berkas resmi dari Kode Praktik Pertemuan 13 tidak disertakan. Jika dosen memiliki berkas resmi, cukup timpa berkas ini.
- Perubahan kecil yang disebut modul tetapi tidak ditampilkan ditulis ulang: atribut `pemilik` pada `Tiket` (data lama tanpa `pemilik` tetap dapat dimuat) dan parameter `aktor` pada `audit.catat`, ditambah `aktor` berupa fungsi pada `JejakAudit` agar aktor diambil dari pengguna yang login. Logika hash berantai tidak diubah.
- Berkas yang oleh modul disebut "lengkap" tetapi tidak ditampilkan (`daftar_akun.html`, `403.html`, `audit.html`, `buat_admin.py` untuk Tiket) disesuaikan dari `katalog_v5` dan `tiket_web`.
- `tiket_auth/bukti/` berisi hasil pemeriksa, sesi `curl` pada server sungguhan (login salah, CSRF, peran dari form diabaikan, pemilik tiket dari login, 403, 404, 405), dan cuplikan log serta audit, semuanya teks, bukan tangkapan layar gambar. Folder `data/` hasil menjalankan aplikasi tidak disertakan.
- Jawaban Latihan 1: tidak ada route yang perlu diubah karena semua penjaga memeriksa izin, bukan nama peran.
- Jawaban Latihan 2: kata sandi lama diminta lagi agar sesi yang dibajak tidak cukup untuk mengambil alih akun secara permanen.
- Jawaban Latihan 3: penyaringan ada di `JejakAudit.saring()`, Controller hanya membaca `?status=`. Pola nama pengguna yang berulang gagal menunjukkan upaya menebak kata sandi.
- Jawaban Latihan 4: kunci gabungan nama pengguna dan alamat mencegah orang lain mengunci akun korban. Akibatnya penebak yang berganti alamat mendapat jatah baru, dan pengguna di balik satu alamat (jaringan kampus) berbagi jatah. Di balik reverse proxy, `request.remote_addr` berisi alamat proxy sehingga harus memakai `ProxyFix` dan header yang dipercaya.
- Jawaban Latihan 5: halaman profil memperlihatkan izin sehingga penyebab 403 dapat ditelusuri.
- Jawaban Latihan 6: jam disuntikkan lewat konstruktor agar waktu dapat dimajukan di uji tanpa menunggu dan tanpa menyentuh jam sistem.
