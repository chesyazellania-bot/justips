"""
Model database SQLite untuk JusTips menggunakan Flask-SQLAlchemy.

Setiap kelas di file ini merepresentasikan satu tabel utama sesuai
Bagian 12 (Gambaran Pengelolaan Database) pada PRD.md.
"""
from datetime import datetime, timezone
from werkzeug.security import generate_password_hash, check_password_hash
from justtips.extensions import db


def utcnow():
    """Mengembalikan waktu UTC naive agar konsisten di SQLite."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


# Tabel relasi banyak-ke-banyak antara Vendor dan Kategori Layanan
vendor_categories = db.Table(
    "vendor_categories",
    db.Column("vendor_id", db.Integer, db.ForeignKey("vendor_profiles.id"), primary_key=True),
    db.Column("category_id", db.Integer, db.ForeignKey("categories.id"), primary_key=True),
)


class User(db.Model):
    """Akun pengguna (Pembeli atau Vendor, serta dukungan peran Admin)."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(60), unique=True, nullable=False, index=True)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    phone = db.Column(db.String(30), nullable=False)
    birth_date = db.Column(db.Date, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    # Peran utama: 'buyer', 'vendor', atau 'admin'
    role = db.Column(db.String(20), nullable=False, default="buyer")
    shipping_address = db.Column(db.Text, default="")
    city = db.Column(db.String(80), default="Jakarta Selatan, Indonesia")
    created_at = db.Column(db.DateTime, default=utcnow)

    # Relasi
    vendor_profile = db.relationship(
        "VendorProfile", backref="owner", uselist=False, cascade="all, delete-orphan"
    )
    favorites = db.relationship("Favorite", backref="user", cascade="all, delete-orphan")
    cart_items = db.relationship("CartItem", backref="user", cascade="all, delete-orphan")
    notifications = db.relationship(
        "Notification", backref="user", cascade="all, delete-orphan"
    )

    def set_password(self, raw_password: str) -> None:
        self.password_hash = generate_password_hash(raw_password)

    def check_password(self, raw_password: str) -> bool:
        return check_password_hash(self.password_hash, raw_password)

    @property
    def initials(self) -> str:
        parts = [p for p in self.full_name.strip().split() if p]
        if not parts:
            return "JT"
        if len(parts) == 1:
            return parts[0][:2].upper()
        return (parts[0][0] + parts[1][0]).upper()


class Category(db.Model):
    """Kategori produk dalam Bahasa Indonesia (mudah diubah tanpa ubah kode)."""

    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(60), unique=True, nullable=False)
    slug = db.Column(db.String(60), unique=True, nullable=False)
    icon_name = db.Column(db.String(40), nullable=False, default="box")
    sort_order = db.Column(db.Integer, default=0)


class VendorProfile(db.Model):
    """Profil toko milik vendor WNI di luar negeri."""

    __tablename__ = "vendor_profiles"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    store_name = db.Column(db.String(120), nullable=False, index=True)
    country = db.Column(db.String(60), nullable=False, index=True)
    city = db.Column(db.String(80), nullable=False)
    description = db.Column(db.Text, default="")
    shipping_estimate = db.Column(db.String(60), default="7–14 hari")
    logo_type = db.Column(db.String(20), default="initials")  # 'initials', 'icon', 'image'
    logo_icon = db.Column(db.String(30), default="initials")
    logo_color = db.Column(db.String(20), default="#E4F6F3")
    logo_image = db.Column(db.String(255), default="")
    is_active = db.Column(db.Boolean, default=True)
    base_rating = db.Column(db.Float, default=0.0)
    base_completed_orders = db.Column(db.Integer, default=0)
    joined_year = db.Column(db.Integer, default=lambda: utcnow().year)
    created_at = db.Column(db.DateTime, default=utcnow)

    # Relasi
    categories = db.relationship("Category", secondary=vendor_categories, backref="vendors")
    products = db.relationship("Product", backref="vendor", cascade="all, delete-orphan")
    reviews = db.relationship("Review", backref="vendor", cascade="all, delete-orphan")

    @property
    def initials(self) -> str:
        parts = [p for p in self.store_name.strip().split() if p]
        if not parts:
            return "JT"
        if len(parts) == 1:
            return parts[0][:2].upper()
        return (parts[0][0] + parts[1][0]).upper()

    @property
    def location_label(self) -> str:
        return f"{self.city}, {self.country}"

    @property
    def average_rating(self) -> float:
        """Menghitung rata-rata rating dari ulasan tersimpan dan rating dasar."""
        reviews = self.reviews
        if not reviews:
            return round(self.base_rating, 1) if self.base_rating > 0 else 0.0
        total_score = sum(r.rating for r in reviews)
        if self.base_rating > 0:
            # Gabungkan dengan bobot ringan dari riwayat historis
            return round((self.base_rating * 5 + total_score) / (5 + len(reviews)), 1)
        return round(total_score / len(reviews), 1)

    @property
    def completed_orders_count(self) -> int:
        completed_in_db = Order.query.filter_by(vendor_id=self.id, status="completed").count()
        return self.base_completed_orders + completed_in_db


