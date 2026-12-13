"""tampilan.py - semua format teks untuk layar.

TODO 7: sesuaikan judul kolom dan format angka.
"""


def rupiah(nilai):
    return f"Rp{nilai:,.0f}".replace(",", ".")


def daftar_jenis(daftar):
    baris = [f"{j.kode:<6}{j.nama}" for j in daftar]
    return "\n".join(baris)


def daftar_riwayat(riwayat):
    if not riwayat:
        return "Belum ada riwayat."
    baris = [f"{i}. {d} - {j.nama}: {rupiah(h)}"
             for i, (d, j, h) in enumerate(riwayat, 1)]
    return "\n".join(baris)
