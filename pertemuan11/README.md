# Pertemuan 11: Logging dan Audit Trail (IF14-WA)

| Folder | Isi |
|--------|-----|
| `katalog_v3/` | Live coding Bagian F: logging bertingkat, `RotatingFileHandler`, audit trail berantai hash, `coba_*.py`, `uji_log.py` (15 uji) |
| `katalog_latihan/` | Latihan mandiri 1 sampai 5 (format log, level dari lingkungan, filter data pribadi, `ringkasan()`, deteksi pemotongan audit) |
| `tugas3_tiket/` | Tugas Praktikum: TODO 1 sampai 11 selesai, `cek_log.py` 21/21, `cek_crud.py` tetap 14/14, `uji_crud.py` 4/4, plus `data.json`, `audit.jsonl`, `app.log`, `bukti/` |

Jalankan, misalnya: `cd tugas3_tiket && python cek_log.py`, `python cek_crud.py`, `python uji_crud.py`, `python main.py`; `cd katalog_v3 && python uji_log.py`.

## Catatan

- `cek_log.py` dan `cek_crud.py` disusun ulang dari Tabel 15 dan Tabel 11 modul karena berkas resmi dari Kode Praktik tidak disertakan. Jika dosen memiliki berkas resmi, cukup timpa berkas ini.
- `uji_log.py` pada `katalog_v3` disusun dari potongan di modul (penampung log dan satu contoh uji) menjadi 15 uji sesuai daftar hasil di modul.
- `bukti/` berisi keluaran pemeriksa dan dua sesi menu dalam bentuk teks, bukan tangkapan layar gambar.
- `app.log` dan `audit.jsonl` adalah hasil dua sesi nyata (petugas Dewi dan Rina). Verifikasi rantai audit: utuh.
- Jawaban Latihan 4: `ringkasan()` dibangun dari `baca()` di class `Audit`, sehingga otomatis tersedia pada `JejakAudit` dan `AuditKosong`.
- Latihan 5: pemotongan ujung file terdeteksi lewat berkas pendamping `.ujung`. Kelemahannya, pemalsu yang menguasai berkas itu dapat menyesuaikannya.
- Laporan PDF Tugas 3 belum dibuat (tahap Pelaporan setelah Pertemuan 11).
