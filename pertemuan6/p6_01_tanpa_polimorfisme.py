# p6_01_tanpa_polimorfisme.py
# Contoh MASALAH: satu fungsi menangani semua jenis pembayaran
# dengan if-elif. Setiap jenis baru memaksa fungsi ini diubah.


def biaya_admin(jenis, jumlah):
    if jenis == "tunai":
        return 0
    elif jenis == "transfer":
        return 2500
    elif jenis == "ewallet":
        return round(jumlah * 0.015)
    # jenis lain? fungsi ini harus dibuka dan diubah lagi


def cetak_struk(jenis, jumlah):
    admin = biaya_admin(jenis, jumlah)
    total = jumlah + admin
    print(f"{jenis:<9} admin {admin:>5}  total {total}")


for jenis in ["tunai", "transfer", "ewallet", "qris", "e-wallet"]:
    try:
        cetak_struk(jenis, 50000)
    except TypeError as e:
        print(f"{jenis:<9} GAGAL: {e}")

# Menambah "qris" berarti mengubah biaya_admin(), dan salah ketik
# nama jenis ("e-wallet") baru ketahuan saat program berjalan.
