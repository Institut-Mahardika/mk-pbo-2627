def rupiah(angka):
    return f"Rp{angka:,}".replace(",", ".")


class DompetDigital:
    def __init__(self, pemilik, pin):
        self.__pemilik = pemilik
        self.__pin = pin
        self.__saldo = 0

    # ----- getter: hanya membaca -----
    def get_pemilik(self):
        return self.__pemilik

    def get_saldo(self):
        return self.__saldo

    # ----- setter: mengubah, tetapi diperiksa dulu -----
    def set_pin(self, pin_lama, pin_baru):
        if pin_lama != self.__pin:
            print("Gagal: PIN lama salah.")
            return
        if not (pin_baru.isdigit() and len(pin_baru) == 6):
            print("Gagal: PIN baru harus 6 digit angka.")
            return
        self.__pin = pin_baru
        print("PIN berhasil diganti.")

    # ----- method yang mengubah saldo secara terkontrol -----
    def top_up(self, jumlah):
        if jumlah < 10000:
            print("Gagal: top up minimal Rp10.000.")
            return
        self.__saldo += jumlah
        print(f"Top up {rupiah(jumlah)} berhasil.")

    def bayar(self, jumlah, pin):
        if pin != self.__pin:
            print("Gagal: PIN salah.")
        elif jumlah > self.__saldo:
            print("Gagal: saldo tidak cukup.")
        else:
            self.__saldo -= jumlah
            print(f"Bayar {rupiah(jumlah)} berhasil.")


d = DompetDigital("Siti", "123456")
d.top_up(5000)
d.top_up(50000)
d.bayar(80000, "123456")
d.bayar(20000, "000000")
d.bayar(20000, "123456")
print("Saldo", d.get_pemilik(), ":", rupiah(d.get_saldo()))
d.set_pin("123456", "12ab")
d.set_pin("123456", "654321")
