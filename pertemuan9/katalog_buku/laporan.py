# katalog_buku/laporan.py
# Ekspor katalog ke file teks (.txt) yang mudah dibaca manusia.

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
