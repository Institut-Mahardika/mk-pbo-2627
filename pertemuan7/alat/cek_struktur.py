"""cek_struktur.py - pemeriksa mandiri ketentuan teknis Tugas 2.

Cara pakai (dari folder pertemuan7):
    python alat/cek_struktur.py nama_folder_proyek

Alat ini hanya MEMBACA kode (modul ast), tidak menjalankannya.
Hasilnya petunjuk, bukan nilai. Nilai tetap ditentukan dosen.
"""
import ast
import sys
from pathlib import Path


def baca_proyek(folder):
    pohon = {}
    for berkas in sorted(Path(folder).glob("*.py")):
        if berkas.name.startswith(("uji_", "test_")):
            continue
        teks = berkas.read_text(encoding="utf-8")
        pohon[berkas.name] = (teks, ast.parse(teks, berkas.name))
    return pohon


def nama_dekorator(d):
    if isinstance(d, ast.Name):
        return d.id
    if isinstance(d, ast.Attribute):
        return d.attr
    return ""


def nama_basis(b):
    if isinstance(b, ast.Name):
        return b.id
    if isinstance(b, ast.Attribute):
        return b.attr
    return ""


def kumpulkan_class(pohon):
    semua = {}
    for nama_file, (_, tree) in pohon.items():
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                semua[node.name] = (nama_file, node)
    return semua


def method_abstrak(node):
    hasil = set()
    for item in node.body:
        if isinstance(item, ast.FunctionDef):
            dek = {nama_dekorator(d) for d in item.decorator_list}
            if "abstractmethod" in dek:
                hasil.add(item.name)
    return hasil


def method_milik(node):
    return {i.name for i in node.body if isinstance(i, ast.FunctionDef)}


def leluhur(nama, semua, jejak=None):
    """Daftar nama class induk (bertingkat) dari class tertentu."""
    jejak = jejak or []
    if nama not in semua:
        return jejak
    for b in semua[nama][1].bases:
        nb = nama_basis(b)
        if nb and nb not in jejak:
            jejak.append(nb)
            leluhur(nb, semua, jejak)
    return jejak


def panggil_super_init(fungsi):
    for n in ast.walk(fungsi):
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
                and n.func.attr == "__init__"
                and isinstance(n.func.value, ast.Call)
                and isinstance(n.func.value.func, ast.Name)
                and n.func.value.func.id == "super"):
            return True
    return False


def rantai_if_per_jenis(tree):
    """Cari if-elif panjang yang membandingkan jenis/teks."""
    temuan, dilewati = [], set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.If) or id(node) in dilewati:
            continue
        cabang, n = 0, node
        while isinstance(n, ast.If) and pola_jenis(n.test):
            cabang += 1
            dilewati.add(id(n))
            n = n.orelse[0] if len(n.orelse) == 1 else None
        if cabang >= 3:
            temuan.append(node.lineno)
    return temuan


def pola_jenis(test):
    if isinstance(test, ast.Call) and getattr(test.func, "id", "") \
            == "isinstance":
        return True
    if isinstance(test, ast.Compare) and len(test.comparators) == 1:
        kanan = test.comparators[0]
        return isinstance(kanan, ast.Constant) and \
            isinstance(kanan.value, str)
    return False


