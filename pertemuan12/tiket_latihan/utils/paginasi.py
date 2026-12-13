# utils/paginasi.py
# Latihan 6: logika pemotongan daftar per halaman.
# Berada di lapisan Model/utilitas, bukan di Controller atau template,
# sehingga dapat diuji sendiri dan dipakai ulang oleh halaman lain.

PER_HALAMAN = 5


def potong_halaman(daftar, hal, per_halaman=PER_HALAMAN):
    """Kembalikan (isi halaman, nomor halaman sah, jumlah halaman)."""
    jumlah = max(1, -(-len(daftar) // per_halaman))
    try:
        hal = int(hal)
    except (TypeError, ValueError):
        hal = 1
    hal = min(max(hal, 1), jumlah)
    awal = (hal - 1) * per_halaman
    return daftar[awal:awal + per_halaman], hal, jumlah
