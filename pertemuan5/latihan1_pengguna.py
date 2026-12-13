# latihan1_pengguna.py
# Latihan 1: Pengguna Aplikasi (enkapsulasi + pewarisan).


class Pengguna:
    MIN_PASSWORD = 8

    def __init__(self, username, password):
        if not username.strip():
            raise ValueError("Username tidak boleh kosong.")
        if len(password) < self.MIN_PASSWORD:
            raise ValueError(
                f"Password minimal {self.MIN_PASSWORD} karakter.")
        self.__username = username.strip()
        self.__password = password        # private, tanpa getter

    @property
    def username(self):
        return self.__username            # read-only

    def ganti_password(self, lama, baru):
        if lama != self.__password:
            raise ValueError("Password lama salah.")
        if len(baru) < self.MIN_PASSWORD:
            raise ValueError(
                f"Password baru minimal {self.MIN_PASSWORD} karakter.")
        self.__password = baru

    def info(self):
        return f"@{self.username}"


class Admin(Pengguna):
    def __init__(self, username, password, hak_akses):
        super().__init__(username, password)
        self.__hak_akses = list(hak_akses)

    @property
    def hak_akses(self):
        return tuple(self.__hak_akses)    # salinan, tidak bisa diubah

    def info(self):
        return f"{super().info()} [Admin] hak akses: {', '.join(self.hak_akses)}"


class Member(Pengguna):
    def __init__(self, username, password):
        super().__init__(username, password)
        self.__poin = 0

    @property
    def poin(self):
        return self.__poin                # read-only

    def tambah_poin(self, jumlah):
        if jumlah <= 0:
            raise ValueError("Poin yang ditambahkan harus lebih dari 0.")
        self.__poin += jumlah

    def info(self):
        return f"{super().info()} [Member] poin: {self.poin}"


if __name__ == "__main__":
    admin = Admin("rina", "rahasia123", ["baca", "tulis", "hapus"])
    member = Member("budi", "passwordku")
    member.tambah_poin(50)

    for p in (admin, member):
        print(p.info())

    print("\n--- Uji kasus yang ditolak ---")
    kasus = [
        ("Password lama salah", lambda: admin.ganti_password("salah", "barubaru123")),
        ("Password baru terlalu pendek", lambda: member.ganti_password("passwordku", "pendek")),
        ("Poin nol", lambda: member.tambah_poin(0)),
        ("Poin negatif", lambda: member.tambah_poin(-5)),
        ("Username kosong", lambda: Member("  ", "passwordku")),
        ("Ubah poin langsung", lambda: setattr(member, "poin", 999)),
        ("Ubah hak akses tuple", lambda: admin.hak_akses.append("root")),
    ]
    for judul, aksi in kasus:
        try:
            aksi()
            print(f"{judul}: LOLOS (tidak seharusnya)")
        except (ValueError, AttributeError) as e:
            print(f"{judul}: ditolak ({e})")
