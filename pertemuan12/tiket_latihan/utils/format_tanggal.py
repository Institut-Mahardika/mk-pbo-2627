# utils/format_tanggal.py
# Latihan 4: filter Jinja tanggal_indonesia (2026-12-20 jadi 20 Desember 2026).
# Didaftarkan di create_app(), bukan ditulis di dalam template, agar
# aturan format berada di satu tempat dan dapat diuji tanpa template.

BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]


def tanggal_indonesia(teks):
    try:
        tahun, bulan, hari = str(teks).split("-")
        return f"{int(hari)} {BULAN[int(bulan) - 1]} {int(tahun)}"
    except (ValueError, IndexError):
        return str(teks)
