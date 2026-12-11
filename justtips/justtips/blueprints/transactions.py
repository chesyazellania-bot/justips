"""
Blueprint Transactions (Sisi Pembeli):
- Keranjang belanja (dikelompokkan per vendor)
- Pengajuan pembelian (1 pengajuan terpisah per vendor)
- Pesanan Saya & Detail Pesanan (pelacakan, dana ditahan, lapor masalah, demo +7 hari)
- Pembayaran & QRIS dinamis (hitung mundur 10 menit + verifikasi webhook idempotent)
- Rating & Ulasan setelah pesanan selesai
"""
from collections import OrderedDict
from datetime import timedelta
import secrets

from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    url_for,
)
from sqlalchemy.orm import joinedload

from justtips.extensions import db
from justtips.models import (
    CartItem,
    Order,
    OrderStatusHistory,
    Payment,
    Product,
    PurchaseRequest,
    PurchaseRequestItem,
    Review,
    utcnow,
)
from justtips.utils import (
    buyer_required,
    create_notification,
    format_rupiah,
    generate_qris_svg,
    generate_request_code,
    get_country_shipping,
    process_auto_complete_orders,
)

bp = Blueprint("transactions", __name__)


def _buyer_address_or_default() -> str:
    addr = (g.user.shipping_address or "").strip()
    return addr if addr else "Alamat belum dilengkapi (ubah sebelum pembayaran)"


def _create_purchase_request_for_vendor(vendor, items_specs: list[dict], notes: str = "") -> PurchaseRequest:
    """
    Membuat satu pengajuan pembelian (#AJ-xxx) untuk SATU vendor.
    Semua harga dihitung ulang di backend dari objek Product di database.
    """
    items_sub = sum(spec["product"].price * spec["quantity"] for spec in items_specs)
    service_sub = sum(spec["product"].service_fee * spec["quantity"] for spec in items_specs)
    est_shipping = get_country_shipping(vendor.country)

    req = PurchaseRequest(
        code=generate_request_code(),
        buyer_id=g.user.id,
        vendor_id=vendor.id,
        status="pending",
        shipping_address=_buyer_address_or_default(),
        notes=notes,
        items_subtotal=items_sub,
        service_subtotal=service_sub,
        shipping_fee=est_shipping,
        import_fee=0,
        total_amount=items_sub + service_sub + est_shipping,
    )
    db.session.add(req)
    db.session.flush()

    summary_names = []
    for spec in items_specs:
        prod = spec["product"]
        db.session.add(
            PurchaseRequestItem(
                request_id=req.id,
                product_id=prod.id,
                product_name=prod.name,
                category_icon=prod.category.icon_name if prod.category else "box",
                variant=spec["variant"],
                quantity=spec["quantity"],
                unit_price=prod.price,
                unit_service_fee=prod.service_fee,
            )
        )
        summary_names.append(f"{prod.name} ({spec['quantity']})")

    create_notification(
        vendor.user_id,
        f"Pengajuan baru {req.code} dari {g.user.full_name}",
        f"{', '.join(summary_names)} menunggu konfirmasi ongkir dan biaya impor.",
        "Lihat pengajuan",
        url_for("vendor.requests_list"),
    )
    return req


@bp.route("/keranjang")
@buyer_required
def cart():
    items = (
        CartItem.query.filter_by(user_id=g.user.id)
        .options(
            joinedload(CartItem.product).joinedload(Product.vendor),
            joinedload(CartItem.product).joinedload(Product.category),
        )
        .order_by(CartItem.created_at.asc())
        .all()
    )

    # Kelompokkan item keranjang berdasarkan vendor
    grouped = OrderedDict()
    total_goods = 0
    total_service = 0
    total_est_shipping = 0
    for item in items:
        v = item.product.vendor
        if v.id not in grouped:
            est_ship = get_country_shipping(v.country)
            grouped[v.id] = {
                "vendor": v,
                "items": [],
                "estimated_shipping": est_ship,
            }
            total_est_shipping += est_ship
        grouped[v.id]["items"].append(item)
        total_goods += item.product.price * item.quantity
        total_service += item.product.service_fee * item.quantity

    summary = {
        "goods": total_goods,
        "service": total_service,
        "subtotal": total_goods + total_service,
        "shipping": total_est_shipping,
        "total": total_goods + total_service + total_est_shipping,
        "item_count": len(items),
    }

    return render_template("transactions/cart.html", grouped=grouped.values(), summary=summary)


