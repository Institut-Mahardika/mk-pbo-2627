# civitas_cli/main.py
# Aplikasi Data Civitas Kampus berbasis CLI.
# Jalankan dari dalam folder civitas_cli: python main.py

from tabulate import tabulate
from models import (Kampus, Mahasiswa, Dosen, Tendik, Alumni,
                    AsistenPraktikum)


def input_angka(pesan):
    while True:
        try:
            return int(input(pesan))
        except ValueError:
            print("  Input harus berupa angka bulat.")


def lihat_semua(kampus):
    data = [orang.ke_baris() for orang in kampus.anggota]
    header = ["Nomor Induk", "Nama", "Peran", "Keterangan"]
    print(tabulate(data, headers=header, tablefmt="simple"))
    rekap = ", ".join(f"{k} {v}" for k, v in
                      kampus.rekap_peran().items())
    print(f"  Jumlah: {len(data)} orang ({rekap})")


def tambah_mahasiswa(kampus):
    nama = input("Nama     : ")
    nim = input("NIM      : ")
    prodi = input("Prodi    : ")
    semester = input_angka("Semester : ")
    kampus.tambah(Mahasiswa(nama, nim, prodi, semester))
    print("  Mahasiswa berhasil ditambahkan.")


def tambah_dosen(kampus):
    nama = input("Nama     : ")
    nidn = input("NIDN     : ")
    bidang = input("Bidang   : ")
    sks = input_angka("Beban SKS: ")
    kampus.tambah(Dosen(nama, nidn, bidang, sks))
    print("  Dosen berhasil ditambahkan.")


def tambah_tendik(kampus):
    nama = input("Nama     : ")
    nip = input("NIP      : ")
    unit = input("Unit     : ")
    kampus.tambah(Tendik(nama, nip, unit))
    print("  Tendik berhasil ditambahkan.")


def tambah_alumni(kampus):
    nama = input("Nama        : ")
    nomor = input("Nomor induk : ")
    tahun = input_angka("Tahun lulus : ")
    kampus.tambah(Alumni(nama, nomor, tahun))
    print("  Alumni berhasil ditambahkan.")


def tambah_asisten(kampus):
    nama = input("Nama        : ")
    nim = input("NIM         : ")
    prodi = input("Prodi       : ")
    semester = input_angka("Semester    : ")
    mk = input("Mata kuliah : ")
    kampus.tambah(AsistenPraktikum(nama, nim, prodi, semester, mk))
    print("  Asisten praktikum berhasil ditambahkan.")


def cari(kampus):
    orang = kampus.cari(input("Nomor induk: "))
    print(" ", orang.perkenalan())             # versi milik class-nya


def naik_semester(kampus):
    orang = kampus.cari(input("NIM: "))
    if not isinstance(orang, Mahasiswa):
        raise ValueError(f"{orang.nama} bukan mahasiswa.")
    orang.naik_semester()
    print(f"  {orang.nama} sekarang semester {orang.semester}.")


def isi_data_awal(kampus):
    kampus.tambah(Mahasiswa("budi santoso", "2301010001",
                            "informatika", 3))
    kampus.tambah(Dosen("rina marlina", "DSN-001",
                        "Kecerdasan Buatan", 12))
    kampus.tambah(Tendik("agus salim", "TK-017", "baak"))


def main():
    kampus = Kampus("Kampus Contoh")
    isi_data_awal(kampus)
    menu = {
        "1": ("Lihat semua civitas", lihat_semua),
        "2": ("Tambah mahasiswa", tambah_mahasiswa),
        "3": ("Tambah dosen", tambah_dosen),
        "4": ("Tambah tendik", tambah_tendik),
        "5": ("Cari dan perkenalan", cari),
        "6": ("Naik semester", naik_semester),
        "7": ("Tambah alumni", tambah_alumni),
        "8": ("Tambah asisten praktikum", tambah_asisten),
    }
    while True:
        print("\n=== Data Civitas Kampus ===")
        for kunci, (judul, _) in menu.items():
            print(f"{kunci}. {judul}")
        print("0. Keluar")
        pilihan = input("Pilih menu: ").strip()
        if pilihan == "0":
            print("Terima kasih. Sampai jumpa!")
            break
        if pilihan not in menu:
            print("  Menu tidak tersedia.")
            continue
        try:
            menu[pilihan][1](kampus)
        except (ValueError, TypeError) as e:
            print(f"  Gagal: {e}")


if __name__ == "__main__":
    main()
