"""
Fungsi bantu (utilities) untuk validasi, format tampilan, keamanan peran,
pembuatan kode QR SVG dinamis, dan notifikasi.
"""
from datetime import date, datetime, timedelta
from functools import wraps
import hashlib
import os
import secrets
from flask import abort, current_app, flash, g, redirect, request, session, url_for
from werkzeug.utils import secure_filename

from justtips.extensions import db
from justtips.models import (
    CartItem,
    Conversation,
    Message,
    Notification,
    Order,
    OrderStatusHistory,
    PurchaseRequest,
    User,
    utcnow,
)

MONTHS_ID = [
    "",
    "Jan",
    "Feb",
    "Mar",
    "Apr",
    "Mei",
    "Jun",
    "Jul",
    "Agu",
    "Sep",
    "Okt",
    "Nov",
    "Des",
]

MONTHS_FULL_ID = [
    "",
    "Januari",
    "Februari",
    "Maret",
    "April",
    "Mei",
    "Juni",
    "Juli",
    "Agustus",
    "September",
    "Oktober",
    "November",
    "Desember",
]


def format_rupiah(amount) -> str:
    """Format angka integer menjadi Rupiah, contoh: 250000 -> 'Rp250.000'."""
    try:
        val = int(round(float(amount or 0)))
    except (ValueError, TypeError):
        val = 0
    return f"Rp{val:,}".replace(",", ".")


def format_short_dt(dt: datetime | None) -> str:
    """Format tanggal singkat Indonesia, contoh: '27 Nov, 10.48'."""
    if not dt:
        return "-"
    return f"{dt.day} {MONTHS_ID[dt.month]}, {dt.strftime('%H.%M')}"


def format_long_date(dt: datetime | date | None) -> str:
    """Format tanggal lengkap Indonesia, contoh: '4 Desember 2026'."""
    if not dt:
        return "-"
    return f"{dt.day} {MONTHS_FULL_ID[dt.month]} {dt.year}"


def calculate_age(birth_date: date, today: date | None = None) -> int:
    """Menghitung usia tepat dalam tahun berdasarkan tanggal lahir."""
    ref = today or date.today()
    return ref.year - birth_date.year - (
        (ref.month, ref.day) < (birth_date.month, birth_date.day)
    )


def get_country_shipping(country_name: str) -> int:
    """Mengambil estimasi ongkir berdasarkan negara asal barang."""
    for c in current_app.config["COUNTRIES"]:
        if c["name"].lower() == (country_name or "").lower():
            return c["estimated_shipping"]
    return 45000


def get_country_by_slug(slug: str) -> dict | None:
    for c in current_app.config["COUNTRIES"]:
        if c["slug"].lower() == (slug or "").lower():
            return c
    return None


def get_current_user() -> User | None:
    """Mengambil pengguna yang sedang login dari session."""
    user_id = session.get("user_id")
    if not user_id:
        return None
    return db.session.get(User, user_id)


def get_active_mode(user: User | None) -> str:
    """
    Menentukan mode aktif pengguna ('buyer' atau 'vendor').
    Pengguna yang memiliki VendorProfile dapat beralih antara mode belanja dan mode vendor.
    """
    if not user:
        return "guest"
    mode = session.get("active_mode")
    if mode == "vendor" and user.vendor_profile:
        return "vendor"
    if mode == "buyer":
        return "buyer"
    return "vendor" if (user.role == "vendor" and user.vendor_profile) else "buyer"


def login_required(view):
    """Dekorator backend: memastikan pengguna sudah masuk."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if not g.user:
            flash("Silakan masuk terlebih dahulu untuk mengakses halaman ini.", "error")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


def buyer_required(view):
    """Dekorator backend: membatasi akses halaman khusus mode pembeli."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if not g.user:
            flash("Silakan masuk sebagai pembeli untuk melanjutkan.", "error")
            return redirect(url_for("auth.login", next=request.path))
        if g.active_mode != "buyer":
            flash("Halaman ini khusus untuk mode belanja (Pembeli). Beralih ke mode belanja dulu.", "error")
            return redirect(url_for("vendor.dashboard"))
        return view(*args, **kwargs)

    return wrapped


