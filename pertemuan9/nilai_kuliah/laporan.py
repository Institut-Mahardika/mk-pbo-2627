# nilai_kuliah/laporan.py
# Ekspor transkrip nilai ke file teks.

from pathlib import Path

from models import hitung_ipk


def ekspor_transkrip(daftar, lokasi, nama, nim):
    """Tulis transkrip ke file teks, kembalikan path-nya."""
    lokasi = Path(lokasi)
    lokasi.parent.mkdir(parents=True, exist_ok=True)
    total_sks = sum(mk.sks for mk in daftar)
    baris = [
        "TRANSKRIP NILAI SEMENTARA",
        f"Nama: {nama}",
        f"NIM: {nim}",
        "",
    ]
    baris.extend(str(mk) for mk in daftar)
    baris.append("")
    baris.append(f"Total SKS: {total_sks}")
    baris.append(f"IPK: {hitung_ipk(daftar):.2f}")
    lokasi.write_text("\n".join(baris) + "\n", encoding="utf-8")
    return lokasi