@bp.route("/keranjang/tambah/<int:product_id>", methods=["POST"])
@buyer_required
def add_to_cart(product_id: int):
    product = db.session.get(Product, product_id)
    if not product or not product.is_active:
        flash("Produk tidak ditemukan atau tidak aktif.", "error")
        return redirect(url_for("marketplace.home"))
    if not product.in_stock:
        flash("Maaf, stok barang ini sedang habis.", "error")
        return redirect(url_for("marketplace.product_detail", product_id=product.id))
    if g.user.vendor_profile and g.user.vendor_profile.id == product.vendor_id:
        flash("Anda tidak dapat membeli barang dari toko Anda sendiri.", "error")
        return redirect(url_for("marketplace.product_detail", product_id=product.id))

    variant = (request.form.get("variant") or product.variant_list[0]).strip()
    if variant not in product.variant_list:
        variant = product.variant_list[0]
    try:
        qty = max(1, min(99, int(request.form.get("quantity", 1))))
    except ValueError:
        qty = 1

    existing = CartItem.query.filter_by(
        user_id=g.user.id, product_id=product.id, variant=variant
    ).first()
    if existing:
        existing.quantity = min(99, existing.quantity + qty)
    else:
        db.session.add(
            CartItem(
                user_id=g.user.id,
                product_id=product.id,
                variant=variant,
                quantity=qty,
            )
        )
    db.session.commit()
    flash(f'"{product.name}" ({variant}) ditambahkan ke keranjang.', "success")
    return redirect(url_for("transactions.cart"))


@bp.route("/keranjang/ubah/<int:item_id>", methods=["POST"])
@buyer_required
def update_cart_item(item_id: int):
    item = db.session.get(CartItem, item_id)
    if not item or item.user_id != g.user.id:
        abort(404)

    action = request.form.get("action")
    if action == "inc":
        item.quantity = min(99, item.quantity + 1)
    elif action == "dec":
        item.quantity = max(1, item.quantity - 1)
    else:
        try:
            item.quantity = max(1, min(99, int(request.form.get("quantity", 1))))
        except ValueError:
            pass
    db.session.commit()
    return redirect(url_for("transactions.cart"))


@bp.route("/keranjang/hapus/<int:item_id>", methods=["POST"])
@buyer_required
def remove_cart_item(item_id: int):
    item = db.session.get(CartItem, item_id)
    if not item or item.user_id != g.user.id:
        abort(404)
    db.session.delete(item)
    db.session.commit()
    flash("Barang dihapus dari keranjang.", "info")
    return redirect(url_for("transactions.cart"))


@bp.route("/keranjang/hapus-terpilih", methods=["POST"])
@buyer_required
def remove_selected_cart_items():
    ids = [int(i) for i in request.form.getlist("selected_ids") if i.isdigit()]
    if ids:
        CartItem.query.filter(
            CartItem.user_id == g.user.id, CartItem.id.in_(ids)
        ).delete(synchronize_session=False)
        db.session.commit()
        flash(f"{len(ids)} barang terpilih dihapus dari keranjang.", "info")
    return redirect(url_for("transactions.cart"))