class Product(db.Model):
    """Produk yang ditawarkan vendor pada katalog JusTips."""

    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey("vendor_profiles.id"), nullable=False, index=True)
    category_id = db.Column(db.Integer, db.ForeignKey("categories.id"), nullable=False, index=True)
    name = db.Column(db.String(160), nullable=False, index=True)
    description = db.Column(db.Text, default="")
    price = db.Column(db.Integer, nullable=False)  # Harga barang (Rp)
    service_fee = db.Column(db.Integer, nullable=False, default=25000)  # Harga jasa (Rp)
    # Penanda ketersediaan stok (True = Tersedia, False = Stok habis)
    in_stock = db.Column(db.Boolean, default=True, nullable=False)
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    # Varian warna dipisahkan koma, contoh: "Natural, Hitam"
    variants = db.Column(db.String(255), default="Natural, Hitam")
    image_path = db.Column(db.String(255), default="")
    base_rating = db.Column(db.Float, default=4.8)
    base_review_count = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=utcnow)

    category = db.relationship("Category", backref="products")
    reviews = db.relationship("Review", backref="product", cascade="all, delete-orphan")

    @property
    def variant_list(self) -> list[str]:
        items = [v.strip() for v in (self.variants or "Natural").split(",") if v.strip()]
        return items or ["Natural"]

    @property
    def rating_value(self) -> float:
        if not self.reviews:
            return round(self.base_rating, 1) if self.base_review_count > 0 else 0.0
        total = sum(r.rating for r in self.reviews)
        if self.base_review_count > 0:
            weighted = (self.base_rating * self.base_review_count + total) / (
                self.base_review_count + len(self.reviews)
            )
            return round(weighted, 1)
        return round(total / len(self.reviews), 1)

    @property
    def review_count(self) -> int:
        return self.base_review_count + len(self.reviews)


class Favorite(db.Model):
    """Produk tersimpan (favorit) milik pembeli — unik per (user_id, product_id)."""

    __tablename__ = "favorites"
    __table_args__ = (db.UniqueConstraint("user_id", "product_id", name="uq_user_product_fav"),)

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=utcnow)

    product = db.relationship("Product")


class CartItem(db.Model):
    """Item keranjang belanja pembeli (dikelompokkan per vendor saat ditampilkan)."""

    __tablename__ = "cart_items"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=False)
    variant = db.Column(db.String(80), nullable=False, default="Natural")
    quantity = db.Column(db.Integer, nullable=False, default=1)
    created_at = db.Column(db.DateTime, default=utcnow)

    product = db.relationship("Product")


