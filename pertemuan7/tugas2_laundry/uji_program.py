"""uji_program.py - pengujian sederhana tanpa pustaka tambahan.

Jalankan: python uji_program.py
"""
from aturan import Laundry
from kontrak import DAFTAR_LAYANAN, Layanan
from models import Cucian


def cucian(berat):
    return Cucian("Uji", berat)


def uji_kontrak_tidak_bisa_dibuat_object():
    try:
        Layanan("X", "Kontrak", 1)
    except TypeError:
        return
    raise AssertionError("Abstract class seharusnya menolak.")


def uji_polimorfisme_semua_layanan():
    for berat in (0.5, 1, 2.5, 20):
        for layanan in DAFTAR_LAYANAN:
            biaya = layanan.biaya(cucian(berat))
            assert isinstance(biaya, int) and biaya > 0, layanan.nama


def uji_biaya_berbeda_per_jenis():
    biaya = {lay.kode: lay.biaya(cucian(3)) for lay in DAFTAR_LAYANAN}
    assert biaya["L01"] == 18000
    assert biaya["L02"] == 24000
    assert biaya["L03"] == 36000


def uji_kilat_ada_minimal_tagihan():
    kilat = [lay for lay in DAFTAR_LAYANAN if lay.kode == "L03"][0]
    assert kilat.biaya(cucian(0.5)) == 24000


def uji_enkapsulasi_menolak_berat_salah():
    for salah in (0, -1, 21, "3"):
        try:
            cucian(salah)
        except ValueError:
            continue
        raise AssertionError(f"berat {salah!r} seharusnya ditolak.")


def uji_nama_kosong_ditolak():
    try:
        Cucian("  ", 2)
    except ValueError:
        return
    raise AssertionError("Nama kosong seharusnya ditolak.")


def uji_pendapatan_sama_dengan_jumlah_nota():
    toko = Laundry("Uji", DAFTAR_LAYANAN)
    for lay in DAFTAR_LAYANAN:
        toko.terima(cucian(2), lay)
    harapan = sum(lay.biaya(cucian(2)) for lay in DAFTAR_LAYANAN)
    assert toko.pendapatan() == harapan


def uji_kode_ganda_dan_bukan_layanan_ditolak():
    toko = Laundry("Uji", DAFTAR_LAYANAN)
    for salah, galat in ((DAFTAR_LAYANAN[0], ValueError),
                         ("bukan layanan", TypeError)):
        try:
            toko.daftarkan(salah)
        except galat:
            continue
        raise AssertionError("Seharusnya ditolak.")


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