@bp.route("/keranjang/ajukan", methods=["POST"])
@buyer_required
def submit_cart_requests():
    """
    Membuat pengajuan pembelian terpisah untuk tiap vendor dari item terpilih.
    Sesuai PRD 7.8 & 8.2: jika ada 3 vendor, dibuat 3 pengajuan terpisah.
    """
    ids = [int(i) for i in request.form.getlist("selected_ids") if i.isdigit()]
    query = CartItem.query.filter_by(user_id=g.user.id).options(
        joinedload(CartItem.product).joinedload(Product.vendor),
        joinedload(CartItem.product).joinedload(Product.category),
    )
    if ids:
        query = query.filter(CartItem.id.in_(ids))
    selected_items = query.all()

    if not selected_items:
        flash("Pilih minimal satu barang untuk diajukan.", "error")
        return redirect(url_for("transactions.cart"))

    # Validasi ulang ketersediaan setiap produk di backend
    by_vendor = OrderedDict()
    for item in selected_items:
        prod = item.product
        if not prod.is_active or not prod.in_stock:
            flash(
                f'Barang "{prod.name}" saat ini tidak tersedia/stok habis. Hapus dari pilihan dulu.',
                "error",
            )
            return redirect(url_for("transactions.cart"))
        if g.user.vendor_profile and g.user.vendor_profile.id == prod.vendor_id:
            flash("Anda tidak dapat mengajukan pembelian ke toko Anda sendiri.", "error")
            return redirect(url_for("transactions.cart"))
        by_vendor.setdefault(prod.vendor_id, {"vendor": prod.vendor, "specs": []})
        by_vendor[prod.vendor_id]["specs"].append(
            {"product": prod, "variant": item.variant, "quantity": item.quantity}
        )

    created_codes = []
    for entry in by_vendor.values():
        req = _create_purchase_request_for_vendor(entry["vendor"], entry["specs"])
        created_codes.append(req.code)

    # Hapus item yang sudah diajukan dari keranjang
    for item in selected_items:
        db.session.delete(item)
    db.session.commit()

    flash(
        f"Berhasil membuat {len(created_codes)} pengajuan terpisah ({', '.join(created_codes)}). "
        "Menunggu konfirmasi rincian biaya dari vendor.",
        "success",
    )
    return redirect(url_for("transactions.my_orders"))


@bp.route("/ajukan-langsung/<int:product_id>", methods=["POST"])
@buyer_required
def direct_purchase_request(product_id: int):
    """Pengajuan pembelian langsung dari halaman Detail Produk."""
    product = db.session.get(Product, product_id)
    if not product or not product.is_active or not product.in_stock:
        flash("Maaf, barang tidak tersedia atau stok habis.", "error")
        return redirect(url_for("marketplace.home"))
    if g.user.vendor_profile and g.user.vendor_profile.id == product.vendor_id:
        flash("Anda tidak dapat membeli barang dari toko Anda sendiri.", "error")
        return redirect(url_for("marketplace.product_detail", product_id=product.id))

    variant = (request.form.get("variant") or product.variant_list[0]).strip()
    if variant not in product.variant_list:
        variant = product.variant_list[0]
    try:
        qty = max(1, min(99, int(request.form.get("quantity", 1))))
    except ValueError:
        qty = 1

    req = _create_purchase_request_for_vendor(
        product.vendor, [{"product": product, "variant": variant, "quantity": qty}]
    )
    db.session.commit()

    flash(
        f"Pengajuan {req.code} berhasil dikirim ke {product.vendor.store_name}. "
        "Tunggu konfirmasi rincian biaya sebelum membayar.",
        "success",
    )
    return redirect(url_for("transactions.my_orders"))


@bp.route("/pesanan")
@buyer_required
def my_orders():
    tab = request.args.get("tab", "semua")
    valid_tabs = {"semua", "unpaid", "packed", "shipped", "completed"}
    if tab not in valid_tabs:
        tab = "semua"

    # Pengajuan pending / ditolak tampil di bagian atas "Pengajuan ke vendor"
    requests_list = (
        PurchaseRequest.query.filter(
            PurchaseRequest.buyer_id == g.user.id,
            PurchaseRequest.status.in_(["pending", "rejected"]),
        )
        .options(joinedload(PurchaseRequest.vendor), joinedload(PurchaseRequest.items))
        .order_by(PurchaseRequest.created_at.desc())
        .all()
    )

    orders_q = (
        Order.query.filter_by(buyer_id=g.user.id)
        .options(
            joinedload(Order.vendor),
            joinedload(Order.purchase_request).joinedload(PurchaseRequest.items),
            joinedload(Order.reviews),
        )
        .order_by(Order.created_at.desc())
    )
    if tab != "semua":
        orders_q = orders_q.filter(Order.status == tab)
    orders = orders_q.all()

    return render_template(
        "transactions/orders.html",
        requests_list=requests_list,
        orders=orders,
        tab=tab,
    )


