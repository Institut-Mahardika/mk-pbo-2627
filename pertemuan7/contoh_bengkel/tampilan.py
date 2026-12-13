"""tampilan.py - mengubah object menjadi teks untuk layar.

Tanggung jawab: format nota dan tabel.
Alasan berubah: hanya jika bentuk tampilan berubah.
"""
from tabulate import tabulate

from models import rupiah


class PencetakNota:
    LEBAR = 40

    def buat(self, pesanan, nama_bengkel):
        garis = "-" * self.LEBAR
        baris = [
            nama_bengkel.upper().center(self.LEBAR),
            f"{pesanan.nomor}  {pesanan.waktu:%d-%m-%Y %H:%M}",
            f"Motor: {pesanan.motor}",
            garis,
        ]
        for lay in pesanan.daftar_layanan:
            harga = rupiah(lay.biaya(pesanan.motor))  # polimorfik
            baris.append(f"{lay.nama:<24}{harga:>16}")
        baris += [
            garis,
            f"{'TOTAL':<24}{rupiah(pesanan.total()):>16}",
            f"Estimasi pengerjaan: {pesanan.total_menit()} menit",
        ]
        return "\n".join(baris)


def tabel_layanan(daftar):
    data = [[x.kode, x.nama, f"{x.menit} mnt"] for x in daftar]
    return tabulate(data, ["Kode", "Layanan", "Estimasi"])


def tabel_simulasi(daftar, motor):
    data = [[x.nama, rupiah(x.biaya(motor)), x.keterangan(motor)]
            for x in daftar]
    return tabulate(data, ["Layanan", "Biaya", "Keterangan"])


def tabel_riwayat(riwayat):
    data = [[p.nomor, p.motor.plat, len(p.daftar_layanan),
             rupiah(p.total())] for p in riwayat]
    return tabulate(data, ["Nomor", "Plat", "Layanan", "Total"])
