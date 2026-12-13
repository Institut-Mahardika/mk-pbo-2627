# Dokumentasi Tugas 2: Mini Project PBO "Laundry Mahasiswa"

Contoh pengerjaan Tugas 2 (Sub-CPMK-03) mengikuti kerangka Pertemuan 7. Tema: Sistem Laundry (tidak sama dengan contoh modul Bengkel, Civitas, Dompet, Perpustakaan, dan Kasir).

## 1. Deskripsi studi kasus

Laundry kampus menerima cucian per kilogram. Pelanggan memilih layanan (cuci kering, cuci setrika, cuci kilat, dan nanti jenis baru), sistem menghitung biaya, mencetak nota, dan mencatat pendapatan. Tiap layanan punya cara hitung sendiri, misalnya cuci kilat punya tagihan minimal 2 kg.

Empat pertanyaan penguji tema:
1. Apa yang punya banyak jenis? Layanan laundry.
2. Apa yang sama di semua jenis? Kode, nama, estimasi hari, dan kewajiban menghitung biaya.
3. Apa yang berbeda? Cara menghitung biaya dan keterangan tarif.
4. Apa yang mungkin bertambah? Layanan baru (contoh: cuci selimut).

## 2. Class diagram

```mermaid
classDiagram
    class Layanan {
        <<abstract>>
        -kode
        -nama
        -hari_selesai
        +biaya(cucian)* int
        +keterangan() str
    }
    Layanan <|-- CuciKering
    Layanan <|-- CuciSetrika
    Layanan <|-- CuciKilat
    Layanan <|-- CuciSelimut
    class Cucian {
        -pelanggan
        -berat_kg
    }
    class Nota {
        -nomor
        -cucian
        -layanan
        -biaya
    }
    class Laundry {
        -nama
        -katalog
        -riwayat
        +daftarkan(layanan)
        +terima(cucian, layanan) Nota
        +pendapatan() int
    }
    Laundry o-- Layanan
    Laundry *-- Nota
    Nota --> Cucian
    Nota --> Layanan
```

Relasi utama: `Laundry` memiliki banyak `Layanan` (agregasi) dan mencatat `Nota` (komposisi). Keempat class anak mewarisi `Layanan`.

## 3. Penerapan empat pilar

| Pilar | Lokasi kode | Bukti singkat | Penjelasan |
|-------|-------------|---------------|------------|
| Enkapsulasi | models.py, class Cucian | `self.__berat_kg` dan setter dengan `raise ValueError` | Berat dijaga 0,5 sampai 20 kg karena dipakai semua layanan untuk menghitung biaya. Nama kosong juga ditolak. |
| Pewarisan | kontrak.py, CuciKering dan lainnya | `super().__init__("L01", "Cuci Kering", 2)` | Kode, nama, dan estimasi hari dikelola sekali di `Layanan`. |
| Polimorfisme | aturan.py, `Laundry.terima()` | `biaya = layanan.biaya(cucian)` | Biaya dihitung tanpa mengetahui jenis layanan, tanpa if-elif per jenis. |
| Abstraksi | kontrak.py, class Layanan | `@abstractmethod def biaya(self, cucian)` | Layanan yang lupa mengisi `biaya()` langsung ditolak Python saat dibuat. |

Keempat pilar terintegrasi: `terima()` (polimorfisme) memanggil `biaya()` yang dijamin kontrak (abstraksi), memakai `berat_kg` yang sudah divalidasi (enkapsulasi), pada object yang mewarisi struktur `Layanan` (pewarisan).

## 4. Penerapan SRP

| File | Tanggung jawab | Berubah hanya jika |
|------|----------------|--------------------|
| models.py | Data cucian dan validasinya | Bentuk data berubah |
| kontrak.py | Kontrak dan jenis layanan | Ada layanan baru atau tarif berubah |
| aturan.py | Prosedur laundry: terima, catat, pendapatan | Prosedur kerja berubah |
| tampilan.py | Format teks nota dan tabel | Bentuk tampilan berubah |
| main.py | Menu CLI, input, try/except | Alur menu berubah |

`print()` dan `input()` hanya ada di main.py.

## 5. Bukti OCP

Langkah: simpan sidik jari dengan `python alat/cek_ocp.py simpan tugas2_laundry` saat program selesai, tambahkan layanan keempat, lalu `periksa`.

Kode yang ditambahkan (kontrak.py):

```python
class CuciSelimut(Layanan):             # BARU: class anak keempat
    def __init__(self):
        super().__init__("L04", "Cuci Selimut", 2)

    def biaya(self, cucian):
        return 30000 if cucian.berat_kg <= 3 else 45000

DAFTAR_LAYANAN = [CuciKering(), CuciSetrika(), CuciKilat(),
                  CuciSelimut()]
```

Hasil `cek_ocp.py periksa`:

```
Kode lama TETAP  : 29 dari 30 bagian
Kode BARU        : kontrak.py::CuciSelimut
Kode lama DIUBAH : kontrak.py::DAFTAR_LAYANAN
Kode lama DIHAPUS: -
Kesimpulan: OCP terpenuhi. Perubahan hanya pada
daftar pendaftaran kontrak.py::DAFTAR_LAYANAN.
```

aturan.py, tampilan.py, dan main.py tidak tersentuh, tetapi Cuci Selimut langsung muncul di semua menu.

## 6. Pengujian

Hasil `python alat/cek_struktur.py tugas2_laundry`:

```
Pemeriksaan struktur: tugas2_laundry
------------------------------------------------------------
[OK ] Jumlah file .py: 5 (min. 3)
[OK ] Abstract class (ABC + @abstractmethod): Layanan
[OK ] Class anak lengkap dari Layanan: 4 (min. 3)
      -> CuciKering, CuciSetrika, CuciKilat, CuciSelimut
[OK ] Class anak memanggil super().__init__(): ya
[OK ] Attribute private (self.__x): 11 (min. 2)
[OK ] @property: 11 (min. 2)
[OK ] Setter yang memvalidasi (raise): 2 (min. 1)
[OK ] Rantai if-elif per jenis: tidak ditemukan
[OK ] Penanganan error try/except: ada
[OK ] Baris lebih dari 79 karakter: 0
------------------------------------------------------------
10 dari 10 butir terpenuhi. Ini petunjuk, bukan nilai.
```

Hasil `python uji_program.py`:

```
[LULUS] uji_biaya_berbeda_per_jenis
[LULUS] uji_enkapsulasi_menolak_berat_salah
[LULUS] uji_kilat_ada_minimal_tagihan
[LULUS] uji_kode_ganda_dan_bukan_layanan_ditolak
[LULUS] uji_kontrak_tidak_bisa_dibuat_object
[LULUS] uji_nama_kosong_ditolak
[LULUS] uji_pendapatan_sama_dengan_jumlah_nota
[LULUS] uji_polimorfisme_semua_layanan

8 dari 8 uji lulus.
```

Uji manual menu (lihat `hasil_menu.txt`): huruf pada kolom berat, kode layanan salah, dan nomor nota salah, semuanya menampilkan pesan "Gagal: ..." dan program tidak berhenti.

## 7. Refleksi

- Kesulitan: menentukan apa yang menjadi kontrak. Solusinya memakai empat pertanyaan penguji tema, lalu menaruh cara hitung biaya di class anak.
- Hal yang menarik: menambah Cuci Selimut hanya perlu satu class dan satu entri daftar, dibuktikan oleh cek_ocp.py.
- Pengembangan: diskon pelanggan tetap sebagai method biasa `diskon()` di `Layanan` (bukan rantai if-elif), serta penyimpanan riwayat ke file.
