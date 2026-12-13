# p6_02_polimorfisme.py
# Polimorfisme: satu perintah yang sama, perilaku berbeda
# sesuai jenis object yang menerimanya.


def rupiah(angka):
    tanda = "-" if angka < 0 else ""
    return f"{tanda}Rp{abs(angka):,}".replace(",", ".")


# --- 1. Polimorfisme yang sudah sering Anda pakai tanpa sadar ---
for data in ["PBO", [10, 20, 30], {"a": 1, "b": 2}]:
    print(f"len({data!r}) = {len(data)}")
print("3 + 4     =", 3 + 4)
print("'3' + '4' =", "3" + "4")


# --- 2. Polimorfisme lewat pewarisan dan method overriding ---
class Pembayaran:
    nama = "Pembayaran"

    def biaya_admin(self, jumlah):
        return 0

    def total(self, jumlah):
        return jumlah + self.biaya_admin(jumlah)

    def info(self, jumlah):
        admin = rupiah(self.biaya_admin(jumlah))
        total = rupiah(self.total(jumlah))
        return f"{self.nama:<14} admin {admin:>8}  total {total}"


class Tunai(Pembayaran):
    nama = "Tunai"                 # biaya_admin() memakai versi induk


class TransferBank(Pembayaran):
    nama = "Transfer Bank"

    def biaya_admin(self, jumlah):
        return 2500


class EWallet(Pembayaran):
    nama = "E-Wallet"

    def biaya_admin(self, jumlah):
        return round(jumlah * 0.015)


# --- 3. Duck typing: tidak mewarisi, tetapi punya method yang sama ---
class VoucherKampus:
    nama = "Voucher Kampus"

    def biaya_admin(self, jumlah):
        return -5000                # potongan harga

    def total(self, jumlah):
        return max(0, jumlah + self.biaya_admin(jumlah))

    def info(self, jumlah):
        admin = rupiah(self.biaya_admin(jumlah))
        total = rupiah(self.total(jumlah))
        return f"{self.nama:<14} admin {admin:>8}  total {total}"


print("Belanja Rp50.000 dibayar dengan:")
for metode in [Tunai(), TransferBank(), EWallet(), VoucherKampus()]:
    print(" ", metode.info(50000))     # satu baris, empat perilaku