class PurchaseRequest(db.Model):
    """
    Pengajuan pembelian dari pembeli ke satu vendor (#AJ-xxx).
    Setiap vendor mendapat pengajuan terpisah.
    """

    __tablename__ = "purchase_requests"

    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(20), unique=True, nullable=False, index=True)
    buyer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey("vendor_profiles.id"), nullable=False, index=True)
    # Status: 'pending', 'confirmed', 'rejected'
    status = db.Column(db.String(20), nullable=False, default="pending")
    shipping_address = db.Column(db.Text, nullable=False)
    notes = db.Column(db.Text, default="")
    rejection_reason = db.Column(db.Text, default="")
    # Komponen biaya yang dikonfirmasi vendor
    items_subtotal = db.Column(db.Integer, nullable=False, default=0)
    service_subtotal = db.Column(db.Integer, nullable=False, default=0)
    shipping_fee = db.Column(db.Integer, nullable=False, default=0)
    import_fee = db.Column(db.Integer, nullable=False, default=0)
    total_amount = db.Column(db.Integer, nullable=False, default=0)
    created_at = db.Column(db.DateTime, default=utcnow)
    decided_at = db.Column(db.DateTime, nullable=True)

    buyer = db.relationship("User", foreign_keys=[buyer_id])
    vendor = db.relationship("VendorProfile", foreign_keys=[vendor_id])
    items = db.relationship(
        "PurchaseRequestItem", backref="purchase_request", cascade="all, delete-orphan"
    )
    order = db.relationship("Order", backref="purchase_request", uselist=False)


class PurchaseRequestItem(db.Model):
    """Snapshot barang dalam pengajuan (perubahan harga katalog tidak mengubah ini)."""

    __tablename__ = "purchase_request_items"

    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(
        db.Integer, db.ForeignKey("purchase_requests.id"), nullable=False, index=True
    )
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=True)
    product_name = db.Column(db.String(160), nullable=False)
    category_icon = db.Column(db.String(40), default="box")
    variant = db.Column(db.String(80), default="Natural")
    quantity = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Integer, nullable=False)
    unit_service_fee = db.Column(db.Integer, nullable=False)

    product = db.relationship("Product")


class Order(db.Model):
    """
    Pesanan aktif (#JT-xxx) yang terbentuk setelah vendor mengonfirmasi pengajuan
    dan mengirimkan rincian biaya.
    """

    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(20), unique=True, nullable=False, index=True)
    request_id = db.Column(
        db.Integer, db.ForeignKey("purchase_requests.id"), unique=True, nullable=False
    )
    buyer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey("vendor_profiles.id"), nullable=False, index=True)

    # Status pesanan: 'unpaid', 'packed', 'shipped', 'completed'
    status = db.Column(db.String(20), nullable=False, default="unpaid")
    # Status dana: 'unpaid', 'held', 'disputed', 'released'
    fund_status = db.Column(db.String(20), nullable=False, default="unpaid")
    # Progres pengemasan 0..4 dan flag apakah vendor sudah klik "Mulai kemas"
    packing_started = db.Column(db.Boolean, default=False)
    packing_step = db.Column(db.Integer, default=0)

    # Alamat pengiriman & nomor resi
    shipping_address = db.Column(db.Text, nullable=False)
    tracking_number = db.Column(db.String(100), default="")
    shipping_estimate = db.Column(db.String(80), default="7–14 hari setelah pembayaran")

    # Rincian biaya final
    items_subtotal = db.Column(db.Integer, nullable=False)
    service_subtotal = db.Column(db.Integer, nullable=False)
    shipping_fee = db.Column(db.Integer, nullable=False)
    import_fee = db.Column(db.Integer, nullable=False, default=0)
    total_amount = db.Column(db.Integer, nullable=False)

    # Pelaporan masalah & penyelesaian otomatis 7 hari
    issue_reported = db.Column(db.Boolean, default=False)
    issue_note = db.Column(db.Text, default="")
    completed_automatically = db.Column(db.Boolean, default=False)

    created_at = db.Column(db.DateTime, default=utcnow)
    paid_at = db.Column(db.DateTime, nullable=True)
    packed_at = db.Column(db.DateTime, nullable=True)
    shipped_at = db.Column(db.DateTime, nullable=True)
    auto_release_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)

    buyer = db.relationship("User", foreign_keys=[buyer_id])
    vendor = db.relationship("VendorProfile", foreign_keys=[vendor_id])
    payments = db.relationship("Payment", backref="order", cascade="all, delete-orphan")
    status_history = db.relationship(
        "OrderStatusHistory",
        backref="order",
        order_by="OrderStatusHistory.created_at.asc()",
        cascade="all, delete-orphan",
    )
    reviews = db.relationship("Review", backref="order", cascade="all, delete-orphan")

    @property
    def progress_percent(self) -> int:
        if self.status == "unpaid":
            return 22
        if self.status == "packed":
            return 45 + (self.packing_step * 5)
        if self.status == "shipped":
            return 80
        if self.status == "completed":
            return 100
        return 15

    @property
    def status_label(self) -> str:
        labels = {
            "unpaid": "Belum bayar",
            "packed": "Dikemas",
            "shipped": "Dikirim",
            "completed": "Selesai",
        }
        return labels.get(self.status, self.status)

    @property
    def has_review(self) -> bool:
        return len(self.reviews) > 0


