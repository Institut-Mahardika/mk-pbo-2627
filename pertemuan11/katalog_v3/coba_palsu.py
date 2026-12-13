# katalog_v3/coba_palsu.py
# Langkah 7: hash berantai membongkar pemalsuan jejak audit.

from pathlib import Path

from audit import JejakAudit

berkas = Path("data/demo_audit.jsonl")
berkas.parent.mkdir(exist_ok=True)
berkas.unlink(missing_ok=True)

audit = JejakAudit(berkas, aktor="rina")
audit.catat("TAMBAH", "buku", "B001", sesudah={"stok": 3})
audit.catat("UBAH", "buku", "B001",
            sebelum={"stok": 3}, sesudah={"stok": 2})
audit.catat("HAPUS", "buku", "B001", sebelum={"stok": 2})
print("Asli                  :", audit.verifikasi())

asli = berkas.read_text(encoding="utf-8")
baris = asli.splitlines()

# Pemalsu 1: mengubah isi baris 2 tanpa menyentuh hash
palsu = list(baris)
palsu[1] = palsu[1].replace('"stok": 2', '"stok": 20')
berkas.write_text("\n".join(palsu) + "\n", encoding="utf-8")
print("Isi baris 2 diubah    :", audit.verifikasi())

# Pemalsu 2: menghapus baris 2 supaya aksi UBAH hilang
palsu = [baris[0], baris[2]]
berkas.write_text("\n".join(palsu) + "\n", encoding="utf-8")
print("Baris 2 dihapus       :", audit.verifikasi())

# Pemalsu 3: memotong baris terakhir (kelemahan: tidak terdeteksi)
berkas.write_text("\n".join(baris[:2]) + "\n", encoding="utf-8")
print("Ujung file dipotong   :", audit.verifikasi())
