"""
Suite pengujian otomatis JusTips (sesuai PRD Bagian 16: Pengujian Fungsional, Keamanan, Integrasi).
Jalankan dengan: .venv/bin/pytest -v
"""
from datetime import date, timedelta
import pytest

from config import Config
from justtips import create_app
from justtips.extensions import db
from justtips.models import Order, Payment, Product, PurchaseRequest, Review, User, VendorProfile
from justtips.seed import seed_database


class TestConfig(Config):
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SKIP_AUTO_COMPLETE = False


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        seed_database()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def _login(client, email, password="password123", tab="buyer"):
    return client.post(
        "/masuk",
        data={"identifier": email, "password": password, "tab": tab},
        follow_redirects=True,
    )


def test_public_landing_and_help(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Titip dari luar negeri" in res.data

    res_help = client.get("/bantuan")
    assert res_help.status_code == 200
    assert b"Pusat Bantuan" in res_help.data


def test_register_buyer_rejects_under_17(client):
    under_17 = (date.today() - timedelta(days=365 * 15)).strftime("%Y-%m-%d")
    res = client.post(
        "/daftar",
        data={
            "full_name": "Anak Muda",
            "username": "anakmuda",
            "email": "anak@email.com",
            "phone": "+62 812 0000 1111",
            "birth_date": under_17,
            "password": "password123",
            "agree_age": "1",
            "agree_terms": "1",
        },
        follow_redirects=True,
    )
    assert "Pendaftaran ditolak: usia minimal 17 tahun.".encode("utf-8") in res.data


def test_register_buyer_success_and_password_hashed(app, client):
    adult = (date.today() - timedelta(days=365 * 22)).strftime("%Y-%m-%d")
    res = client.post(
        "/daftar",
        data={
            "full_name": "Siti Pembeli",
            "username": "sitipembeli",
            "email": "siti.pembeli@email.com",
            "phone": "+62 812 9999 0000",
            "birth_date": adult,
            "password": "passwordku123",
            "agree_age": "1",
            "agree_terms": "1",
        },
        follow_redirects=True,
    )
    assert res.status_code == 200
    assert b"Mau titip dari mana hari ini?" in res.data

    with app.app_context():
        user = User.query.filter_by(email="siti.pembeli@email.com").first()
        assert user is not None
        assert user.password_hash != "passwordku123"
        assert user.check_password("passwordku123")


def test_role_access_security(client):
    # Pembeli tidak boleh akses dasbor vendor (403)
    _login(client, "rani@email.com", tab="buyer")
    res = client.get("/vendor/dasbor")
    assert res.status_code == 403

    # Pembeli tidak boleh akses detail pesanan milik pengguna lain (Budi = #JT-003)
    res_other = client.get("/pesanan/3")
    assert res_other.status_code == 403


def test_multi_vendor_cart_creates_separate_requests(app, client):
    _login(client, "rani@email.com", tab="buyer")

    with app.app_context():
        p_tokyo = Product.query.filter_by(name="Tas kanvas Jepang").first()
        p_seoul = Product.query.filter_by(name="Serum wajah Korea").first()
        p_tokyo_id, p_seoul_id = p_tokyo.id, p_seoul.id
        before_count = PurchaseRequest.query.filter_by(buyer_id=1).count()

    client.post(f"/keranjang/tambah/{p_tokyo_id}", data={"quantity": 1, "variant": "Natural"})
    client.post(f"/keranjang/tambah/{p_seoul_id}", data={"quantity": 2, "variant": "Natural"})

    res = client.post("/keranjang/ajukan", follow_redirects=True)
    assert res.status_code == 200

    with app.app_context():
        after_count = PurchaseRequest.query.filter_by(buyer_id=1).count()
        assert after_count == before_count + 2  # 2 vendor = 2 pengajuan terpisah


def test_end_to_end_transaction_qris_idempotent_packing_ship_complete_review(app, client):
    # 1. Pembeli ajukan produk langsung ke Titip Tokyo
    _login(client, "rani@email.com", tab="buyer")
    with app.app_context():
        prod = Product.query.filter_by(name="Topi polos Jepang").first()
        prod_id = prod.id

    res_req = client.post(
        f"/ajukan-langsung/{prod_id}",
        data={"quantity": 2, "variant": "Hitam"},
        follow_redirects=True,
    )
    assert res_req.status_code == 200

    with app.app_context():
        req = PurchaseRequest.query.order_by(PurchaseRequest.id.desc()).first()
        assert req.status == "pending"
        assert req.items_subtotal == 180000 * 2
        assert req.service_subtotal == 30000 * 2
        req_id = req.id

    # 2. Vendor terima pengajuan dan isi ongkir + biaya impor
    client.post("/keluar")
    _login(client, "tokyo@email.com", tab="vendor")
    res_acc = client.post(
        f"/vendor/pengajuan/{req_id}/terima",
        data={"shipping_fee": 50000, "import_fee": 15000},
        follow_redirects=True,
    )
    assert res_acc.status_code == 200

    with app.app_context():
        order = Order.query.filter_by(request_id=req_id).first()
        assert order is not None
        assert order.status == "unpaid"
        assert order.total_amount == (180000 * 2) + (30000 * 2) + 50000 + 15000
        order_id = order.id

    # 3. Pembeli membuat QRIS & memicu webhook 2x (uji idempotency)
    client.post("/keluar")
    _login(client, "rani@email.com", tab="buyer")
    qr_res = client.post(f"/pembayaran/{order_id}/buat-qr")
    qr_data = qr_res.get_json()
    assert qr_data["ok"] is True
    ref_code = qr_data["reference_code"]

    wh1 = client.post("/pembayaran/webhook/qris", json={"reference_code": ref_code})
    assert wh1.get_json()["ok"] is True
    wh2 = client.post("/pembayaran/webhook/qris", json={"reference_code": ref_code})
    assert wh2.get_json()["idempotent"] is True

    with app.app_context():
        order = db.session.get(Order, order_id)
        assert order.status == "packed"
        assert order.fund_status == "held"
        assert Payment.query.filter_by(order_id=order_id, status="paid").count() == 1

    # 4. Vendor mulai kemas -> 4/4 -> kirim resi
    client.post("/keluar")
    _login(client, "tokyo@email.com", tab="vendor")
    client.post(f"/vendor/pesanan/{order_id}/mulai-kemas")
    for _ in range(4):
        client.post(f"/vendor/pesanan/{order_id}/tahap-kemas")
    client.post(f"/vendor/pesanan/{order_id}/kirim", data={"tracking_number": "JNE-TEST-999"})

    with app.app_context():
        order = db.session.get(Order, order_id)
        assert order.status == "shipped"
        assert order.tracking_number == "JNE-TEST-999"

    # 5. Pembeli lapor masalah -> batalkan -> konfirmasi diterima -> beri rating
    client.post("/keluar")
    _login(client, "rani@email.com", tab="buyer")
    client.post(f"/pesanan/{order_id}/lapor-masalah")
    with app.app_context():
        assert db.session.get(Order, order_id).fund_status == "disputed"

    client.post(f"/pesanan/{order_id}/batalkan-masalah")
    client.post(f"/pesanan/{order_id}/terima")
    client.post(
        f"/pesanan/{order_id}/ulasan",
        data={"rating": 5, "comment": "Topi sangat bagus!"},
    )

    with app.app_context():
        order = db.session.get(Order, order_id)
        assert order.status == "completed"
        assert order.fund_status == "released"
        assert Review.query.filter_by(order_id=order_id).count() == 1


def test_chat_and_justalk(client):
    _login(client, "rani@email.com", tab="buyer")
    res_chat = client.get("/chat")
    assert res_chat.status_code == 200

    res_ai = client.post("/layanan-pelanggan/kirim", json={"message": "Status pesanan saya"})
    data = res_ai.get_json()
    assert "#JT-" in data["reply"]


def test_csrf_protection_enabled_in_production_config():
    prod_app = create_app(Config)
    assert prod_app.config.get("WTF_CSRF_ENABLED", True) is True


def test_demo_auto_complete_7_days_and_forgot_password(app, client):
    # Uji Demo: majukan 7 hari pada pesanan #JT-002 (seed shipped)
    _login(client, "rani@email.com", tab="buyer")
    res = client.post("/pesanan/2/demo-majukan-7-hari", follow_redirects=True)
    assert res.status_code == 200
    with app.app_context():
        ord2 = db.session.get(Order, 2)
        assert ord2.status == "completed"
        assert ord2.completed_automatically is True
        assert ord2.fund_status == "released"

    # Uji lupa password 3 langkah
    client.post("/keluar")
    r1 = client.post("/lupa-password", data={"step": 1, "email": "rani@email.com"})
    assert r1.status_code == 302
    r2 = client.post("/lupa-password", data={"step": 2, "phone": "+62 812 3456 7890"})
    assert r2.status_code == 302
    r3 = client.post(
        "/lupa-password",
        data={"step": 3, "password": "newpassword123", "confirm_password": "newpassword123"},
        follow_redirects=True,
    )
    assert r3.status_code == 200
    with app.app_context():
        rani = User.query.filter_by(email="rani@email.com").first()
        assert rani.check_password("newpassword123")


def test_vendor_wizard_4_steps_creates_store_and_product(app, client):
    adult = (date.today() - timedelta(days=365 * 24)).strftime("%Y-%m-%d")
    client.post(
        "/daftar-vendor?step=1",
        data={
            "step": 1,
            "full_name": "Kana Kyoto",
            "username": "kanakyoto",
            "email": "kana@email.com",
            "phone": "+62 812 7777 8888",
            "birth_date": adult,
            "password": "password123",
            "confirm_password": "password123",
        },
    )
    client.post(
        "/daftar-vendor?step=2",
        data={
            "step": 2,
            "store_name": "Sakura Titip Kyoto",
            "country": "Jepang",
            "city": "Kyoto",
            "category_ids": ["2", "3"],
            "description": "Jastip Kyoto: teh dan aksesoris.",
            "shipping_estimate": "7–14 hari",
            "logo_color": "#FE6D73",
        },
    )
    client.post(
        "/daftar-vendor?step=3",
        data={
            "step": 3,
            "action": "add_product",
            "product_name": "Matcha Kyoto Asli",
            "price": "210000",
            "service_fee": "30000",
            "category_id": "2",
            "variants": "Ceremonial",
            "product_description": "Asli dari Uji Kyoto.",
        },
    )
    res_fin = client.post(
        "/daftar-vendor?step=4",
        data={"step": 4, "agree_wni": "1", "agree_terms": "1"},
        follow_redirects=True,
    )
    assert res_fin.status_code == 200
    assert b"Sakura Titip Kyoto resmi bergabung!" in res_fin.data

    with app.app_context():
        vp = VendorProfile.query.filter_by(store_name="Sakura Titip Kyoto").first()
        assert vp is not None
        assert len(vp.products) == 1
        assert vp.products[0].name == "Matcha Kyoto Asli"


def test_all_templates_render_without_error(client):
    # Publik & Auth
    for path in ["/", "/bantuan", "/masuk", "/daftar", "/lupa-password", "/daftar-vendor"]:
        assert client.get(path).status_code == 200, f"Gagal buka {path}"

    # Pembeli
    _login(client, "rani@email.com", tab="buyer")
    buyer_paths = [
        "/beranda",
        "/beranda?semua=1",
        "/negara",
        "/negara/jepang",
        "/kategori",
        "/kategori/skincare",
        "/daftar-vendor-toko",
        "/toko/1",
        "/toko/1?tab=ulasan",
        "/produk/1",
        "/cari?q=tas&negara=Jepang&urut=harga_terendah",
        "/tersimpan",
        "/keranjang",
        "/pesanan",
        "/pesanan/1",
        "/pesanan/2",
        "/chat",
        "/notifikasi",
        "/profil",
        "/akun/pengaturan",
        "/layanan-pelanggan",
    ]
    for path in buyer_paths:
        res = client.get(path)
        assert res.status_code == 200, f"Gagal buka {path}: {res.status_code}"

    # Vendor
    client.post("/keluar")
    _login(client, "tokyo@email.com", tab="vendor")
    vendor_paths = [
        "/vendor/dasbor",
        "/vendor/pengajuan",
        "/vendor/pesanan",
        "/vendor/pesanan?tab=perlu_dikemas",
        "/vendor/pesanan/1",
        "/vendor/katalog",
        "/vendor/edit-toko",
        "/chat",
        "/notifikasi",
        "/profil",
        "/akun/pengaturan",
        "/bantuan",
        "/layanan-pelanggan",
    ]
    for path in vendor_paths:
        res = client.get(path)
        assert res.status_code == 200, f"Gagal buka {path}: {res.status_code}"

