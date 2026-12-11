"""
Blueprint Vendor (Sisi Toko):
- Dasbor Vendor (4 kartu metrik, Pengajuan terbaru, Pesanan berjalan)
- Pengajuan Masuk (Terima & konfirmasi ongkir + biaya impor / Tolak)
- Pesanan Toko (tab Semua, Belum bayar, Perlu dikemas, Dikemas, Dikirim, Selesai + pencarian)
- Detail Pesanan Vendor (Mulai kemas, checklist 4 tahap, input nomor resi & Kirim barang)
- Katalog Barang (CRUD produk + toggle stok)
- Edit Profil Toko
"""
from datetime import timedelta
from flask import (
    Blueprint,
    abort,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    url_for,
)
from sqlalchemy.orm import joinedload

from justtips.extensions import db
from justtips.models import (
    Category,
    Order,
    OrderStatusHistory,
    Product,
    PurchaseRequest,
    User,
    utcnow,
)
from justtips.utils import (
    create_notification,
    format_rupiah,
    generate_order_number,
    save_uploaded_file,
    vendor_required,
)

bp = Blueprint("vendor", __name__, url_prefix="/vendor")


@bp.route("/dasbor")
@vendor_required
def dashboard():
    vp = g.user.vendor_profile

    pending_requests = (
        PurchaseRequest.query.filter_by(vendor_id=vp.id, status="pending")
        .options(joinedload(PurchaseRequest.buyer), joinedload(PurchaseRequest.items))
        .order_by(PurchaseRequest.created_at.desc())
        .all()
    )
    active_orders = (
        Order.query.filter(
            Order.vendor_id == vp.id, Order.status.in_(["packed", "shipped"])
        )
        .options(
            joinedload(Order.buyer),
            joinedload(Order.purchase_request).joinedload(PurchaseRequest.items),
        )
        .order_by(Order.created_at.desc())
        .all()
    )
    all_orders = Order.query.filter_by(vendor_id=vp.id).all()

    metrics = {
        "new_requests": len(pending_requests),
        "packing_orders": sum(1 for o in all_orders if o.status == "packed"),
        "funds_released": sum(o.total_amount for o in all_orders if o.fund_status == "released"),
        "funds_held": sum(
            o.total_amount for o in all_orders if o.fund_status in ("held", "disputed")
        ),
    }

    return render_template(
        "vendor/dashboard.html",
        vendor=vp,
        metrics=metrics,
        latest_requests=pending_requests[:3],
        active_orders=active_orders[:3],
    )


@bp.route("/pengajuan")
@vendor_required
def requests_list():
    vp = g.user.vendor_profile
    all_reqs = (
        PurchaseRequest.query.filter_by(vendor_id=vp.id)
        .options(joinedload(PurchaseRequest.buyer), joinedload(PurchaseRequest.items))
        .order_by(PurchaseRequest.created_at.desc())
        .all()
    )
    return render_template("vendor/requests.html", vendor=vp, requests_list=all_reqs)


@bp.route("/pengajuan/<int:req_id>/terima", methods=["POST"])
@vendor_required
def accept_request(req_id: int):
    """
    Vendor menerima pengajuan dan mengirim rincian biaya (ongkir + biaya impor)
    dalam satu aksi sesuai mockup 04_pengajuan_isi_ongkir_dan_biaya_impor.png.
    """
    vp = g.user.vendor_profile
    req = db.session.get(PurchaseRequest, req_id)
    if not req:
        abort(404)
    if req.vendor_id != vp.id:
        abort(403)
    if req.status != "pending":
        flash("Pengajuan ini sudah diproses sebelumnya.", "info")
        return redirect(request.referrer or url_for("vendor.requests_list"))

    try:
        shipping_fee = int(request.form.get("shipping_fee", req.shipping_fee))
        import_fee = int(request.form.get("import_fee", 0))
    except ValueError:
        flash("Ongkir dan biaya impor harus berupa angka bulat yang valid.", "error")
        return redirect(request.referrer or url_for("vendor.requests_list"))

    if shipping_fee < 0 or import_fee < 0:
        flash("Ongkir dan biaya impor tidak boleh bernilai negatif.", "error")
        return redirect(request.referrer or url_for("vendor.requests_list"))

    # Hitung total di backend dari snapshot pengajuan
    total_amount = req.items_subtotal + req.service_subtotal + shipping_fee + import_fee
    now = utcnow()
    req.shipping_fee = shipping_fee
    req.import_fee = import_fee
    req.total_amount = total_amount
    req.status = "confirmed"
    req.decided_at = now

    order = Order(
        order_number=generate_order_number(),
        request_id=req.id,
        buyer_id=req.buyer_id,
        vendor_id=vp.id,
        status="unpaid",
        fund_status="unpaid",
        shipping_address=req.shipping_address,
        shipping_estimate=f"{vp.shipping_estimate} setelah pembayaran",
        items_subtotal=req.items_subtotal,
        service_subtotal=req.service_subtotal,
        shipping_fee=shipping_fee,
        import_fee=import_fee,
        total_amount=total_amount,
    )
    db.session.add(order)
    db.session.flush()

    db.session.add(
        OrderStatusHistory(
            order_id=order.id,
            status="Pesanan diajukan",
            note=f"Pengajuan {req.code} diajukan pembeli.",
            actor_name=req.buyer.full_name,
            created_at=req.created_at,
        )
    )
    db.session.add(
        OrderStatusHistory(
            order_id=order.id,
            status="Rincian biaya dikonfirmasi",
            note=(
                f"Ongkir {format_rupiah(shipping_fee)}, biaya impor {format_rupiah(import_fee)}, "
                f"total {format_rupiah(total_amount)}."
            ),
            actor_name=vp.store_name,
            created_at=now,
        )
    )
    create_notification(
        req.buyer_id,
        f"Rincian biaya dari {vp.store_name} ({order.order_number})",
        f"Pengajuan {req.code} diterima. Total {format_rupiah(total_amount)} siap dibayar via QRIS.",
        "Bayar sekarang",
        url_for("transactions.payment_page", order_id=order.id),
    )
    db.session.commit()

    flash(
        f"Pengajuan {req.code} diterima dan pesanan {order.order_number} dikirim ke pembeli untuk dibayar.",
        "success",
    )
    return redirect(request.referrer or url_for("vendor.dashboard"))


