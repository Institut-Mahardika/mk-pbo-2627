# uji_round_trip.py - uji sederhana tahap Persiapan Tugas 3.
# Jalankan: python uji_round_trip.py

import json
import tempfile
from pathlib import Path

from models import Bisnis, Eksekutif, Ekonomi, KelasKereta, Tiket


def uji_kelas_abstrak_tidak_bisa_dibuat():
    try:
        KelasKereta()
    except TypeError:
        return
    raise AssertionError("Abstract class seharusnya menolak.")


def uji_tarif_sesuai_tabel():
    assert Ekonomi().tarif(220) == 55000
    assert Bisnis().tarif(220) == 103000
    assert Eksekutif().tarif(220) == 162000
    assert Ekonomi().tarif(135) == 35000          # batas minimal


def uji_validasi_tiket():
    dasar = ("TK-0001", "Ani", "Cirebon - Purwokerto", 135,
             "2026-12-20", "Ekonomi")
    Tiket(*dasar)
    salah = [("nama kosong", {1: " "}), ("tanggal", {4: "20-12-2026"}),
             ("kelas", {5: "VIP"}), ("jarak", {3: 0})]
    for judul, ubah in salah:
        data = list(dasar)
        for indeks, nilai in ubah.items():
            data[indeks] = nilai
        try:
            Tiket(*data)
        except ValueError:
            continue
        raise AssertionError(f"{judul} seharusnya ditolak.")


def uji_harga_hanya_dibaca_dan_dihitung_ulang():
    tiket = Tiket("TK-0001", "Ani", "Cirebon - Jakarta Gambir", 220,
                  "2026-12-20", "Ekonomi")
    try:
        tiket.harga = 1
    except AttributeError:
        pass
    else:
        raise AssertionError("harga seharusnya read-only.")
    tiket.ubah_kelas("bisnis")
    assert tiket.kelas == "Bisnis" and tiket.harga == 103000


def uji_round_trip_dict_dan_json():
    with open(Path(__file__).with_name("data.json"),
              encoding="utf-8") as f:
        isi = json.load(f)
    asli = [Tiket.from_dict(d) for d in isi["tiket"]]
    assert len(asli) >= 5
    with tempfile.TemporaryDirectory() as folder:
        lokasi = Path(folder) / "uji.json"
        lokasi.write_text(
            json.dumps({"tiket": [t.to_dict() for t in asli]},
                       indent=2, ensure_ascii=False),
            encoding="utf-8")
        baca = json.loads(lokasi.read_text(encoding="utf-8"))
    ulang = [Tiket.from_dict(d) for d in baca["tiket"]]
    assert [t.to_dict() for t in ulang] == [t.to_dict() for t in asli]


if __name__ == "__main__":
    daftar = [f for n, f in sorted(globals().items())
              if n.startswith("uji_")]
    gagal = 0
    for uji in daftar:
        try:
            uji()
            print(f"[LULUS] {uji.__name__}")
        except AssertionError as e:
            gagal += 1
            print(f"[GAGAL] {uji.__name__}: {e}")
    print(f"\n{len(daftar) - gagal} dari {len(daftar)} uji lulus.")
