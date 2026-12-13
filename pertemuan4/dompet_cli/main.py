from tabulate import tabulate
from models import DompetDigital, PINSalahError, SaldoTidakCukupError, rupiah


def input_angka(pesan):
    while True:
        try:
            return int(input(pesan))
        except ValueError:
            print("  Input harus berupa angka bulat.")


def lihat_saldo(dompet):
    print(f"  {dompet.nama} ({dompet.nim})")
    print(f"  Saldo: {rupiah(dompet.saldo)}")


def top_up(dompet):
    jumlah = input_angka("Jumlah top up: ")
    dompet.top_up(jumlah)
    print(f"  Top up berhasil. Saldo: {rupiah(dompet.saldo)}")


def bayar(dompet):
    keterangan = input("Bayar untuk  : ").strip() or "Pembayaran"
    jumlah = input_angka("Jumlah bayar : ")
    pin = input("PIN          : ")
    dompet.bayar(jumlah, pin, keterangan)
    print(f"  Pembayaran berhasil. Saldo: {rupiah(dompet.saldo)}")


def lihat_riwayat(dompet):
    data = [t.ke_baris() for t in dompet.riwayat]
    if not data:
        print("  Belum ada transaksi.")
        return
    header = ["Waktu", "Jenis", "Jumlah", "Keterangan"]
    print(tabulate(data, headers=header, tablefmt="simple"))


def ganti_pin(dompet):
    lama = input("PIN lama : ")
    baru = input("PIN baru : ")
    dompet.ganti_pin(lama, baru)
    print("  PIN berhasil diganti.")


def main():
    dompet = DompetDigital("2301010001", "siti aminah", "123456")
    menu = {
        "1": ("Lihat saldo", lihat_saldo),
        "2": ("Top up", top_up),
        "3": ("Bayar", bayar),
        "4": ("Riwayat transaksi", lihat_riwayat),
        "5": ("Ganti PIN", ganti_pin),
    }
    while True:
        print("\n=== Dompet Digital Kampus ===")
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
            menu[pilihan][1](dompet)
        except (ValueError, PINSalahError, SaldoTidakCukupError) as e:
            print(f"  Gagal: {e}")


if __name__ == "__main__":
    main()
