class Termometer:
    def __init__(self, lokasi, suhu):
        self.lokasi = lokasi
        self.suhu = suhu

    @property
    def suhu(self):
        return self.suhu

    @suhu.setter
    def suhu(self, nilai):
        if nilai < -50 or nilai > 60:
            raise ValueError("Suhu di luar jangkauan sensor.")
        self.suhu = nilai

    @property
    def fahrenheit():
        return self.__suhu * 9 / 5 + 32


t = Termometer("Lab Komputer", 27)
print(t.suhu, t.fahrenheit())
t.__suhu = 100
print("Suhu sekarang:", t.suhu)
