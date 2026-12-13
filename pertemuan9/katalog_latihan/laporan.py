# katalog_buku/laporan.py
# Ekspor katalog ke file teks (.txt) yang mudah dibaca manusia.

import csv
from datetime import datetime
from pathlib import Path


def ekspor_laporan(katalog, lokasi):
    """Tulis laporan katalog ke file teks, kembalikan path-nya."""
    lokasi = Path(lokasi)
    lokasi.parent.mkdir(parents=True, exist_ok=True)
    waktu = datetime.now().strftime("%d-%m-%Y %H:%M")
    total_stok = sum(b.stok for b in katalog)
    garis = "-" * 66

    with lokasi.open("w", encoding="utf-8") as f:
        f.write("LAPORAN KATALOG BUKU PERPUSTAKAAN KAMPUS\n")
        f.write(f"Dicetak: {waktu}\n")
        f.write(garis + "\n")
        f.write(f"{'Kode':<6} {'Judul':<26} {'Penulis':<20} "
                f"Tahun  Stok\n")
        f.write(garis + "\n")
        for buku in katalog:
            f.write(str(buku) + "\n")
        f.write(garis + "\n")
        f.write(f"Jumlah judul: {len(katalog)}, "
                f"total eksemplar: {total_stok}\n")
    return lokasi


def ekspor_csv(katalog, lokasi):
    """Latihan 3: tulis katalog ke CSV (judul berkoma tetap satu kolom)."""
    lokasi = Path(lokasi)
    lokasi.parent.mkdir(parents=True, exist_ok=True)
    with lokasi.open("w", encoding="utf-8", newline="") as f:
        penulis = csv.writer(f)
        penulis.writerow(["kode", "judul", "penulis", "tahun", "stok",
                          "kategori"])
        for b in katalog:
            penulis.writerow([b.kode, b.judul, b.penulis, b.tahun,
                              b.stok, b.kategori])
    return lokasi


def catat_riwayat(aksi, kode, lokasi):
    """Latihan 2: tambahkan satu baris riwayat di akhir file.

    Memakai mode "a" (append) agar riwayat lama tidak hilang. Mode "w"
    tidak cocok karena mengosongkan file setiap dibuka.
    """
    lokasi = Path(lokasi)
    lokasi.parent.mkdir(parents=True, exist_ok=True)
    waktu = datetime.now().strftime("%d-%m-%Y %H:%M")
    with lokasi.open("a", encoding="utf-8") as f:
        f.write(f"{waktu} {aksi} {kode}\n")