@bp.route("/pesanan/<int:order_id>")
@buyer_required
def order_detail(order_id: int):
    order = (
        Order.query.options(
            joinedload(Order.vendor),
            joinedload(Order.purchase_request).joinedload(PurchaseRequest.items),
            joinedload(Order.status_history),
            joinedload(Order.reviews),
        )
        .filter_by(id=order_id)
        .first()
    )
    if not order:
        abort(404)
    if order.buyer_id != g.user.id:
        abort(403)

    open_rating = request.args.get("rating") == "1"
    return render_template(
        "transactions/order_detail.html",
        order=order,
        open_rating=open_rating,
    )


@bp.route("/pembayaran/<int:order_id>", methods=["GET", "POST"])
@buyer_required
def payment_page(order_id: int):
    order = (
        Order.query.options(
            joinedload(Order.vendor),
            joinedload(Order.purchase_request).joinedload(PurchaseRequest.items),
        )
        .filter_by(id=order_id)
        .first()
    )
    if not order:
        abort(404)
    if order.buyer_id != g.user.id:
        abort(403)
    if order.status != "unpaid":
        flash("Pesanan ini sudah dibayar.", "info")
        return redirect(url_for("transactions.order_detail", order_id=order.id))

    # Ubah alamat pengiriman sebelum membayar (mockup 29_pembayaran_ubah_alamat.png)
    if request.method == "POST":
        new_address = (request.form.get("shipping_address") or "").strip()
        if not new_address:
            flash("Alamat penerima tidak boleh kosong.", "error")
        else:
            order.shipping_address = new_address
            g.user.shipping_address = new_address
            db.session.commit()
            flash("Alamat penerima berhasil diperbarui.", "success")
        return redirect(url_for("transactions.payment_page", order_id=order.id))

    return render_template("transactions/payment.html", order=order)


@bp.route("/pembayaran/<int:order_id>/buat-qr", methods=["POST"])
@buyer_required
def create_qris(order_id: int):
    """Membuat transaksi QRIS dinamis berlaku 10 menit dan mengembalikan SVG QR."""
    order = db.session.get(Order, order_id)
    if not order or order.buyer_id != g.user.id:
        abort(403)
    if order.status != "unpaid":
        return jsonify({"ok": False, "error": "Pesanan sudah dibayar."}), 400
    if order.purchase_request.status != "confirmed":
        return jsonify({"ok": False, "error": "Pengajuan belum dikonfirmasi vendor."}), 400

    # Tandai kode QR lama yang masih pending sebagai expired
    Payment.query.filter_by(order_id=order.id, status="pending").update({"status": "expired"})

    ref = f"QRIS-{order.order_number.replace('#', '')}-{secrets.token_hex(4).upper()}"
    expiry_minutes = current_app.config["QRIS_EXPIRY_MINUTES"]
    expires_at = utcnow() + timedelta(minutes=expiry_minutes)
    payload = f"JUSTIPS|QRIS|{ref}|{order.order_number}|{order.total_amount}|IDR"

    payment = Payment(
        order_id=order.id,
        reference_code=ref,
        amount=order.total_amount,
        status="pending",
        qr_payload=payload,
        expires_at=expires_at,
    )
    db.session.add(payment)
    db.session.commit()

    return jsonify(
        {
            "ok": True,
            "reference_code": ref,
            "amount_formatted": format_rupiah(order.total_amount),
            "order_number": order.order_number,
            "expires_in_seconds": expiry_minutes * 60,
            "qr_svg": generate_qris_svg(payload),
        }
    )


