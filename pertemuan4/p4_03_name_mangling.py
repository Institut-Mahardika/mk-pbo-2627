class Akun:
    def __init__(self, saldo):
        self.__saldo = saldo  # tersimpan sebagai _Akun__saldo
        self._limit = 1000000  # protected: boleh dipakai anak

    def get_saldo(self):
        return self.__saldo


class AkunPremium(Akun):
    def __init__(self, saldo, poin):
        super().__init__(saldo)
        self.__saldo = poin  # TIDAK menimpa milik Akun

    def cek(self):
        print("Limit (protected)  :", self._limit)
        print("Saldo milik Akun   :", self.get_saldo())
        print("__saldo versi anak :", self.__saldo)


p = AkunPremium(50000, 120)
p.cek()
print("Isi object yang sebenarnya:")
for nama, nilai in vars(p).items():
    print("  ", nama, "=", nilai)