@bp.route("/pengajuan/<int:req_id>/tolak", methods=["POST"])
@vendor_required
def reject_request(req_id: int):
    vp = g.user.vendor_profile
    req = db.session.get(PurchaseRequest, req_id)
    if not req:
        abort(404)
    if req.vendor_id != vp.id:
        abort(403)
    if req.status != "pending":
        flash("Pengajuan ini sudah diproses sebelumnya.", "info")
        return redirect(request.referrer or url_for("vendor.requests_list"))

    reason = (request.form.get("reason") or "Stok sedang tidak tersedia di toko luar negeri.").strip()
    req.status = "rejected"
    req.rejection_reason = reason
    req.decided_at = utcnow()

    create_notification(
        req.buyer_id,
        f"Pengajuan {req.code} ditolak oleh {vp.store_name}",
        f"Alasan: {reason}. Anda dapat menghubungi vendor atau memilih produk lain.",
        "Lihat pesanan",
        url_for("transactions.my_orders"),
    )
    db.session.commit()

    flash(f"Pengajuan {req.code} telah ditolak.", "info")
    return redirect(request.referrer or url_for("vendor.dashboard"))


@bp.route("/pesanan")
@vendor_required
def orders():
    vp = g.user.vendor_profile
    tab = request.args.get("tab", "semua")
    q = (request.args.get("q") or "").strip()

    query = (
        Order.query.filter_by(vendor_id=vp.id)
        .join(User, Order.buyer_id == User.id)
        .options(
            joinedload(Order.buyer),
            joinedload(Order.purchase_request).joinedload(PurchaseRequest.items),
        )
        .order_by(Order.created_at.desc())
    )

    if q:
        like = f"%{q}%"
        query = query.filter(
            db.or_(User.full_name.ilike(like), Order.order_number.ilike(like))
        )

    if tab == "unpaid":
        query = query.filter(Order.status == "unpaid")
    elif tab == "perlu_dikemas":
        query = query.filter(Order.status == "packed", Order.packing_started.is_(False))
    elif tab == "dikemas":
        query = query.filter(Order.status == "packed", Order.packing_started.is_(True))
    elif tab == "shipped":
        query = query.filter(Order.status == "shipped")
    elif tab == "completed":
        query = query.filter(Order.status == "completed")

    order_list = query.all()
    return render_template(
        "vendor/orders.html",
        vendor=vp,
        orders=order_list,
        tab=tab,
        q=q,
    )


@bp.route("/pesanan/<int:order_id>")
@vendor_required
def order_detail(order_id: int):
    vp = g.user.vendor_profile
    order = (
        Order.query.options(
            joinedload(Order.buyer),
            joinedload(Order.purchase_request).joinedload(PurchaseRequest.items),
            joinedload(Order.status_history),
            joinedload(Order.reviews),
        )
        .filter_by(id=order_id)
        .first()
    )
    if not order:
        abort(404)
    if order.vendor_id != vp.id:
        abort(403)

    return render_template("vendor/order_detail.html", vendor=vp, order=order)