def vendor_required(view):
    """Dekorator backend: membatasi akses halaman khusus vendor."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if not g.user:
            flash("Silakan masuk sebagai vendor untuk mengakses halaman ini.", "error")
            return redirect(url_for("auth.login", tab="vendor", next=request.path))
        if not g.user.vendor_profile:
            abort(403)
        if g.active_mode != "vendor":
            # Otomatis arahkan jika user punya toko namun sedang di mode pembeli
            abort(403)
        return view(*args, **kwargs)

    return wrapped


def create_notification(
    user_id: int, title: str, body: str, action_label: str = "", action_url: str = ""
) -> Notification:
    """Membuat notifikasi baru untuk pengguna tertentu."""
    notif = Notification(
        user_id=user_id,
        title=title,
        body=body,
        action_label=action_label,
        action_url=action_url,
    )
    db.session.add(notif)
    return notif


def generate_request_code() -> str:
    """Menghasilkan kode pengajuan unik seperti #AJ-009."""
    last = PurchaseRequest.query.order_by(PurchaseRequest.id.desc()).first()
    next_num = (last.id + 1) if last else 1
    return f"#AJ-{next_num:03d}"


def generate_order_number() -> str:
    """Menghasilkan nomor pesanan unik seperti #JT-012."""
    last = Order.query.order_by(Order.id.desc()).first()
    next_num = (last.id + 1) if last else 1
    return f"#JT-{next_num:03d}"


def save_uploaded_file(file_storage, prefix: str = "img") -> str:
    """Menyimpan gambar: ke Vercel Blob bila tersedia, jika tidak ke folder lokal."""
    if not file_storage or not file_storage.filename:
        return ""
    filename = secure_filename(file_storage.filename)
    if "." not in filename:
        return ""
    ext = filename.rsplit(".", 1)[1].lower()
    if ext not in current_app.config["ALLOWED_EXTENSIONS"]:
        return ""
    unique_name = f"{prefix}_{secrets.token_hex(6)}.{ext}"

    token = os.environ.get("BLOB_READ_WRITE_TOKEN")
    if token:
        import json
        import mimetypes
        import urllib.error
        import urllib.request

        try:
            body = file_storage.read()
            content_type = mimetypes.guess_type(unique_name)[0] or "application/octet-stream"
            req = urllib.request.Request(
                f"https://blob.vercel-storage.com/uploads/{unique_name}",
                data=body,
                method="PUT",
                headers={
                    "authorization": f"Bearer {token}",
                    "x-api-version": "7",
                    "x-content-type": content_type,
                    "access": "public",
                },
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))["url"]
        except urllib.error.HTTPError as e:
            current_app.logger.error(
                "BLOB UPLOAD GAGAL: HTTP %s %s", e.code, e.read().decode("utf-8", "ignore")
            )
            return ""
        except Exception as e:
            current_app.logger.error("BLOB UPLOAD GAGAL: %r", e)
            return ""

    os.makedirs(current_app.config["UPLOAD_FOLDER"], exist_ok=True)
    file_storage.save(os.path.join(current_app.config["UPLOAD_FOLDER"], unique_name))
    return f"uploads/{unique_name}"


def media_url(path: str) -> str:
    """URL gambar: pakai apa adanya jika sudah https, jika tidak ambil dari static."""
    from flask import url_for
    if not path:
        return ""
    if path.startswith("http"):
        return path
    return url_for("static", filename=path)

def process_auto_complete_orders() -> None:
    """
    Memeriksa pesanan 'shipped' yang telah melewati 7 hari tanpa laporan masalah,
    lalu menyelesaikannya otomatis dan mencairkan dana ke vendor.
    """
    now = utcnow()
    due_orders = Order.query.filter(
        Order.status == "shipped",
        Order.issue_reported.is_(False),
        Order.auto_release_at.isnot(None),
        Order.auto_release_at <= now,
    ).all()
    if not due_orders:
        return
    for order in due_orders:
        order.status = "completed"
        order.fund_status = "released"
        order.completed_automatically = True
        order.completed_at = now
        db.session.add(
            OrderStatusHistory(
                order_id=order.id,
                status="Selesai (otomatis 7 hari)",
                note="Pesanan selesai otomatis 7 hari setelah dikirim dan dana dicairkan ke vendor.",
                actor_name="Sistem JusTips",
            )
        )
        create_notification(
            order.buyer_id,
            f"Pesanan {order.order_number} selesai otomatis",
            "7 hari telah berlalu tanpa laporan masalah. Dana diteruskan ke vendor. Yuk beri rating!",
            "Beri rating",
            url_for("transactions.order_detail", order_id=order.id),
        )
        create_notification(
            order.vendor.user_id,
            f"Dana pesanan {order.order_number} telah cair",
            f"Pesanan selesai otomatis setelah 7 hari. Dana {format_rupiah(order.total_amount)} dicairkan ke toko Anda.",
            "Lihat pesanan",
            url_for("vendor.order_detail", order_id=order.id),
        )
    db.session.commit()


