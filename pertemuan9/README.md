# Pertemuan 9: File Handling dan Persistence Data (IF14-WA)

| Berkas | Isi |
|--------|-----|
| `p9_01` sampai `p9_11` | Kode praktik modul (p9_07 hanya sesi Python interaktif, tidak berupa file) |
| `katalog_buku/` | Studi kasus terpadu Bagian L (contoh asli, tidak diubah) |
| `katalog_latihan/` | Latihan mandiri 1 sampai 4: menu ubah stok, riwayat (mode `"a"`), ekspor CSV, kompatibilitas data lama (`kategori`) |
| `nilai_kuliah/` | Tugas Praktikum (dinilai): TODO 1 sampai 7 selesai, `uji_praktikum.py` 8/8, `data/nilai.json` 6 mata kuliah, `laporan/transkrip.txt` |
| `tugas3_tiket/` | Tugas 3 tahap Persiapan: `models.py` (Tiket, KelasKereta, Ekonomi, Bisnis, Eksekutif, `to_dict`/`from_dict`), `data.json` 5 tiket, `uji_round_trip.py` |

Jalankan, misalnya: `cd nilai_kuliah && python uji_praktikum.py` atau `cd katalog_latihan && python main.py`.

## Catatan

- Jawaban Latihan 2: mode `"w"` tidak cocok untuk riwayat karena mengosongkan file setiap dibuka, sehingga riwayat lama hilang. Mode `"a"` menambah di akhir.
- Jawaban Latihan 3: judul yang mengandung koma tetap satu kolom karena `csv.writer` memberi tanda kutip pada nilai tersebut.
- `NAMA` dan `NIM` di `nilai_kuliah/main.py` diisi data contoh (Contoh Mahasiswa, 2301010001). Mahasiswa mengisi identitas sendiri.
- Lab Interaktif (file HTML) tidak ikut disediakan di modul, jadi tidak dikerjakan. Repositori dan logging Tugas 3 dibahas di Pertemuan 10 dan 11.
