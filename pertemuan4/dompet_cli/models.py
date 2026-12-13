from datetime import datetime


def rupiah(angka):
    return f"Rp{angka:,}".replace(",", ".")


class PINSalahError(Exception):
    """Error khusus ketika PIN yang dimasukkan salah."""


class SaldoTidakCukupError(Exception):
    """Error khusus ketika saldo tidak mencukupi."""


class Transaksi:
    """Satu catatan transaksi. Isinya tidak bisa diubah."""

    def __init__(self, jenis, jumlah, keterangan):
        self.__waktu = datetime.now()
        self.__jenis = jenis
        self.__jumlah = jumlah
        self.__keterangan = keterangan

    @property
    def jenis(self):
        return self.__jenis

    @property
    def jumlah(self):
        return self.__jumlah

    def ke_baris(self):
        waktu = self.__waktu.strftime("%d-%m-%Y %H:%M")
        return [waktu, self.__jenis, rupiah(self.__jumlah), self.__keterangan]


class DompetDigital:
    MIN_TOP_UP = 10000
    MAKS_SALDO = 2000000
    MAKS_SALAH_PIN = 3

    def __init__(self, nim, nama, pin):
        self.__nim = nim
        self.nama = nama  # lewat setter (validasi)
        self.__pin = self.__validasi_pin(pin)
        self.__saldo = 0
        self.__salah_pin = 0
        self.__riwayat = []

    # ---------- property ----------
    @property
    def nim(self):
        return self.__nim

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        if not nilai.strip():
            raise ValueError("Nama tidak boleh kosong.")
        self.__nama = nilai.strip().title()

    @property
    def saldo(self):
        return self.__saldo

    @property
    def terblokir(self):
        return self.__salah_pin >= self.MAKS_SALAH_PIN

    @property
    def riwayat(self):
        return tuple(self.__riwayat)

    # ---------- method private (hanya untuk dalam class) ----------
    def __validasi_pin(self, pin):
        if not (pin.isdigit() and len(pin) == 6):
            raise ValueError("PIN harus 6 digit angka.")
        return pin

    def __cek_pin(self, pin):
        if self.terblokir:
            raise PINSalahError("Dompet terblokir. Hubungi admin.")
        if pin != self.__pin:
            self.__salah_pin += 1
            sisa = self.MAKS_SALAH_PIN - self.__salah_pin
            raise PINSalahError(f"PIN salah. Sisa percobaan: {sisa}.")
        self.__salah_pin = 0

    # ---------- method public ----------
    def top_up(self, jumlah):
        if jumlah < self.MIN_TOP_UP:
            batas = rupiah(self.MIN_TOP_UP)
            raise ValueError(f"Top up minimal {batas}.")
        if self.__saldo + jumlah > self.MAKS_SALDO:
            batas = rupiah(self.MAKS_SALDO)
            raise ValueError(f"Saldo maksimal {batas}.")
        self.__saldo += jumlah
        self.__riwayat.append(Transaksi("TOP UP", jumlah, "Top up"))

    def bayar(self, jumlah, pin, keterangan):
        self.__cek_pin(pin)
        if jumlah <= 0:
            raise ValueError("Jumlah bayar harus lebih dari 0.")
        if jumlah > self.__saldo:
            raise SaldoTidakCukupError(f"Saldo {rupiah(self.__saldo)} tidak cukup.")
        self.__saldo -= jumlah
        self.__riwayat.append(Transaksi("BAYAR", jumlah, keterangan))

    def ganti_pin(self, pin_lama, pin_baru):
        self.__cek_pin(pin_lama)
        self.__pin = self.__validasi_pin(pin_baru)