@bp.route("/pembayaran/webhook/qris", methods=["POST"])
@buyer_required
def qris_webhook_simulation():
    """
    Simulasi verifikasi callback/webhook Payment Gateway QRIS yang bersifat IDEMPOTENT.
    Sesuai PRD 7.12 & 15:
    - Memverifikasi transaksi berdasarkan reference_code dan masa berlaku 10 menit.
    - Webhook duplikat tidak akan membuat pembayaran atau perubahan status ganda.
    """
    data = request.get_json(silent=True) or {}
    ref = (data.get("reference_code") or "").strip()
    payment = Payment.query.filter_by(reference_code=ref).first()
    if not payment:
        return jsonify({"ok": False, "error": "Referensi pembayaran tidak ditemukan."}), 404

    order = payment.order
    if order.buyer_id != g.user.id:
        abort(403)

    # Idempotency check: jika sudah diproses sebelumnya, langsung kembalikan sukses tanpa duplikasi
    if payment.webhook_processed or payment.status == "paid":
        return jsonify(
            {
                "ok": True,
                "idempotent": True,
                "redirect_url": url_for("transactions.order_detail", order_id=order.id),
            }
        )

    # Cek kedaluwarsa 10 menit
    now = utcnow()
    if payment.expires_at < now or payment.status == "expired":
        payment.status = "expired"
        db.session.commit()
        return (
            jsonify(
                {
                    "ok": False,
                    "expired": True,
                    "error": "Kode QR kedaluwarsa. Silakan buat kode QR baru.",
                }
            ),
            400,
        )

    # Verifikasi sukses: tandai pembayaran lunas & dana ditahan
    payment.status = "paid"
    payment.paid_at = now
    payment.webhook_processed = True

    order.status = "packed"
    order.fund_status = "held"
    order.paid_at = now

    db.session.add(
        OrderStatusHistory(
            order_id=order.id,
            status="Pembayaran diterima",
            note=f"Pembayaran QRIS ({ref}) terverifikasi. Dana {format_rupiah(order.total_amount)} ditahan JusTips.",
            actor_name="Gateway QRIS (Simulasi)",
        )
    )
    create_notification(
        order.buyer_id,
        f"Pembayaran {order.order_number} berhasil",
        f"Dana {format_rupiah(order.total_amount)} ditahan aman JusTips hingga barang Anda terima.",
        "Lihat pesanan",
        url_for("transactions.order_detail", order_id=order.id),
    )
    create_notification(
        order.vendor.user_id,
        f"Pesanan {order.order_number} sudah dibayar",
        f"Dana ditahan · siap dikemas. Silakan mulai proses pengemasan untuk {order.buyer.full_name}.",
        "Lihat pesanan",
        url_for("vendor.order_detail", order_id=order.id),
    )
    db.session.commit()

    return jsonify(
        {
            "ok": True,
            "redirect_url": url_for("transactions.order_detail", order_id=order.id),
        }
    )


@bp.route("/pesanan/<int:order_id>/terima", methods=["POST"])
@buyer_required
def confirm_received(order_id: int):
    """Pembeli mengonfirmasi barang diterima -> pesanan Selesai & dana dicairkan ke vendor."""
    order = db.session.get(Order, order_id)
    if not order or order.buyer_id != g.user.id:
        abort(403)
    if order.status != "shipped":
        flash("Konfirmasi penerimaan hanya dapat dilakukan saat pesanan sedang dikirim.", "error")
        return redirect(url_for("transactions.order_detail", order_id=order.id))

    now = utcnow()
    order.status = "completed"
    order.fund_status = "released"
    order.issue_reported = False
    order.completed_at = now

    db.session.add(
        OrderStatusHistory(
            order_id=order.id,
            status="Selesai",
            note="Pembeli mengonfirmasi barang diterima. Dana dicairkan ke vendor.",
            actor_name=g.user.full_name,
        )
    )
    create_notification(
        order.vendor.user_id,
        f"Pesanan {order.order_number} selesai · dana cair",
        f"{g.user.full_name} telah mengonfirmasi penerimaan barang. Dana {format_rupiah(order.total_amount)} dicairkan.",
        "Lihat pesanan",
        url_for("vendor.order_detail", order_id=order.id),
    )
    db.session.commit()

    flash("Pesanan selesai dan dana telah diteruskan ke vendor. Yuk beri rating!", "success")
    return redirect(url_for("transactions.order_detail", order_id=order.id, rating=1))


@bp.route("/pesanan/<int:order_id>/lapor-masalah", methods=["POST"])
@buyer_required
def report_issue(order_id: int):
    """Pembeli melaporkan masalah saat dana masih ditahan -> pencairan dana ditunda."""
    order = db.session.get(Order, order_id)
    if not order or order.buyer_id != g.user.id:
        abort(403)
    if order.status != "shipped":
        flash("Pelaporan masalah hanya berlaku pada pesanan yang sedang dikirim.", "error")
        return redirect(url_for("transactions.order_detail", order_id=order.id))

    note = (request.form.get("issue_note") or "Pembeli melaporkan kendala barang/pengiriman.").strip()
    order.issue_reported = True
    order.issue_note = note
    order.fund_status = "disputed"

    db.session.add(
        OrderStatusHistory(
            order_id=order.id,
            status="Dilaporkan bermasalah",
            note=f"Pencairan dana ditunda: {note}",
            actor_name=g.user.full_name,
        )
    )
    create_notification(
        order.vendor.user_id,
        f"Laporan masalah pada {order.order_number}",
        f"{g.user.full_name} melaporkan kendala. Pencairan dana ditunda sementara. Silakan hubungi pembeli.",
        "Lihat pesanan",
        url_for("vendor.order_detail", order_id=order.id),
    )
    db.session.commit()

    flash("Laporan masalah dicatat. Pencairan dana ke vendor ditunda sampai masalah selesai.", "info")
    return redirect(url_for("transactions.order_detail", order_id=order.id))


