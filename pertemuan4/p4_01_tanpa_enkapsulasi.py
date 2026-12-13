class DompetDigital:
    def __init__(self, pemilik, pin, saldo=0):
        self.pemilik = pemilik
        self.pin = pin
        self.saldo = saldo

    def bayar(self, jumlah):
        self.saldo -= jumlah
        print(f"Bayar {jumlah}. Sisa saldo: {self.saldo}")


dompet = DompetDigital("Siti", "123456", 50000)

dompet.bayar(80000)  # 1) saldo jadi minus, tidak dicegah
dompet.saldo = 99999999  # 2) siapa pun bisa "mencetak uang"
print("Saldo sekarang:", dompet.saldo)
print("PIN Siti:", dompet.pin)  # 3) data rahasia terlihat
dompet.saldo = "lima ribu"  # 4) tipe data salah tetap diterima
dompet.bayar(1000)  # program error di baris ini
