"""uji_program.py - pengujian sederhana tanpa pustaka tambahan.

Jalankan: python uji_program.py
Setiap fungsi uji_... berisi assert. Jika semua lulus, program aman
untuk dikembangkan lebih lanjut.
"""
from aturan import Bengkel
from kontrak import DAFTAR_LAYANAN, Layanan
from models import Motor


def motor(cc):
    return Motor("E 1234 AB", "Uji", cc)


def uji_kontrak_tidak_bisa_dibuat_object():
    try:
        Layanan("X", "Kontrak", 0)
    except TypeError:
        return
    raise AssertionError("Abstract class seharusnya menolak.")


def uji_polimorfisme_semua_layanan():
    # satu perulangan, tanpa if per jenis, untuk berbagai cc
    for cc in (110, 155, 250, 650):
        for layanan in DAFTAR_LAYANAN:
            biaya = layanan.biaya(motor(cc))
            assert isinstance(biaya, int) and biaya > 0, layanan.nama


def uji_biaya_berbeda_sesuai_motor():
    oli = DAFTAR_LAYANAN[0]
    assert oli.biaya(motor(110)) < oli.biaya(motor(250))


def uji_enkapsulasi_menolak_cc_salah():
    for salah in (0, 20, 5000, "125"):
        try:
            motor(salah)
        except ValueError:
            continue
        raise AssertionError(f"cc {salah!r} seharusnya ditolak.")


def uji_total_pesanan_sama_dengan_jumlah():
    bengkel = Bengkel("Uji", DAFTAR_LAYANAN)
    m = motor(155)
    pesanan = bengkel.buka_pesanan(m)
    for layanan in DAFTAR_LAYANAN:
        pesanan.tambah(layanan)
    harapan = sum(x.biaya(m) for x in DAFTAR_LAYANAN)
    assert pesanan.total() == harapan


def uji_layanan_ganda_ditolak():
    pesanan = Bengkel("Uji", DAFTAR_LAYANAN).buka_pesanan(motor(110))
    pesanan.tambah(DAFTAR_LAYANAN[0])
    try:
        pesanan.tambah(DAFTAR_LAYANAN[0])
    except ValueError:
        return
    raise AssertionError("Layanan ganda seharusnya ditolak.")


if __name__ == "__main__":
    daftar_uji = [f for nama, f in sorted(globals().items())
                  if nama.startswith("uji_") and callable(f)]
    gagal = 0
    for uji in daftar_uji:
        try:
            uji()
            print(f"[LULUS] {uji.__name__}")
        except AssertionError as e:
            gagal += 1
            print(f"[GAGAL] {uji.__name__}: {e}")
    lulus = len(daftar_uji) - gagal
    print(f"\n{lulus} dari {len(daftar_uji)} uji lulus.")