@bp.route("/pesanan/<int:order_id>/batalkan-masalah", methods=["POST"])
@buyer_required
def cancel_issue(order_id: int):
    order = db.session.get(Order, order_id)
    if not order or order.buyer_id != g.user.id:
        abort(403)
    if order.issue_reported and order.status == "shipped":
        order.issue_reported = False
        order.issue_note = ""
        order.fund_status = "held"
        db.session.add(
            OrderStatusHistory(
                order_id=order.id,
                status="Laporan masalah dibatalkan",
                note="Pembeli membatalkan laporan masalah. Jadwal pencairan otomatis kembali aktif.",
                actor_name=g.user.full_name,
            )
        )
        db.session.commit()
        flash("Laporan masalah dibatalkan.", "success")
    return redirect(url_for("transactions.order_detail", order_id=order.id))


@bp.route("/pesanan/<int:order_id>/demo-majukan-7-hari", methods=["POST"])
@buyer_required
def demo_advance_7_days(order_id: int):
    """Tombol prototipe sesuai mockup 49: memajukan waktu 7 hari untuk menguji pencairan otomatis."""
    order = db.session.get(Order, order_id)
    if not order or order.buyer_id != g.user.id:
        abort(403)
    if order.status == "shipped" and not order.issue_reported:
        order.auto_release_at = utcnow() - timedelta(minutes=1)
        db.session.commit()
        process_auto_complete_orders()
        flash("Simulasi +7 hari selesai: pesanan selesai otomatis dan dana dicairkan ke vendor.", "success")
        return redirect(url_for("transactions.order_detail", order_id=order.id, rating=1))
    flash("Simulasi 7 hari tidak dapat dijalankan saat ada laporan masalah.", "error")
    return redirect(url_for("transactions.order_detail", order_id=order.id))


@bp.route("/pesanan/<int:order_id>/ulasan", methods=["POST"])
@buyer_required
def submit_review(order_id: int):
    """Menyimpan rating 1–5 dan ulasan setelah pesanan selesai (PRD 13.5)."""
    order = db.session.get(Order, order_id)
    if not order or order.buyer_id != g.user.id:
        abort(403)
    if order.status != "completed":
        flash("Rating hanya dapat diberikan setelah pesanan selesai.", "error")
        return redirect(url_for("transactions.order_detail", order_id=order.id))
    if order.has_review:
        flash("Anda sudah memberikan rating untuk pesanan ini.", "info")
        return redirect(url_for("transactions.order_detail", order_id=order.id))

    try:
        rating = int(request.form.get("rating", 5))
    except ValueError:
        rating = 5
    rating = max(1, min(5, rating))
    comment = (request.form.get("comment") or "").strip()

    first_item = order.purchase_request.items[0] if order.purchase_request.items else None
    review = Review(
        order_id=order.id,
        product_id=first_item.product_id if first_item else None,
        buyer_id=g.user.id,
        vendor_id=order.vendor_id,
        rating=rating,
        comment=comment or "Pesanan diterima dengan baik.",
    )
    db.session.add(review)
    create_notification(
        order.vendor.user_id,
        f"Ulasan baru ({rating}★) untuk {order.order_number}",
        f'{g.user.full_name}: "{review.comment}"',
        "Lihat ulasan",
        url_for("vendor.order_detail", order_id=order.id),
    )
    db.session.commit()
    flash("Terima kasih! Rating dan ulasan Anda berhasil disimpan.", "success")
    return redirect(url_for("transactions.order_detail", order_id=order.id))