def generate_qris_svg(payload: str, size: int = 230) -> str:
    """
    Menghasilkan gambar QR SVG deterministik yang rapi (visual QRIS dinamis)
    tanpa membutuhkan dependensi eksternal tambahan.
    """
    digest = hashlib.sha256(payload.encode("utf-8")).digest()
    digest2 = hashlib.sha512((payload + "::qris").encode("utf-8")).digest()
    bits = "".join(f"{b:08b}" for b in (digest + digest2))

    grid_n = 25
    quiet = 2
    total = grid_n + quiet * 2
    cell = size / total

    def in_finder(r: int, c: int) -> bool:
        return (
            (r < 7 and c < 7)
            or (r < 7 and c >= grid_n - 7)
            or (r >= grid_n - 7 and c < 7)
        )

    def finder_filled(r: int, c: int) -> bool:
        # Normalisasi ke kotak 7x7
        lr = r if r < 7 else r - (grid_n - 7)
        lc = c if c < 7 else c - (grid_n - 7)
        if lr in (0, 6) or lc in (0, 6):
            return True
        if 2 <= lr <= 4 and 2 <= lc <= 4:
            return True
        return False

    rects = []
    bit_idx = 0
    for r in range(grid_n):
        for c in range(grid_n):
            filled = False
            if in_finder(r, c):
                filled = finder_filled(r, c)
            elif r == 7 or c == 7 or r == grid_n - 8 or c == grid_n - 8:
                # Garis pemisah / timing
                if (r == 6 or c == 6) and (r + c) % 2 == 0:
                    filled = True
            else:
                filled = bits[bit_idx % len(bits)] == "1"
                bit_idx += 1
            if filled:
                x = (c + quiet) * cell
                y = (r + quiet) * cell
                rects.append(
                    f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell + 0.15:.2f}" height="{cell + 0.15:.2f}" fill="#000000"/>'
                )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" '
        f'width="{size}" height="{size}" role="img" aria-label="Kode QRIS dinamis">'
        f'<rect width="{size}" height="{size}" fill="#FFFFFF"/>'
        + "".join(rects)
        + "</svg>"
    )


def get_nav_badges(user: User | None, active_mode: str) -> dict:
    """Menghitung badge angka di header (Notifikasi, Chat, Keranjang / Pesanan toko)."""
    if not user:
        return {"notif": 0, "chat": 0, "cart": 0, "vendor_orders": 0}

    notif_count = Notification.query.filter_by(user_id=user.id, is_read=False).count()

    # Hitung pesan belum dibaca pada percakapan milik user
    if active_mode == "vendor" and user.vendor_profile:
        convs = Conversation.query.filter_by(vendor_id=user.vendor_profile.id).all()
    else:
        convs = Conversation.query.filter_by(buyer_id=user.id).all()
    conv_ids = [c.id for c in convs]
    chat_count = 0
    if conv_ids:
        chat_count = Message.query.filter(
            Message.conversation_id.in_(conv_ids),
            Message.sender_id != user.id,
            Message.is_read.is_(False),
        ).count()

    cart_count = 0
    vendor_orders_count = 0
    if active_mode == "vendor" and user.vendor_profile:
        pending_req = PurchaseRequest.query.filter_by(
            vendor_id=user.vendor_profile.id, status="pending"
        ).count()
        active_ord = Order.query.filter(
            Order.vendor_id == user.vendor_profile.id,
            Order.status.in_(["packed", "unpaid"]),
        ).count()
        vendor_orders_count = pending_req + active_ord
    else:
        cart_count = CartItem.query.filter_by(user_id=user.id).count()

    return {
        "notif": notif_count,
        "chat": chat_count,
        "cart": cart_count,
        "vendor_orders": vendor_orders_count,
    }
