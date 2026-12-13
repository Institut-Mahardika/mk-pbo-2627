# Pertemuan 10: CRUD dan Pola Repository/DataManager (IF14-WA)

| Folder | Isi |
|--------|-----|
| `katalog_v2/` | Live coding Bagian F: `BukuRepository` (abstract), `MemoriBukuRepository`, `JsonBukuRepository`, menu CRUD, `uji_repository.py` |
| `katalog_latihan/` | Latihan mandiri 1 sampai 4 (cari rentang tahun, ubah judul dan penulis, stok terbanyak, `CsvBukuRepository`) |
| `tugas3_tiket/` | Tugas Praktikum: TODO 1 sampai 11 selesai, `cek_crud.py` 14/14, `data.json` 5 tiket, folder `bukti/` |

Jalankan, misalnya: `cd tugas3_tiket && python cek_crud.py` atau `python main.py`; `cd katalog_latihan && python uji_repository.py`.

## Catatan

- `tugas3_tiket/cek_crud.py` disusun ulang dari Tabel 11 modul (14 uji) karena berkas resmi dari Kode Praktik Pertemuan 10 tidak disertakan. Jika dosen memiliki berkas resmi, cukup timpa berkas ini.
- `bukti/` berisi hasil pemeriksa dan dua sesi menu dalam bentuk teks, bukan tangkapan layar gambar.
- Jawaban Latihan 3: `terbanyak()` cukup ditulis di `BukuRepository` karena dibangun dari `semua()`, sehingga otomatis dimiliki setiap repository.
- Jawaban Latihan 4: `CsvBukuRepository` lulus `UJI_UMUM` tanpa mengubah `main.py`, bukti manfaat abstraksi.
- ID `TK-0001` tidak dipakai ulang setelah dibatalkan; tiket baru mendapat `TK-0006` karena `id_terakhir` disimpan di `data.json`.
- Logging dan audit trail baru dikerjakan di Pertemuan 11.
