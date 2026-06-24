from flask import Flask, request, jsonify, render_template, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from datetime import datetime
import os

base_dir = os.path.dirname(os.path.abspath(__file__))
app = Flask(__name__, template_folder=os.path.join(base_dir, 'templates'))
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{os.path.join(base_dir, 'instance', 'qc.db')}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

UPLOAD_FOLDER = os.path.join(base_dir, 'static', 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

db = SQLAlchemy(app)

# =====================
# DATABASE MODELS
# =====================
class UserAccount(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)

class Kedatangan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    supplier = db.Column(db.String(100))
    jumlah_datang = db.Column(db.Integer)
    jumlah_reject = db.Column(db.Integer)
    tanggal = db.Column(db.String(20))

class ExpiredBatchCheck(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama_barang = db.Column(db.String(100))
    tanggal_produksi = db.Column(db.String(20))
    kode_batch = db.Column(db.String(50))
    expired_date = db.Column(db.String(20))
    foto_bukti = db.Column(db.String(200))
    status_validasi = db.Column(db.String(20), default='Pending')

class RetainProduksi6Bulan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tahun = db.Column(db.String(4))
    kuartal = db.Column(db.String(2))
    tanggal_release = db.Column(db.String(20))
    kode_barang = db.Column(db.String(50))
    nama_barang = db.Column(db.String(100))
    no_lot = db.Column(db.String(50))
    tanggal_produksi = db.Column(db.String(20))
    qty_rilis = db.Column(db.Integer)
    qty_sampel = db.Column(db.Integer)
    lokasi_penyimpanan = db.Column(db.String(100))
    faktor_rasa = db.Column(db.String(50))
    faktor_aroma = db.Column(db.String(50))
    faktor_tekstur = db.Column(db.String(50))
    suhu_simpan = db.Column(db.String(20))
    penampakan = db.Column(db.String(100))
    tanggal_analisa = db.Column(db.String(20))
    status_akhir = db.Column(db.String(20))

class RetainProduksiMasaSimpan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tahun = db.Column(db.String(4))
    kuartal = db.Column(db.String(2))
    tanggal_release = db.Column(db.String(20))
    kode_barang = db.Column(db.String(50))
    nama_barang = db.Column(db.String(100))
    no_lot = db.Column(db.String(50))
    tanggal_produksi = db.Column(db.String(20))
    qty_rilis = db.Column(db.Integer)
    qty_sampel = db.Column(db.Integer)
    lokasi_penyimpanan = db.Column(db.String(100))
    faktor_rasa = db.Column(db.String(50))
    faktor_aroma = db.Column(db.String(50))
    faktor_tekstur = db.Column(db.String(50))
    suhu_simpan = db.Column(db.String(20))
    penampakan = db.Column(db.String(100))
    tanggal_analisa = db.Column(db.String(20))
    status_akhir = db.Column(db.String(20))

class RetainKedatangan(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tahun = db.Column(db.String(4))
    kuartal = db.Column(db.String(2))
    tanggal_kedatangan = db.Column(db.String(20))
    no_po = db.Column(db.String(50))
    kode_barang = db.Column(db.String(50))
    nama_barang = db.Column(db.String(100))
    expired = db.Column(db.String(20))
    qty_datang = db.Column(db.Integer)
    qty_sampel = db.Column(db.Integer)
    lokasi_penyimpanan = db.Column(db.String(100))

class RetainTrial(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    tahun = db.Column(db.String(4))
    kuartal = db.Column(db.String(2))
    tanggal_produksi = db.Column(db.String(20))
    nama_produk = db.Column(db.String(100))
    batch_produk = db.Column(db.String(50))
    qty_sampel = db.Column(db.Integer)
    tanggal_pengecekan = db.Column(db.String(20))
    lokasi_penyimpanan = db.Column(db.String(100))

class CekMutu(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    no_batch = db.Column(db.String(50))
    tanggal_produksi = db.Column(db.String(20))
    kode_barang = db.Column(db.String(50))
    nama_produk = db.Column(db.String(100))
    proses = db.Column(db.String(20))
    jam_input_produksi = db.Column(db.String(20))
    jam_approval_qc = db.Column(db.String(20))
    lama_waktu_menit = db.Column(db.Float)
    listrik_kwh = db.Column(db.Float)
    status_approval = db.Column(db.String(20), default='Pending')

class RilisProduk(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    no_batch = db.Column(db.String(50))
    tanggal_produksi = db.Column(db.String(20))
    kode_barang = db.Column(db.String(50))
    nama_produk = db.Column(db.String(100))
    jumlah_produk = db.Column(db.Integer)
    jam_input_produksi = db.Column(db.String(20))
    jam_approval_qc = db.Column(db.String(20))
    lama_waktu_menit = db.Column(db.Float)
    status_approval = db.Column(db.String(20), default='Pending')

class AbsensiMagang(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(100))
    tanggal = db.Column(db.String(20))
    jam_masuk = db.Column(db.String(20))
    tanggal_pulang = db.Column(db.String(20))
    jam_pulang = db.Column(db.String(20))
    foto_bukti = db.Column(db.String(200))

PASSWORD_QC_KHUSUS = "indokopi2026"

# =====================
# INSIALISASI AKUN DEFAULT
# =====================
def init_default_users():
    default_usernames = ["2026231308", "202341128", "2025231251", "202531259", "PKL"]
    for u in default_usernames:
        existing = UserAccount.query.filter_by(username=u).first()
        if not existing:
            new_user = UserAccount(username=u, password="123")
            db.session.add(new_user)
    db.session.commit()

# =====================
# ROUTES
# =====================
@app.route("/")
def home():
    error_msg = request.args.get('error')
    success_msg = request.args.get('success')
    return render_template("login.html", error=error_msg, success=success_msg)

@app.route("/login", methods=["POST"])
def login_web():
    username = request.form.get("username")
    password = request.form.get("password")
    
    user = UserAccount.query.filter_by(username=username).first()
    if user and user.password == password:
        return redirect(url_for("dashboard"))
        
    return redirect(url_for("home", error="Username atau Password Salah!"))

@app.route("/ubah_password", methods=["POST"])
def ubah_password():
    username = request.form.get("username")
    password_lama = request.form.get("password_lama")
    password_baru = request.form.get("password_baru")
    
    user = UserAccount.query.filter_by(username=username).first()
    if user and user.password == password_lama:
        user.password = password_baru
        db.session.commit()
        return redirect(url_for("home", success="Password Berhasil Diubah! Silakan Login."))
        
    return redirect(url_for("home", error="Gagal Ubah Password! Verifikasi Akun Salah."))

@app.route("/dashboard")
def dashboard():
    data_kedatangan = Kedatangan.query.all()
    data_expired = ExpiredBatchCheck.query.all()
    data_cek_mutu = CekMutu.query.all()
    data_rilis = RilisProduk.query.all()
    data_absensi = AbsensiMagang.query.all()
    
    supplier_list = list(set([k.supplier for k in data_kedatangan]))
    supplier_data_map = {}
    for sup in supplier_list:
        items = Kedatangan.query.filter_by(supplier=sup).all()
        total_datang = sum([i.jumlah_datang for i in items])
        total_reject = sum([i.jumlah_reject for i in items])
        supplier_data_map[sup] = {"datang": total_datang, "reject": total_reject}
        
    total_datang = sum([k.jumlah_datang for k in data_kedatangan])
    total_reject = sum([k.jumlah_reject for k in data_kedatangan])
    
    trend_labels = [k.tanggal for k in data_kedatangan]
    trend_datang = [k.jumlah_datang for k in data_kedatangan]
    trend_reject = [k.jumlah_reject for k in data_kedatangan]

    sel_tahun = request.args.get("tahun", "2026")
    sel_kuartal = request.args.get("kuartal", "Q1")

    retain_p_6m = RetainProduksi6Bulan.query.filter_by(tahun=sel_tahun, kuartal=sel_kuartal).all()
    retain_p_ms = RetainProduksiMasaSimpan.query.filter_by(tahun=sel_tahun, kuartal=sel_kuartal).all()
    retain_k = RetainKedatangan.query.filter_by(tahun=sel_tahun, kuartal=sel_kuartal).all()
    retain_t = RetainTrial.query.filter_by(tahun=sel_tahun, kuartal=sel_kuartal).all()

    return render_template(
        "dashboard.html",
        kedatangan=data_kedatangan,
        supplier_data_map=supplier_data_map,
        expired=data_expired,
        cek_mutu=data_cek_mutu,
        rilis=data_rilis,
        absensi=data_absensi,
        total_datang=total_datang,
        total_reject=total_reject,
        trend_labels=trend_labels,
        trend_datang=trend_datang,
        trend_reject=trend_reject,
        retain_p_6m=retain_p_6m,
        retain_p_ms=retain_p_ms,
        retain_k=retain_k,
        retain_t=retain_t,
        sel_tahun=sel_tahun,
        sel_kuartal=sel_kuartal,
        pwd_qc=PASSWORD_QC_KHUSUS
    )

@app.route("/add_kedatangan", methods=["POST"])
def add_kedatangan():
    supplier = request.form.get("supplier")
    jumlah_datang = int(request.form.get("jumlah_datang") or 0)
    jumlah_reject = int(request.form.get("jumlah_reject") or 0)
    tanggal = request.form.get("tanggal")

    if supplier and tanggal:
        baru = Kedatangan(supplier=supplier, jumlah_datang=jumlah_datang, jumlah_reject=jumlah_reject, tanggal=tanggal)
        db.session.add(baru)
        db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/add_expired", methods=["POST"])
def add_expired():
    nama_barang = request.form.get("nama_barang")
    tanggal_produksi = request.form.get("tanggal_produksi")
    kode_batch = request.form.get("kode_batch")
    expired_date = request.form.get("expired_date")
    file = request.files.get("foto_bukti")
    
    filename = ""
    if file and file.filename != '':
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

    if nama_barang and expired_date:
        baru = ExpiredBatchCheck(nama_barang=nama_barang, tanggal_produksi=tanggal_produksi, kode_batch=kode_batch, expired_date=expired_date, foto_bukti=filename, status_validasi='Pending')
        db.session.add(baru)
        db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/approve_expired/<int:id>")
def approve_expired(id):
    item = ExpiredBatchCheck.query.get_or_404(id)
    item.status_validasi = 'Approved'
    db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/add_retain_produksi_6m", methods=["POST"])
def add_retain_produksi_6m():
    baru = RetainProduksi6Bulan(
        tahun=request.form.get("tahun"), kuartal=request.form.get("kuartal"),
        tanggal_release=request.form.get("tanggal_release"), kode_barang=request.form.get("kode_barang"),
        nama_barang=request.form.get("nama_barang"), no_lot=request.form.get("no_lot"),
        tanggal_produksi=request.form.get("tanggal_produksi"), qty_rilis=int(request.form.get("qty_rilis") or 0),
        qty_sampel=int(request.form.get("qty_sampel") or 0), lokasi_penyimpanan=request.form.get("lokasi_penyimpanan"),
        faktor_rasa=request.form.get("faktor_rasa"), faktor_aroma=request.form.get("faktor_aroma"),
        faktor_tekstur=request.form.get("faktor_tekstur"), suhu_simpan=request.form.get("suhu_simpan"),
        penampakan=request.form.get("penampakan"), tanggal_analisa=request.form.get("tanggal_analisa"),
        status_akhir=request.form.get("status_akhir")
    )
    db.session.add(baru)
    db.session.commit()
    return redirect(url_for("dashboard", tahun=baru.tahun, kuartal=baru.kuartal))

@app.route("/add_retain_produksi_ms", methods=["POST"])
def add_retain_produksi_ms():
    baru = RetainProduksiMasaSimpan(
        tahun=request.form.get("tahun"), kuartal=request.form.get("kuartal"),
        tanggal_release=request.form.get("tanggal_release"), kode_barang=request.form.get("kode_barang"),
        nama_barang=request.form.get("nama_barang"), no_lot=request.form.get("no_lot"),
        tanggal_produksi=request.form.get("tanggal_produksi"), qty_rilis=int(request.form.get("qty_rilis") or 0),
        qty_sampel=int(request.form.get("qty_sampel") or 0), lokasi_penyimpanan=request.form.get("lokasi_penyimpanan"),
        faktor_rasa=request.form.get("faktor_rasa"), faktor_aroma=request.form.get("faktor_aroma"),
        faktor_tekstur=request.form.get("faktor_tekstur"), suhu_simpan=request.form.get("suhu_simpan"),
        penampakan=request.form.get("penampakan"), tanggal_analisa=request.form.get("tanggal_analisa"),
        status_akhir=request.form.get("status_akhir")
    )
    db.session.add(baru)
    db.session.commit()
    return redirect(url_for("dashboard", tahun=baru.tahun, kuartal=baru.kuartal))

@app.route("/add_retain_kedatangan", methods=["POST"])
def add_retain_kedatangan():
    baru = RetainKedatangan(
        tahun=request.form.get("tahun"), kuartal=request.form.get("kuartal"),
        tanggal_kedatangan=request.form.get("tanggal_kedatangan"), no_po=request.form.get("no_po"),
        kode_barang=request.form.get("kode_barang"), nama_barang=request.form.get("nama_barang"),
        expired=request.form.get("expired"), qty_datang=int(request.form.get("qty_datang") or 0),
        qty_sampel=int(request.form.get("qty_sampel") or 0), lokasi_penyimpanan=request.form.get("lokasi_penyimpanan")
    )
    db.session.add(baru)
    db.session.commit()
    return redirect(url_for("dashboard", tahun=baru.tahun, kuartal=baru.kuartal))

@app.route("/add_retain_trial", methods=["POST"])
def add_retain_trial():
    baru = RetainTrial(
        tahun=request.form.get("tahun"), kuartal=request.form.get("kuartal"),
        tanggal_produksi=request.form.get("tanggal_produksi"), nama_produk=request.form.get("nama_produk"),
        batch_produk=request.form.get("batch_produk"), qty_sampel=int(request.form.get("qty_sampel") or 0),
        tanggal_pengecekan=request.form.get("tanggal_pengecekan"), lokasi_penyimpanan=request.form.get("lokasi_penyimpanan")
    )
    db.session.add(baru)
    db.session.commit()
    return redirect(url_for("dashboard", tahun=baru.tahun, kuartal=baru.kuartal))

@app.route("/add_cek_mutu", methods=["POST"])
def add_cek_mutu():
    baru = CekMutu(
        no_batch=request.form.get("no_batch"),
        tanggal_produksi=request.form.get("tanggal_produksi"),
        kode_barang=request.form.get("kode_barang"),
        nama_produk=request.form.get("nama_produk"),
        proses=request.form.get("proses"),
        jam_input_produksi=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    db.session.add(baru)
    db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/approve_cek_mutu/<int:id>")
def approve_cek_mutu(id):
    item = CekMutu.query.get_or_404(id)
    item.jam_approval_qc = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    item.status_approval = 'Approved'
    
    t1 = datetime.strptime(item.jam_input_produksi, "%Y-%m-%d %H:%M:%S")
    t2 = datetime.strptime(item.jam_approval_qc, "%Y-%m-%d %H:%M:%S")
    delta = t2 - t1
    menit = delta.total_seconds() / 60.0
    item.lama_waktu_menit = round(menit, 2)
    
    jam = menit / 60.0
    item.listrik_kwh = round((500 * jam) / 1000.0, 4)
    
    db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/add_rilis", methods=["POST"])
def add_rilis():
    baru = RilisProduk(
        no_batch=request.form.get("no_batch"),
        tanggal_produksi=request.form.get("tanggal_produksi"),
        kode_barang=request.form.get("kode_barang"),
        nama_produk=request.form.get("nama_produk"),
        jumlah_produk=int(request.form.get("jumlah_produk") or 0),
        jam_input_produksi=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    db.session.add(baru)
    db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/approve_rilis/<int:id>")
def approve_rilis(id):
    item = RilisProduk.query.get_or_404(id)
    item.jam_approval_qc = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    item.status_approval = 'Approved'
    
    t1 = datetime.strptime(item.jam_input_produksi, "%Y-%m-%d %H:%M:%S")
    t2 = datetime.strptime(item.jam_approval_qc, "%Y-%m-%d %H:%M:%S")
    delta = t2 - t1
    item.lama_waktu_menit = round(delta.total_seconds() / 60.0, 2)
    
    db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/add_absensi", methods=["POST"])
def add_absensi():
    nama = request.form.get("nama")
    tanggal = request.form.get("tanggal")
    jam_masuk = request.form.get("jam_masuk")
    tanggal_pulang = request.form.get("tanggal_pulang")
    jam_pulang = request.form.get("jam_pulang")
    
    if nama and tanggal:
        baru = AbsensiMagang(nama=nama, tanggal=tanggal, jam_masuk=jam_masuk, tanggal_pulang=tanggal_pulang, jam_pulang=jam_pulang)
        db.session.add(baru)
        db.session.commit()
    return redirect(url_for("dashboard"))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        init_default_users()
    app.run(debug=True)