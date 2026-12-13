# p5_05_enkapsulasi_pewarisan.py
# Apa yang boleh dan tidak boleh diakses class anak dari class induk?


class Civitas:
    DOMAIN = "kampus.ac.id"                     # konstanta class

    def __init__(self, nama, nomor_induk):
        self.nama = nama
        self.__nomor_induk = nomor_induk          # private
        self._email = self._buat_email()          # protected

    @property
    def nomor_induk(self):
        return self.__nomor_induk

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        if not nilai.strip():
            raise ValueError("Nama tidak boleh kosong.")
        self.__nama = nilai.strip().title()

    def _buat_email(self):                        # method protected
        akun = ".".join(self.nama.lower().split())
        return f"{akun}@{self.DOMAIN}"


class Mahasiswa(Civitas):
    DOMAIN = "student.kampus.ac.id"             # override konstanta

    def __init__(self, nama, nim, prodi):
        super().__init__(nama, nim)
        self.prodi = prodi

    def kartu(self):
        print("  self.nama   (property) :", self.nama)
        print("  self._email (protected):", self._email)
        try:
            print("  self.__nama (private)  :", self.__nama)
        except AttributeError as e:
            print("  self.__nama (private)  : AttributeError")
            print("    ", e)


m = Mahasiswa("budi santoso", "2301010001", "Informatika")
print("Akses dari DALAM class anak:")
m.kartu()

print("Validasi milik induk tetap menjaga class anak:")
try:
    m.nama = ""
except ValueError as e:
    print("  Ditolak:", e)

c = Civitas("agus salim", "TK-017")
print("Email Civitas  :", c._email)
print("Email Mahasiswa:", m._email)
