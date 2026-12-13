# kasir_cli/struk.py
# Tampilan: mengubah Transaksi menjadi teks struk.

from models import rupiah


class PencetakStruk:
    LEBAR = 36

    def buat(self, trx):
        garis = "-" * self.LEBAR
        baris = [
            "KOPERASI MAHASISWA".center(self.LEBAR),
            f"{trx.nomor}  {trx.waktu:%d-%m-%Y %H:%M}",
            garis,
        ]
        for barang, jumlah in trx.isi:
            harga = rupiah(barang.harga * jumlah)
            nama = barang.nama[:16]
            baris.append(f"{nama:<16} x{jumlah:<3}{harga:>14}")
        baris += [
            garis,
            f"{'Subtotal':<20}{rupiah(trx.subtotal):>16}",
            f"{'Admin ' + trx.metode:<20}{rupiah(trx.admin):>16}",
            f"{'TOTAL':<20}{rupiah(trx.total):>16}",
        ]
        return "\n".join(baris)
