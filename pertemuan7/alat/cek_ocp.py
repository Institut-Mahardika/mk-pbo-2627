"""cek_ocp.py - bukti Open/Closed: kode lama tidak ikut berubah.

Cara pakai (dari folder pertemuan7):
  1. Sebelum menambah fitur:  python alat/cek_ocp.py simpan PROYEK
  2. Tambahkan class baru (misalnya class anak keempat).
  3. Sesudahnya:              python alat/cek_ocp.py periksa PROYEK

Alat membuat "sidik jari" setiap class, fungsi, dan variabel
tingkat atas di semua file .py. Spasi dan komentar diabaikan.
"""
import ast
import hashlib
import json
import sys
from pathlib import Path

NAMA_SNAPSHOT = ".snapshot_ocp.json"


def sidik_jari(folder):
    hasil = {}
    for berkas in sorted(Path(folder).glob("*.py")):
        tree = ast.parse(berkas.read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, (ast.ClassDef, ast.FunctionDef)):
                nama = node.name
            elif isinstance(node, ast.Assign) and isinstance(
                    node.targets[0], ast.Name):
                nama = node.targets[0].id
            else:
                continue
            isi = ast.dump(node).encode()
            kunci = f"{berkas.name}::{nama}"
            hasil[kunci] = hashlib.sha256(isi).hexdigest()[:12]
    return hasil


def simpan(folder):
    data = sidik_jari(folder)
    (Path(folder) / NAMA_SNAPSHOT).write_text(
        json.dumps(data, indent=1), encoding="utf-8")
    print(f"Snapshot disimpan: {len(data)} bagian kode dicatat.")


def periksa(folder):
    lokasi = Path(folder) / NAMA_SNAPSHOT
    if not lokasi.exists():
        print("Snapshot belum ada. Jalankan perintah 'simpan' dulu.")
        return
    lama = json.loads(lokasi.read_text(encoding="utf-8"))
    baru = sidik_jari(folder)
    tambah = sorted(k for k in baru if k not in lama)
    ubah = sorted(k for k in baru if k in lama and baru[k] != lama[k])
    hapus = sorted(k for k in lama if k not in baru)
    tetap = len(lama) - len(ubah) - len(hapus)

    print(f"Kode lama TETAP  : {tetap} dari {len(lama)} bagian")
    print("Kode BARU        :", ", ".join(tambah) or "-")
    print("Kode lama DIUBAH :", ", ".join(ubah) or "-")
    print("Kode lama DIHAPUS:", ", ".join(hapus) or "-")
    if not ubah and not hapus:
        print("Kesimpulan: OCP terpenuhi, kode lama utuh.")
    elif not hapus and len(ubah) == 1 and \
            ubah[0].split("::")[1].isupper():
        print("Kesimpulan: OCP terpenuhi. Perubahan hanya pada")
        print(f"daftar pendaftaran {ubah[0]}.")
    else:
        print("Kesimpulan: ada kode lama yang berubah. Jelaskan di")
        print("laporan, atau rancang ulang agar cukup menambah class.")


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("simpan", "periksa"):
        print(__doc__)
        return
    perintah, folder = sys.argv[1], sys.argv[2]
    if perintah == "simpan":
        simpan(folder)
    else:
        periksa(folder)


if __name__ == "__main__":
    main()
