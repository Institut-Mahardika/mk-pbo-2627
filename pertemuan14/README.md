# Pertemuan 14: Deployment Aplikasi Flask (IF14-WA)

| Folder | Isi |
|--------|-----|
| `katalog_v6/` | Live coding Langkah 1 sampai 9: `coba_env`, `konfigurasi.py` (hierarki `Konfigurasi`), `coba_konfigurasi`, `/healthz`, header keamanan, `wsgi.py`, logging ke stdout, `Dockerfile`, `Procfile`, `deploy/`, `uji_deploy.py` (4 uji) |
| `tiket_deploy/` | Tugas Praktikum: TODO 1 sampai 12 selesai, `cek_deploy.py` 45/45, `cek_auth.py` 35/35, `uji_deploy.py` 4/4, `uji_auth.py` 4/4, folder `bukti/` |
| `tiket_latihan/` | Latihan mandiri 1, 2, 3, 5, 7 di atas `tiket_deploy` (lingkungan `Pengujian`, `MASA_SESI_JAM`, `/readyz`, rotasi kunci, `periksa_lingkungan.py`), `uji_deploy.py` 8/8 dan `cek_deploy.py` tetap 45/45 |

Persiapan: `pip install -r requirements.txt`. Jalankan lokal:

```bash
cd tiket_deploy
python cek_deploy.py
python uji_deploy.py
APP_ENV=production SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))") gunicorn wsgi:app
```

## Catatan

- `tiket_deploy/cek_deploy.py` disusun ulang dari Tabel 16 modul (45 uji) karena berkas resmi dari Kode Praktik Pertemuan 14 tidak disertakan. Jika dosen memiliki berkas resmi, cukup timpa berkas ini.
- Perbaikan HEAD pada route form (`request.method != "POST"`, bukan `== "GET"`) diterapkan pada controller `katalog_v6` dan `tiket_deploy`: permintaan HEAD tidak boleh dihitung sebagai percobaan login.
- Dibuktikan pada server sungguhan (Gunicorn 1 worker) di `tiket_deploy/bukti/sesi_deploy.txt`: `/healthz` 200 tanpa login, header keamanan pada semua respons, cookie `Secure; HttpOnly; SameSite=Lax`, HSTS hanya bila cookie aman, `buat_admin.py` idempotent, dan Gunicorn gagal start tanpa `SECRET_KEY`.
- **Belum dikerjakan:** pemasangan ke hosting sungguhan (butuh akun dan tautan publik milik pemilik tugas), laporan PDF Tugas 4, tangkapan layar (hasil bukti berupa teks), dan Latihan 6 (Docker). Berkas `Dockerfile`, `Procfile`, `deploy/tiket.service`, `deploy/nginx-tiket.conf`, dan `deploy/pythonanywhere_wsgi.py` sudah siap, tetapi daemon Docker tidak tersedia di lingkungan pengerjaan sehingga image tidak dibangun.
- Jawaban Latihan 1: tidak ada baris yang berubah di `muat_konfigurasi` maupun `create_app`; cukup satu class `Pengujian` dan satu entri `PETA`. Dengan `if APP_ENV == ...` di banyak tempat, setiap lingkungan baru memaksa mengubah semua tempat itu.
- Jawaban Latihan 3: `/healthz` berarti proses hidup dan data terbaca (bila gagal: mulai ulang proses), `/readyz` berarti siap menerima lalu lintas (bila gagal: cabut dari load balancer tanpa mematikan proses).
- **Hasil percobaan Latihan 4** (Gunicorn `--workers 3 --threads 2`, 30 permintaan pesan tiket serentak): 26 permintaan berhasil, tetapi hanya 10 tiket tersisa di `data.json` dan ID yang sama diberikan berulang. Sebabnya, tiap worker adalah proses terpisah dengan repository dan penghitung ID sendiri di memori, lalu masing-masing menimpa seluruh file. Repository JSON ini hanya aman untuk satu worker (thread boleh banyak, dengan kunci). Untuk banyak worker dibutuhkan penyimpanan bersama yang menangani konkurensi, misalnya database.
- Jawaban Latihan 5: setelah `SECRET_KEY` diganti, semua cookie session lama tidak valid (ditolak), sehingga semua pengguna harus login ulang. Itu diinginkan karena kunci yang bocor dapat dipakai memalsukan session.
- Jawaban Latihan 7: `periksa_lingkungan.py` dijalankan di skrip deploy atau CI sebelum server dinyalakan, sehingga deploy dibatalkan lebih awal bila konfigurasi salah.