@bp.route("/pesanan/<int:order_id>/mulai-kemas", methods=["POST"])
@vendor_required
def start_packing(order_id: int):
    vp = g.user.vendor_profile
    order = db.session.get(Order, order_id)
    if not order or order.vendor_id != vp.id:
        abort(403)
    if order.status != "packed":
        flash("Status pesanan tidak valid untuk mulai dikemas.", "error")
        return redirect(url_for("vendor.order_detail", order_id=order.id))

    order.packing_started = True
    order.packed_at = utcnow()
    db.session.add(
        OrderStatusHistory(
            order_id=order.id,
            status="Barang dibeli & dikemas",
            note="Vendor mulai memproses pembelian dan pengemasan barang (0/4).",
            actor_name=vp.store_name,
        )
    )
    create_notification(
        order.buyer_id,
        f"Pesanan {order.order_number} mulai dikemas",
        f"{vp.store_name} sedang memproses barang Anda.",
        "Lihat pesanan",
        url_for("transactions.order_detail", order_id=order.id),
    )
    db.session.commit()
    return redirect(url_for("vendor.order_detail", order_id=order.id))


@bp.route("/pesanan/<int:order_id>/tahap-kemas", methods=["POST"])
@vendor_required
def advance_packing_step(order_id: int):
    vp = g.user.vendor_profile
    order = db.session.get(Order, order_id)
    if not order or order.vendor_id != vp.id:
        abort(403)
    if order.status != "packed":
        return redirect(url_for("vendor.order_detail", order_id=order.id))

    steps = current_app.config["PACKING_STEPS"]
    if not order.packing_started:
        order.packing_started = True
        order.packed_at = utcnow()

    if order.packing_step < len(steps):
        step_name = steps[order.packing_step]
        order.packing_step += 1
        db.session.add(
            OrderStatusHistory(
                order_id=order.id,
                status=f"Pengemasan {order.packing_step}/{len(steps)}",
                note=f"Tahap selesai: {step_name}.",
                actor_name=vp.store_name,
            )
        )
        db.session.commit()
        flash(f'Tahap "{step_name}" ditandai selesai ({order.packing_step}/4).', "success")
    return redirect(url_for("vendor.order_detail", order_id=order.id))


@bp.route("/pesanan/<int:order_id>/kirim", methods=["POST"])
@vendor_required
def ship_order(order_id: int):
    vp = g.user.vendor_profile
    order = db.session.get(Order, order_id)
    if not order or order.vendor_id != vp.id:
        abort(403)
    if order.status != "packed" or order.packing_step < 4:
        flash("Selesaikan seluruh 4 tahap pengemasan sebelum mengirim barang.", "error")
        return redirect(url_for("vendor.order_detail", order_id=order.id))

    resi = (request.form.get("tracking_number") or "").strip()
    if not resi:
        flash("Nomor resi wajib diisi sebelum menandai barang dikirim.", "error")
        return redirect(url_for("vendor.order_detail", order_id=order.id))

    now = utcnow()
    auto_days = current_app.config["AUTO_COMPLETE_DAYS"]
    order.status = "shipped"
    order.tracking_number = resi
    order.shipped_at = now
    order.auto_release_at = now + timedelta(days=auto_days)

    db.session.add(
        OrderStatusHistory(
            order_id=order.id,
            status="Dikirim",
            note=f"Barang dikirim dengan nomor resi {resi}.",
            actor_name=vp.store_name,
        )
    )
    create_notification(
        order.buyer_id,
        f"Pesanan {order.order_number} telah dikirim!",
        f"Nomor resi: {resi}. Lacak pesanan dan konfirmasi jika barang sudah tiba.",
        "Lacak pesanan",
        url_for("transactions.order_detail", order_id=order.id),
    )
    db.session.commit()
    flash(f"Pesanan {order.order_number} ditandai Dikirim dengan resi {resi}.", "success")
    return redirect(url_for("vendor.order_detail", order_id=order.id))


