# controller/tiket_controller.py
# Controller pada pola MVC: menerima request, memanggil Model lewat
# Repository, lalu memilih View (template). Controller tidak membuka
# file, tidak memakai json, dan tidak memakai print maupun input.

from flask import (Blueprint, abort, current_app, flash, jsonify, redirect,
                   render_template, request, url_for)

from domain.models import KELAS, RUTE, Tiket, rupiah
from repo.tiket_repository import TiketTidakDitemukanError
from utils.paginasi import potong_halaman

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


@tiket_bp.route("/")
def daftar():
    q = request.args.get("q", "").strip()
    kelas = request.args.get("kelas", "").strip() or None      # Latihan 2
    hasil = repo().cari(q, kelas)
    halaman, hal, jumlah_hal = potong_halaman(
        hasil, request.args.get("hal", 1))                      # Latihan 6
    return render_template("tiket/daftar.html", daftar=halaman, q=q,
                           kelas_dipilih=kelas or "", kelas=list(KELAS),
                           hal=hal, jumlah_hal=jumlah_hal,
                           total=repo().total_pendapatan())


@tiket_bp.route("/tiket/baru", methods=["GET", "POST"])
def pesan():
    aksi = url_for("tiket.pesan")
    if request.method == "GET":
        return _form("Pesan Tiket", aksi, {}, "baru")
    nilai = request.form
    kode = nilai.get("rute", "")
    try:
        if kode not in RUTE:
            raise ValueError("Pilih rute yang tersedia")
        nama_rute, jarak = RUTE[kode]
        tiket = Tiket(repo().id_berikutnya(), nilai.get("nama", ""),
                      nama_rute, jarak, nilai.get("tanggal", ""),
                      nilai.get("kelas", ""))
        repo().tambah(tiket)
    except ValueError as e:
        flash(str(e), "galat")
        return _form("Pesan Tiket", aksi, nilai, "baru", 400)
    flash(f"Tiket {tiket.id_tiket} dipesan, "
          f"harga {rupiah(tiket.harga)}", "sukses")
    return redirect(url_for("tiket.detail", id_tiket=tiket.id_tiket))


@tiket_bp.route("/tiket/<id_tiket>")
def detail(id_tiket):
    try:
        tiket = repo().cari_id(id_tiket)
    except TiketTidakDitemukanError:
        abort(404)
    return render_template("tiket/detail.html", tiket=tiket,
                           riwayat=repo().audit.riwayat(tiket.id_tiket))


@tiket_bp.route("/tiket/<id_tiket>/ubah", methods=["GET", "POST"])
def ubah(id_tiket):
    try:
        tiket = repo().cari_id(id_tiket)
    except TiketTidakDitemukanError:
        abort(404)
    aksi = url_for("tiket.ubah", id_tiket=tiket.id_tiket)
    if request.method == "GET":
        nilai = {"nama": tiket.nama_penumpang, "rute": tiket.rute,
                 "tanggal": tiket.tanggal, "kelas": tiket.kelas}
        return _form("Ubah Tiket", aksi, nilai, "ubah")
    tanggal = request.form.get("tanggal", "").strip()
    kelas = request.form.get("kelas", "").strip()
    try:
        repo().ubah(tiket.id_tiket, tanggal or None, kelas or None)
    except ValueError as e:
        flash(str(e), "galat")
        nilai = {"nama": tiket.nama_penumpang, "rute": tiket.rute,
                 "tanggal": tanggal, "kelas": kelas}
        return _form("Ubah Tiket", aksi, nilai, "ubah", 400)
    flash(f"Tiket {tiket.id_tiket} diubah, "
          f"harga {rupiah(tiket.harga)}", "sukses")
    return redirect(url_for("tiket.detail", id_tiket=tiket.id_tiket))


@tiket_bp.route("/tiket/<id_tiket>/batalkan", methods=["POST"])
def batalkan(id_tiket):
    try:
        tiket = repo().hapus(id_tiket)
    except TiketTidakDitemukanError:
        abort(404)
    flash(f"Tiket {tiket.id_tiket} dibatalkan", "sukses")
    return redirect(url_for("tiket.daftar"))


@tiket_bp.route("/audit")
def periksa_audit():
    audit = repo().audit
    utuh, baris = audit.verifikasi()
    catatan = list(reversed(audit.baca()[-20:]))
    return render_template("audit.html", utuh=utuh, baris=baris,
                           catatan=catatan)


@tiket_bp.route("/tiket/<id_tiket>/konfirmasi-batal")
def konfirmasi_batal(id_tiket):
    """Latihan 1: halaman konfirmasi. Aman memakai GET karena hanya
    menampilkan, tidak mengubah data; perubahan tetap lewat POST."""
    try:
        tiket = repo().cari_id(id_tiket)
    except TiketTidakDitemukanError:
        abort(404)
    return render_template("tiket/konfirmasi_batal.html", tiket=tiket)


@tiket_bp.route("/api/tiket")
def api_tiket():
    """Latihan 3: seluruh tiket sebagai JSON (to_dict dari Pertemuan 10).

    Pengguna route ini adalah program lain (mesin), bukan manusia:
    jawabannya berupa data terstruktur, bukan halaman untuk dibaca.
    """
    return jsonify([t.to_dict() for t in repo().semua()])
