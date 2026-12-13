class DompetDigital:
    biaya_admin = 1000  # class attribute (public)

    def __init__(self, pemilik, pin, saldo=0):
        self.pemilik = pemilik  # public
        self._kode = "DW-" + pemilik[:3].upper()  # protected
        self.__pin = pin  # private
        self.__saldo = saldo  # private

    def info(self):
        # Di DALAM class, semua attribute bebas diakses
        return f"{self.pemilik} ({self._kode}) saldo {self.__saldo}"


d = DompetDigital("Siti", "123456", 50000)

print("1.", d.info())
print("2. Public    :", d.pemilik)
print("3. Protected :", d._kode)  # bisa, tetapi tidak dianjurkan

try:
    print("4. Private   :", d.__saldo)
except AttributeError as e:
    print("4. Private   : AttributeError")
    print("  ", e)

print("5. Isi object yang sebenarnya:")
for nama, nilai in vars(d).items():
    print("  ", nama, "=", nilai)