@bp.route("/katalog", methods=["GET", "POST"])
@vendor_required
def catalog():
    vp = g.user.vendor_profile
    categories = Category.query.order_by(Category.sort_order.asc()).all()
    edit_id = request.args.get("ubah", type=int)
    editing_product = None
    if edit_id:
        cand = db.session.get(Product, edit_id)
        if cand and cand.vendor_id == vp.id and cand.is_active:
            editing_product = cand

    if request.method == "POST":
        product_id = request.form.get("product_id", type=int)
        name = (request.form.get("name") or "").strip()
        desc = (request.form.get("description") or "").strip()
        variants = (request.form.get("variants") or "Natural, Hitam").strip()
        try:
            price = int(request.form.get("price", 0))
            service_fee = int(request.form.get("service_fee", 0))
            category_id = int(request.form.get("category_id", 0))
        except ValueError:
            price = -1
            service_fee = -1
            category_id = 0

        if not name or price <= 0 or service_fee < 0 or not category_id:
            flash("Isi nama barang, harga (> 0), harga jasa (>= 0), dan kategori dengan valid.", "error")
            return redirect(url_for("vendor.catalog", ubah=product_id) if product_id else url_for("vendor.catalog"))

        img_path = save_uploaded_file(request.files.get("image"), "prod")

        if product_id:
            prod = db.session.get(Product, product_id)
            if not prod or prod.vendor_id != vp.id:
                abort(403)
            prod.name = name
            prod.price = price
            prod.service_fee = service_fee
            prod.category_id = category_id
            prod.description = desc
            prod.variants = variants or "Natural"
            if img_path:
                prod.image_path = img_path
            db.session.commit()
            flash(f'Perubahan pada "{prod.name}" berhasil disimpan.', "success")
        else:
            prod = Product(
                vendor_id=vp.id,
                category_id=category_id,
                name=name,
                price=price,
                service_fee=service_fee,
                description=desc,
                variants=variants or "Natural",
                image_path=img_path,
                in_stock=True,
                is_active=True,
                base_rating=0.0,
                base_review_count=0,
            )
            db.session.add(prod)
            db.session.commit()
            flash(f'"{prod.name}" ditambahkan ke katalog toko Anda.', "success")
        return redirect(url_for("vendor.catalog"))

    products = (
        Product.query.filter_by(vendor_id=vp.id, is_active=True)
        .options(joinedload(Product.category))
        .order_by(Product.created_at.desc())
        .all()
    )
    return render_template(
        "vendor/catalog.html",
        vendor=vp,
        products=products,
        categories=categories,
        editing_product=editing_product,
    )


@bp.route("/katalog/<int:product_id>/stok", methods=["POST"])
@vendor_required
def toggle_stock(product_id: int):
    vp = g.user.vendor_profile
    prod = db.session.get(Product, product_id)
    if not prod or prod.vendor_id != vp.id:
        abort(403)
    prod.in_stock = not prod.in_stock
    db.session.commit()
    flash(
        f'Stok "{prod.name}" diubah menjadi {"Tersedia" if prod.in_stock else "Stok habis"}.',
        "info",
    )
    return redirect(url_for("vendor.catalog"))


@bp.route("/katalog/<int:product_id>/hapus", methods=["POST"])
@vendor_required
def delete_product(product_id: int):
    vp = g.user.vendor_profile
    prod = db.session.get(Product, product_id)
    if not prod or prod.vendor_id != vp.id:
        abort(403)
    # Soft delete agar riwayat transaksi lama tetap utuh
    prod.is_active = False
    prod.in_stock = False
    db.session.commit()
    flash(f'"{prod.name}" telah dihapus dari katalog aktif.', "info")
    return redirect(url_for("vendor.catalog"))


@bp.route("/edit-toko", methods=["GET", "POST"])
@vendor_required
def edit_store():
    vp = g.user.vendor_profile
    categories = Category.query.order_by(Category.sort_order.asc()).all()

    if request.method == "POST":
        store_name = (request.form.get("store_name") or "").strip()
        country = (request.form.get("country") or vp.country).strip()
        city = (request.form.get("city") or "").strip()
        desc = (request.form.get("description") or "").strip()
        shipping_estimate = (request.form.get("shipping_estimate") or vp.shipping_estimate).strip()
        cat_ids = [int(c) for c in request.form.getlist("category_ids") if c.isdigit()]
        logo_icon = request.form.get("logo_icon") or vp.logo_icon
        logo_color = request.form.get("logo_color") or vp.logo_color
        logo_img = save_uploaded_file(request.files.get("logo_file"), "logo")

        if not store_name or not city:
            flash("Nama toko dan kota domisili wajib diisi.", "error")
        elif not cat_ids:
            flash("Pilih minimal satu jenis barang yang diterima toko.", "error")
        else:
            vp.store_name = store_name
            vp.country = country
            vp.city = city
            vp.description = desc
            vp.shipping_estimate = shipping_estimate
            vp.logo_color = logo_color
            if logo_img:
                vp.logo_image = logo_img
                vp.logo_type = "image"
            elif logo_icon == "initials":
                vp.logo_type = "initials"
                vp.logo_icon = "initials"
                vp.logo_image = ""
            else:
                vp.logo_type = "icon"
                vp.logo_icon = logo_icon
                vp.logo_image = ""

            vp.categories = [c for c in categories if c.id in cat_ids]
            db.session.commit()
            flash("Profil toko berhasil diperbarui.", "success")
            return redirect(url_for("vendor.edit_store"))

    selected_cat_ids = {c.id for c in vp.categories}
    return render_template(
        "vendor/edit_store.html",
        vendor=vp,
        categories=categories,
        selected_cat_ids=selected_cat_ids,
    )
