# p6_03_operator_overloading.py
# Polimorfisme operator: +, *, ==, <, dan print() bekerja pada
# object buatan sendiri melalui method khusus (dunder method).


class Rupiah:
    def __init__(self, nilai):
        if not isinstance(nilai, int):
            raise TypeError("Nilai rupiah harus bilangan bulat.")
        self.__nilai = nilai

    @property
    def nilai(self):
        return self.__nilai

    def __str__(self):                      # untuk print() dan f-string
        return f"Rp{self.__nilai:,}".replace(",", ".")

    def __repr__(self):                     # dipakai saat ada di list
        return f"Rupiah({self.__nilai})"

    def __add__(self, lain):                # self + lain
        if isinstance(lain, Rupiah):
            return Rupiah(self.__nilai + lain.nilai)
        if isinstance(lain, int):
            return Rupiah(self.__nilai + lain)
        return NotImplemented               # biarkan Python menolak

    def __radd__(self, lain):               # lain + self (dipakai sum)
        return self.__add__(lain)

    def __mul__(self, jumlah):              # self * jumlah
        if isinstance(jumlah, int):
            return Rupiah(self.__nilai * jumlah)
        return NotImplemented

    def __eq__(self, lain):                 # self == lain
        return isinstance(lain, Rupiah) and self.__nilai == lain.nilai

    def __lt__(self, lain):                 # self < lain (untuk sorted)
        return self.__nilai < lain.nilai


harga = [Rupiah(12000), Rupiah(8500), Rupiah(15000)]
print("Harga        :", harga)
print("Total (sum)  :", sum(harga))
print("Termurah     :", min(harga))
print("Urut (sorted):", sorted(harga))
print("Kopi x 3     :", Rupiah(5000) * 3)
print("Sama?        :", Rupiah(5000) == Rupiah(5000))

try:
    print(Rupiah(5000) + "lima ribu")
except TypeError as e:
    print("TypeError    :", e)