class Payment(db.Model):
    """Catatan transaksi pembayaran QRIS (termasuk referensi unik & idempotency)."""

    __tablename__ = "payments"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False, index=True)
    reference_code = db.Column(db.String(64), unique=True, nullable=False, index=True)
    provider = db.Column(db.String(40), default="QRIS Gateway (Simulasi)")
    amount = db.Column(db.Integer, nullable=False)
    currency = db.Column(db.String(10), default="IDR")
    # Status: 'unpaid', 'pending', 'paid', 'failed', 'expired'
    status = db.Column(db.String(20), nullable=False, default="pending")
    qr_payload = db.Column(db.Text, nullable=False)
    expires_at = db.Column(db.DateTime, nullable=False)
    paid_at = db.Column(db.DateTime, nullable=True)
    webhook_processed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=utcnow)


class OrderStatusHistory(db.Model):
    """Riwayat audit perubahan status pesanan (siapa dan kapan)."""

    __tablename__ = "order_status_history"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False, index=True)
    status = db.Column(db.String(40), nullable=False)
    note = db.Column(db.String(255), default="")
    actor_name = db.Column(db.String(120), default="Sistem")
    created_at = db.Column(db.DateTime, default=utcnow)


class Conversation(db.Model):
    """Percakapan chat antara satu pembeli dan satu vendor."""

    __tablename__ = "conversations"
    __table_args__ = (
        db.UniqueConstraint("buyer_id", "vendor_id", name="uq_buyer_vendor_conversation"),
    )

    id = db.Column(db.Integer, primary_key=True)
    buyer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    vendor_id = db.Column(db.Integer, db.ForeignKey("vendor_profiles.id"), nullable=False, index=True)
    updated_at = db.Column(db.DateTime, default=utcnow)

    buyer = db.relationship("User", foreign_keys=[buyer_id])
    vendor = db.relationship("VendorProfile", foreign_keys=[vendor_id])
    messages = db.relationship(
        "Message",
        backref="conversation",
        order_by="Message.created_at.asc()",
        cascade="all, delete-orphan",
    )


class Message(db.Model):
    """Pesan teks dalam percakapan pembeli-vendor."""

    __tablename__ = "messages"

    id = db.Column(db.Integer, primary_key=True)
    conversation_id = db.Column(
        db.Integer, db.ForeignKey("conversations.id"), nullable=False, index=True
    )
    sender_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    body = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=utcnow)

    sender = db.relationship("User", foreign_keys=[sender_id])


class Notification(db.Model):
    """Notifikasi sistem untuk pembeli maupun vendor."""

    __tablename__ = "notifications"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    title = db.Column(db.String(140), nullable=False)
    body = db.Column(db.Text, nullable=False)
    action_label = db.Column(db.String(60), default="")
    action_url = db.Column(db.String(255), default="")
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=utcnow)


class Review(db.Model):
    """Rating (1-5) dan ulasan pembeli setelah pesanan selesai."""

    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("products.id"), nullable=True)
    buyer_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    vendor_id = db.Column(db.Integer, db.ForeignKey("vendor_profiles.id"), nullable=False, index=True)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=utcnow)

    buyer = db.relationship("User", foreign_keys=[buyer_id])
    product_ref = db.relationship("Product", foreign_keys=[product_id], overlaps="product,reviews")