def periksa(folder):
    pohon = baca_proyek(folder)
    hasil = []

    def catat(lulus, teks, saran="", rinci=""):
        hasil.append((lulus, teks, saran, rinci))

    catat(len(pohon) >= 3, f"Jumlah file .py: {len(pohon)} (min. 3)",
          "Pisahkan data, aturan, tampilan, dan menu ke file berbeda.")

    semua = kumpulkan_class(pohon)
    abstrak = {}
    for nama, (_, node) in semua.items():
        basis = {nama_basis(b) for b in node.bases}
        if "ABC" in basis and method_abstrak(node):
            abstrak[nama] = method_abstrak(node)
    catat(bool(abstrak), "Abstract class (ABC + @abstractmethod): "
          + (", ".join(abstrak) or "belum ada"),
          "Buat class X(ABC) dengan minimal satu @abstractmethod.")

    for induk, wajib in abstrak.items():
        anak = [n for n in semua if n != induk
                and induk in leluhur(n, semua)]
        lengkap = []
        for n in anak:
            punya = set(method_milik(semua[n][1]))
            for lel in leluhur(n, semua):
                if lel in semua and lel not in abstrak:
                    punya |= method_milik(semua[lel][1])
            if wajib <= punya:
                lengkap.append(n)
        catat(len(lengkap) >= 3,
              f"Class anak lengkap dari {induk}: {len(lengkap)} (min. 3)",
              f"Minimal 3 class anak yang mengisi {', '.join(sorted(wajib))}.",
              ", ".join(lengkap))

    tanpa_super = []
    for nama, (_, node) in semua.items():
        if not node.bases or nama in abstrak:
            continue
        for item in node.body:
            if isinstance(item, ast.FunctionDef) \
                    and item.name == "__init__" \
                    and not panggil_super_init(item):
                basis = {nama_basis(b) for b in node.bases}
                if basis.intersection(semua):
                    tanpa_super.append(nama)
    catat(not tanpa_super, "Class anak memanggil super().__init__(): "
          + ("ya" if not tanpa_super else "belum: "
             + ", ".join(tanpa_super)),
          "Tambahkan super().__init__(...) di constructor class anak.")

    privat, properti, setter_valid = set(), 0, 0
    for _, tree in pohon.values():
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and \
                    node.attr.startswith("__") and \
                    not node.attr.endswith("__") and \
                    isinstance(node.value, ast.Name) and \
                    node.value.id == "self":
                privat.add(node.attr)
            if isinstance(node, ast.FunctionDef):
                dek = [nama_dekorator(d) for d in node.decorator_list]
                if "property" in dek:
                    properti += 1
                if "setter" in dek and any(
                        isinstance(x, ast.Raise) for x in ast.walk(node)):
                    setter_valid += 1
    catat(len(privat) >= 2, f"Attribute private (self.__x): "
          f"{len(privat)} (min. 2)", "Gunakan self.__nama untuk data.")
    catat(properti >= 2, f"@property: {properti} (min. 2)",
          "Akses attribute private lewat @property.")
    catat(setter_valid >= 1, f"Setter yang memvalidasi (raise): "
          f"{setter_valid} (min. 1)",
          "Tambahkan @x.setter yang raise ValueError bila nilai salah.")

    rantai = []
    for nama_file, (_, tree) in pohon.items():
        rantai += [f"{nama_file}:{b}" for b in rantai_if_per_jenis(tree)]
    catat(not rantai, "Rantai if-elif per jenis: "
          + ("tidak ditemukan" if not rantai else ", ".join(rantai)),
          "Ganti dengan method polimorfik di class anak.")

    ada_try = any(isinstance(n, ast.Try) for _, t in pohon.values()
                  for n in ast.walk(t))
    catat(ada_try, "Penanganan error try/except: "
          + ("ada" if ada_try else "belum ada"),
          "Bungkus pemanggilan menu dengan try/except.")

    panjang = [f"{f}:{i}" for f, (teks, _) in pohon.items()
               for i, baris in enumerate(teks.splitlines(), 1)
               if len(baris) > 79]
    catat(not panjang, f"Baris lebih dari 79 karakter: {len(panjang)}",
          "Pecah baris panjang (PEP 8). Contoh: " + ", ".join(panjang[:3]))
    return hasil


def main():
    folder = sys.argv[1] if len(sys.argv) > 1 else "."
    if not Path(folder).is_dir():
        print(f"Folder {folder} tidak ditemukan.")
        return
    hasil = periksa(folder)
    print(f"Pemeriksaan struktur: {Path(folder).resolve().name}")
    print("-" * 60)
    for lulus, teks, saran, rinci in hasil:
        print(f"[{'OK ' if lulus else 'CEK'}] {teks}")
        if rinci:
            print(f"      -> {rinci}")
        if not lulus:
            print(f"      saran: {saran}")
    jumlah_ok = sum(1 for h in hasil if h[0])
    print("-" * 60)
    print(f"{jumlah_ok} dari {len(hasil)} butir terpenuhi. "
          "Ini petunjuk, bukan nilai.")


if __name__ == "__main__":
    main()
