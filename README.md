<div align="center">

<img src="assets/banner.svg" alt="Praktik Pemrograman Berorientasi Objek, kelas IF14-WA" width="100%">

<br>

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.x-000000?style=flat-square&logo=flask&logoColor=white)
![Kelas](https://img.shields.io/badge/Kelas-IF14--WA-f59e0b?style=flat-square)
[![Lisensi](https://img.shields.io/badge/Lisensi-MIT-22c55e?style=flat-square)](LICENSE)

Kode praktik, latihan, dan tugas mata kuliah PBO, dari `class` pertama sampai aplikasi web yang siap di-deploy.

[Mulai cepat](#mulai-cepat) •
[Peta belajar](#peta-belajar) •
[Daftar pertemuan](#daftar-pertemuan) •
[Kolaborator](#kolaborator)

</div>

## Mulai cepat

```bash
git clone https://github.com/Institut-Mahardika/mk-pbo-2627.git
cd mk-pbo-2627

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cd pertemuan5/civitas_cli
python main.py
```

Mulai Pertemuan 12, proyek web memakai Flask. Pasang dependensinya dari folder proyek masing-masing:

```bash
cd pertemuan14/tiket_deploy
pip install -r requirements.txt
python cek_deploy.py
flask --app app run --debug --port 5001
```

> [!TIP]
> Jalankan setiap program dari dalam foldernya sendiri. Impor antar berkas (`from models import ...`) bergantung pada folder kerja.

## Peta belajar

```mermaid
flowchart LR
    subgraph A["Dasar OOP"]
        direction TB
        P3["P3<br>Class dan object"] --> P4["P4<br>Enkapsulasi"] --> P5["P5<br>Pewarisan"] --> P6["P6<br>Polimorfisme dan SOLID"] --> P7["P7<br>Mini project"]
    end
    subgraph B["Data"]
        direction TB
        P9["P9<br>File dan JSON"] --> P10["P10<br>CRUD dan Repository"] --> P11["P11<br>Logging dan audit"]
    end
    subgraph C["Web"]
        direction TB
        P12["P12<br>Flask dan MVC"] --> P13["P13<br>Login dan RBAC"] --> P14["P14<br>Deployment"]
    end
    A --> B --> C
```

## Daftar pertemuan

| Pertemuan | Topik | Yang bisa dicoba |
|:---:|---|---|
| [3](pertemuan3/) | Dasar class, object, dan empat pilar OOP | `p3_01` sampai `p3_06` |
| [4](pertemuan4/) | Enkapsulasi dan `@property` | `dompet_cli` |
| [5](pertemuan5/) | Pewarisan dan `super()` | `civitas_cli` |
| [6](pertemuan6/) | Polimorfisme, abstraksi, SRP, OCP | `kasir_cli` |
| [7](pertemuan7/) | Mini project Tugas 2 | `contoh_bengkel`, `tugas2_laundry` |
| [9](pertemuan9/) | File handling dan persistence | `katalog_buku`, `nilai_kuliah` |
| [10](pertemuan10/) | CRUD dan pola Repository | `katalog_v2`, `tugas3_tiket` |
| [11](pertemuan11/) | Logging dan audit trail berantai hash | `katalog_v3`, `tugas3_tiket` |
| [12](pertemuan12/) | Web dengan Flask dan MVC | `katalog_v4`, `tiket_web` |
| [13](pertemuan13/) | Session, login, dan RBAC | `katalog_v5`, `tiket_auth` |
| [14](pertemuan14/) | Deployment aplikasi Flask | `katalog_v6`, `tiket_deploy` |

Folder [perpustakaan_cli](perpustakaan_cli/) berisi contoh tambahan: katalog perpustakaan berbasis CLI.

## Dua studi kasus yang terus tumbuh

Mulai Pertemuan 10, dua aplikasi dikembangkan bertahap. Bandingkan foldernya antar pertemuan untuk melihat apa yang berubah.

| Tahap | Katalog Buku (live coding) | Pemesanan Tiket (tugas) |
|---|---|---|
| CRUD | `katalog_v2` | `tugas3_tiket` (P10) |
| Logging | `katalog_v3` | `tugas3_tiket` (P11) |
| Web | `katalog_v4` | `tiket_web` |
| Autentikasi | `katalog_v5` | `tiket_auth` |
| Deployment | `katalog_v6` | `tiket_deploy` |

## Memeriksa hasil

Folder tugas menyertakan skrip pemeriksa. Contoh, dari folder utama repo:

| Perintah | Jumlah uji |
|---|:---:|
| `cd pertemuan9/nilai_kuliah && python uji_praktikum.py` | 8 |
| `cd pertemuan10/tugas3_tiket && python cek_crud.py` | 14 |
| `cd pertemuan11/tugas3_tiket && python cek_log.py` | 21 |
| `cd pertemuan12/tiket_web && python cek_web.py` | 26 |
| `cd pertemuan13/tiket_auth && python cek_auth.py` | 35 |
| `cd pertemuan14/tiket_deploy && python cek_deploy.py` | 45 |

<details>
<summary><b>Catatan tentang skrip pemeriksa</b></summary>

<br>

Skrip `cek_*.py` pada Pertemuan 10 sampai 14 disusun ulang dari tabel uji di modul karena berkas resminya tidak disertakan. Rinciannya ada di README tiap pertemuan.

</details>

## Kolaborator

<table>
  <tr>
    <td align="center" width="160">
      <a href="https://github.com/ahmadngiliyun00">
        <img src="https://github.com/ahmadngiliyun00.png?size=160" width="80" alt="Avatar ahmadngiliyun00"><br>
        <sub><b>@ahmadngiliyun00</b></sub>
      </a>
    </td>
    <td align="center" width="160">
      <a href="https://github.com/koboibdg">
        <img src="https://github.com/koboibdg.png?size=160" width="80" alt="Avatar koboibdg"><br>
        <sub><b>@koboibdg</b></sub>
      </a>
    </td>
    <td align="center" width="160">
      <a href="https://github.com/zihunn">
        <img src="https://github.com/zihunn.png?size=160" width="80" alt="Avatar zihunn"><br>
        <sub><b>@zihunn</b></sub>
      </a>
    </td>
  </tr>
</table>

Menemukan kesalahan atau punya perbaikan? Buka [issue](https://github.com/Institut-Mahardika/mk-pbo-2627/issues) atau kirim pull request.

## Lisensi

Kode di repo ini dirilis dengan [Lisensi MIT](LICENSE). Modul kuliah yang menjadi rujukan tidak termasuk dalam lisensi ini.
