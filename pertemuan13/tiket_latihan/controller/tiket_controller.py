# controller/tiket_controller.py
# Controller tiket dengan kontrol akses (RBAC). Controller tidak
# membuka file, tidak memakai json, dan tidak memakai print maupun
# input. Aturan akses ditetapkan di sini, per route.

from flask import (Blueprint, abort, current_app, flash, g, redirect,
                   render_template, request, url_for)

from controller.keamanan import izin_wajib, login_wajib
from domain.models import KELAS, RUTE, Tiket, rupiah
from repo.tiket_repository import TiketTidakDitemukanError

tiket_bp = Blueprint("tiket", __name__)


def repo():
    """Repository milik aplikasi ini (disuntikkan oleh create_app)."""
    return current_app.config["REPO"]


def _form(judul, aksi, nilai, mode, status=200):
    """Render form yang sama untuk pesan dan ubah."""
    halaman = render_template("tiket/form.html", judul=judul,
                              aksi=aksi, nilai=nilai, mode=mode,
                              rute=RUTE, kelas=list(KELAS))
    return halaman, status


def _tiket_boleh_diakses(id_tiket, izin_semua):
    """Tiket yang diminta bila pengguna berhak. Selain itu 404.

    Berhak bila pengguna punya izin_semua, atau pemilik tiketnya.
    Tiket milik orang lain sengaja dijawab 404 (bukan 403) agar ID
    berurutan seperti TK-0001 tidak bisa dipakai untuk mengintip
    tiket yang ada.
    """
    try:
        tiket = repo().cari_id(id_tiket)
    except TiketTidakDitemukanError:
        abort(404)
    if (tiket.pemilik != g.pengguna.username
            and not g.pengguna.boleh(izin_semua)):
        abort(404)
    return tiket


@tiket_bp.route("/")
@login_wajib
def daftar():
    q = request.args.get("q", "").strip()
    daftar = repo().cari_nama(q) if q else repo().semua()
    if g.pengguna.boleh("tiket.lihat_semua"):
        judul_total = "Total pendapatan"
    else:
        daftar = [t for t in daftar if t.pemilik == g.pengguna.username]
        judul_total = "Total pembelian Anda"
    total = sum(t.harga for t in daftar)
    return render_template("tiket/daftar.html", daftar=daftar, q=q,
                           total=total, judul_total=judul_total)


@tiket_bp.route("/tiket/baru", methods=["GET", "POST"])
@izin_wajib("tiket.pesan")
def pesan():
    aksi = url_for("tiket.pesan")
    if request.method == "GET":
        return _form("Pesan Tiket", aksi, {}, "baru")
    nilai = request.form
    try:
        kode = nilai.get("rute", "")
        if kode not in RUTE:
            raise ValueError("Pilih rute yang tersedia")
        nama_rute, jarak = RUTE[kode]
        # Pemilik diambil dari pengguna yang login, bukan dari form.
        tiket = Tiket(repo().id_berikutnya(), nilai.get("nama", ""),
                      nama_rute, jarak, nilai.get("tanggal", ""),
                      nilai.get("kelas", ""),
                      pemilik=g.pengguna.username)
        repo().tambah(tiket)
    except ValueError as e:
        flash(str(e), "galat")
        return _form("Pesan Tiket", aksi, nilai, "baru", 400)
    flash(f"Tiket {tiket.id_tiket} dipesan, "
          f"harga {rupiah(tiket.harga)}", "sukses")
    return redirect(url_for("tiket.detail", id_tiket=tiket.id_tiket))


@tiket_bp.route("/tiket/<id_tiket>")
@login_wajib
def detail(id_tiket):
    tiket = _tiket_boleh_diakses(id_tiket, "tiket.lihat_semua")
    return render_template("tiket/detail.html", tiket=tiket,
                           riwayat=repo().audit.riwayat(tiket.id_tiket))


@tiket_bp.route("/tiket/<id_tiket>/ubah", methods=["GET", "POST"])
@izin_wajib("tiket.ubah")
def ubah(id_tiket):
    tiket = _tiket_boleh_diakses(id_tiket, "tiket.lihat_semua")
    aksi = url_for("tiket.ubah", id_tiket=tiket.id_tiket)
    if request.method == "GET":
        nilai = {"nama": tiket.nama_penumpang, "rute": tiket.rute,
                 "tanggal": tiket.tanggal, "kelas": tiket.kelas}
        return _form("Ubah Tiket", aksi, nilai, "ubah")
    try:
        tanggal = request.form.get("tanggal", "").strip() or None
        kelas = request.form.get("kelas", "").strip() or None
        tiket = repo().ubah(tiket.id_tiket, tanggal, kelas)
    except ValueError as e:
        flash(str(e), "galat")
        nilai = {"nama": tiket.nama_penumpang, "rute": tiket.rute,
                 "tanggal": request.form.get("tanggal", ""),
                 "kelas": request.form.get("kelas", "")}
        return _form("Ubah Tiket", aksi, nilai, "ubah", 400)
    flash(f"Tiket {tiket.id_tiket} diubah, "
          f"harga {rupiah(tiket.harga)}", "sukses")
    return redirect(url_for("tiket.detail", id_tiket=tiket.id_tiket))


@tiket_bp.route("/tiket/<id_tiket>/batalkan", methods=["POST"])
@login_wajib
def batalkan(id_tiket):
    tiket = _tiket_boleh_diakses(id_tiket, "tiket.batalkan_semua")
    repo().hapus(tiket.id_tiket)
    flash(f"Tiket {tiket.id_tiket} dibatalkan", "sukses")
    return redirect(url_for("tiket.daftar"))


@tiket_bp.route("/audit")
@izin_wajib("audit.lihat")
def periksa_audit():
    audit = repo().audit
    utuh, baris = audit.verifikasi()
    status = request.args.get("status", "").strip().upper()
    if status not in ("", "BERHASIL", "GAGAL"):
        status = ""
    catatan = list(reversed(audit.saring(status or None)[-20:]))
    return render_template("audit.html", utuh=utuh, baris=baris,
                           catatan=catatan, status=status)
