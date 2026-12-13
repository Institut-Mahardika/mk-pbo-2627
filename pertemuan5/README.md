# Pertemuan 5: Enkapsulasi dan Pewarisan (IF14-WA)

| File | Isi |
|------|-----|
| `p5_01` sampai `p5_06` | Kode praktik Bagian E sampai J modul |
| `civitas_cli/` | Aplikasi demonstrasi Bagian L, ditambah Latihan 3 (menu 7, Alumni) dan Tantangan (menu 8, AsistenPraktikum) |
| `latihan1_pengguna.py` | Latihan 1: Pengguna, Admin, Member |
| `latihan2_pegawai.py` | Latihan 2: lima kesalahan sudah diperbaiki, daftar ada di komentar atas file |

Jalankan: `python p5_02_pewarisan_dasar.py` atau `cd civitas_cli && python main.py` (butuh `tabulate`).

## Jawaban pertanyaan latihan

- **Latihan 3c:** `lihat_semua()` dan `ke_baris()` tidak berubah karena keduanya hanya memanggil `peran` dan `keterangan()` milik object. Python memilih versi milik class aslinya (polimorfisme), jadi Alumni cukup mengisi dua bagian itu.
- **Tantangan:** `naik_semester()` diwarisi dari Mahasiswa melalui rantai pewarisan (AsistenPraktikum, Mahasiswa, Civitas). Method itu memakai setter `semester` milik Mahasiswa, sehingga asisten otomatis ikut naik semester dan tetap dibatasi maksimal 14, tanpa ditulis ulang.

## Catatan Tugas 1

Tugas 1 (Bagian O) bersifat individu dan studi kasusnya ditentukan digit terakhir NIM masing-masing mahasiswa, jadi tidak dikerjakan di folder ini.
