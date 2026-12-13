# Pertemuan 12: Aplikasi Web dengan Flask dan Pola MVC (IF14-WA)

| Folder | Isi |
|--------|-----|
| `katalog_v4/` | Live coding Langkah 1 sampai 9: `coba_flask1` sampai `3`, paket `domain`/`repo`/`utils`, `app.py` (application factory), controller, template, `uji_repository.py`, `uji_web.py` (6 uji) |
| `tiket_web/` | Tugas Praktikum: TODO 1 sampai 12 selesai, `cek_web.py` 26/26, `uji_web.py` 4/4, folder `bukti/` |
| `tiket_latihan/` | Latihan mandiri 1 sampai 6 di atas `tiket_web` (konfirmasi batal, filter kelas, endpoint JSON, filter `tanggal_indonesia`, halaman 405, pagination), `uji_web.py` 10/10 dan `cek_web.py` tetap 26/26 |

Persiapan: `pip install -r requirements.txt` (Flask). Jalankan:

```bash
cd tiket_web
python cek_web.py
python uji_web.py
flask --app app run --debug --port 5001
```

## Catatan

- `tiket_web/cek_web.py` disusun ulang dari Tabel 17 modul (26 uji) karena berkas resmi dari Kode Praktik Pertemuan 12 tidak disertakan. Jika dosen memiliki berkas resmi, cukup timpa berkas ini.
- Lapisan Model `tiket_web` (`domain`, `repo`, `utils`) berasal dari hasil Pertemuan 10 dan 11, hanya alamat impornya yang disesuaikan.
- Berkas yang oleh modul disebut "lengkap" tetapi tidak ditampilkan (`detail.html`, `audit.html`, `404.html`, `500.html`, `static/gaya.css`) ditulis ulang.
- `tiket_web/bukti/` berisi hasil pemeriksa, sesi `curl` pada server sungguhan, dan cuplikan log serta audit dalam bentuk teks, bukan tangkapan layar gambar. Folder `data/` hasil menjalankan aplikasi tidak disertakan.
- Jawaban Latihan 1: halaman konfirmasi boleh memakai GET karena hanya menampilkan data, sedangkan aksi yang mengubah data tetap lewat POST.
- Jawaban Latihan 2 dan 6: penyaringan data ada di Repository (`cari()`), pemotongan halaman ada di `utils/paginasi.py`, Controller hanya membaca parameter.
- Jawaban Latihan 3: jawaban JSON dipakai program lain (data terstruktur), jawaban HTML dipakai manusia (halaman untuk dibaca).
- Jawaban Latihan 4: filter didaftarkan di `create_app()` agar aturan format ada di satu tempat dan dapat diuji tanpa template.
