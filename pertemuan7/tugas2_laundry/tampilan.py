"""tampilan.py - semua format teks untuk layar (Single Responsibility).

Fungsi di sini hanya mengembalikan teks; print() ada di main.py.
"""


def rupiah(nilai):
    return f"Rp{nilai:,.0f}".replace(",", ".")


def daftar_layanan(daftar):
    baris = [f"{'Kode':<6}{'Layanan':<14}{'Estimasi':<10}Keterangan"]
    for lay in daftar:
        baris.append(f"{lay.kode:<6}{lay.nama:<14}"
                     f"{str(lay.hari_selesai) + ' hari':<10}"
                     f"{lay.keterangan()}")
    return "\n".join(baris)


def simulasi(daftar, cucian):
    baris = [f"Simulasi biaya untuk {cucian.berat_kg:g} kg:"]
    for lay in daftar:
        baris.append(f"  {lay.nama:<14}{rupiah(lay.biaya(cucian))}")
    return "\n".join(baris)


def struk(nota):
    garis = "-" * 34
    return "\n".join([
        f"{'LAUNDRY MAHASISWA':^34}",
        f"Nota   : {nota.nomor}",
        f"Nama   : {nota.cucian.pelanggan}",
        garis,
        f"{nota.layanan.nama} {nota.cucian.berat_kg:g} kg",
        f"Estimasi selesai: {nota.layanan.hari_selesai} hari",
        garis,
        f"{'TOTAL':<20}{rupiah(nota.biaya):>14}",
    ])


def daftar_riwayat(riwayat, pendapatan):
    if not riwayat:
        return "Belum ada transaksi."
    baris = [f"{n.nomor}  {n.cucian.pelanggan:<10}{n.layanan.nama:<14}"
             f"{rupiah(n.biaya):>10}" for n in riwayat]
    baris.append(f"Pendapatan: {rupiah(pendapatan)}")
    return "\n".join(baris)
