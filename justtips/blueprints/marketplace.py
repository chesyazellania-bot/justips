"""
Blueprint Marketplace: Beranda, Jelajahi Negara, Kategori Produk, Daftar Vendor,
Profil Vendor, Detail Produk, Pencarian & Filter, dan Barang Tersimpan.
"""
from flask import Blueprint, abort, flash, g, jsonify, redirect, render_template, request, url_for
from sqlalchemy.orm import joinedload

from justtips.extensions import db
from justtips.models import Category, Favorite, Product, Review, VendorProfile
from justtips.utils import (
    buyer_required,
    get_country_by_slug,
    get_country_shipping,
    login_required,
)

bp = Blueprint("marketplace", __name__)


def _fav_product_ids() -> set[int]:
    if not g.user:
        return set()
    return {f.product_id for f in Favorite.query.filter_by(user_id=g.user.id).all()}


@bp.route("/beranda")
@login_required
def home():
    show_all = request.args.get("semua") == "1"
    products_q = (
        Product.query.join(VendorProfile)
        .filter(Product.is_active.is_(True), VendorProfile.is_active.is_(True))
        .options(joinedload(Product.vendor), joinedload(Product.category))
        .order_by(Product.created_at.desc())
    )
    all_products = products_q.all()
    initial_limit = 12
    visible_products = all_products if show_all else all_products[:initial_limit]
    remaining_count = max(0, len(all_products) - len(visible_products))

    return render_template(
        "marketplace/beranda.html",
        products=visible_products,
        remaining_count=remaining_count,
        show_all=show_all,
        fav_ids=_fav_product_ids(),
    )


@bp.route("/negara")
@login_required
def countries():
    return render_template("marketplace/negara.html")


@bp.route("/negara/<slug>")
@login_required
def country_detail(slug: str):
    country = get_country_by_slug(slug)
    if not country:
        abort(404)
    products = (
        Product.query.join(VendorProfile)
        .filter(
            Product.is_active.is_(True),
            VendorProfile.is_active.is_(True),
            db.func.lower(VendorProfile.country) == country["name"].lower(),
        )
        .options(joinedload(Product.vendor), joinedload(Product.category))
        .order_by(Product.created_at.desc())
        .all()
    )
    return render_template(
        "marketplace/negara_detail.html",
        country=country,
        products=products,
        fav_ids=_fav_product_ids(),
    )


@bp.route("/kategori")
@login_required
def categories():
    return render_template("marketplace/kategori.html")


@bp.route("/kategori/<slug>")
@login_required
def category_detail(slug: str):
    category = Category.query.filter_by(slug=slug).first()
    if not category:
        abort(404)
    products = (
        Product.query.join(VendorProfile)
        .filter(
            Product.is_active.is_(True),
            VendorProfile.is_active.is_(True),
            Product.category_id == category.id,
        )
        .options(joinedload(Product.vendor), joinedload(Product.category))
        .order_by(Product.created_at.desc())
        .all()
    )
    return render_template(
        "marketplace/kategori_detail.html",
        category=category,
        products=products,
        fav_ids=_fav_product_ids(),
    )


@bp.route("/daftar-vendor-toko")
@login_required
def vendor_list():
    country_filter = (request.args.get("negara") or "").strip()
    cat_filter = (request.args.get("kategori") or "").strip()

    query = VendorProfile.query.filter_by(is_active=True).order_by(
        VendorProfile.created_at.desc()
    )
    if country_filter:
        query = query.filter(db.func.lower(VendorProfile.country) == country_filter.lower())
    if cat_filter:
        query = query.join(VendorProfile.categories).filter(Category.slug == cat_filter)

    vendors = query.all()
    return render_template(
        "marketplace/vendor_list.html",
        vendors=vendors,
        country_filter=country_filter,
        cat_filter=cat_filter,
    )


@bp.route("/toko/<int:vendor_id>")
@login_required
def vendor_profile(vendor_id: int):
    vendor = db.session.get(VendorProfile, vendor_id)
    if not vendor or not vendor.is_active:
        abort(404)

    tab = request.args.get("tab", "barang")
    if tab not in ("barang", "ulasan"):
        tab = "barang"

    products = (
        Product.query.filter_by(vendor_id=vendor.id, is_active=True)
        .options(joinedload(Product.category))
        .order_by(Product.created_at.desc())
        .all()
    )
    reviews = (
        Review.query.filter_by(vendor_id=vendor.id)
        .order_by(Review.created_at.desc())
        .all()
    )
    is_own_store = bool(g.user.vendor_profile and g.user.vendor_profile.id == vendor.id)

    return render_template(
        "marketplace/vendor_profile.html",
        vendor=vendor,
        tab=tab,
        products=products,
        reviews=reviews,
        is_own_store=is_own_store,
        fav_ids=_fav_product_ids(),
    )


@bp.route("/produk/<int:product_id>")
@login_required
def product_detail(product_id: int):
    product = (
        Product.query.options(joinedload(Product.vendor), joinedload(Product.category))
        .filter_by(id=product_id, is_active=True)
        .first()
    )
    if not product or not product.vendor.is_active:
        abort(404)

    estimated_shipping = get_country_shipping(product.vendor.country)
    reviews = (
        Review.query.filter_by(product_id=product.id)
        .order_by(Review.created_at.desc())
        .all()
    )
    is_saved = product.id in _fav_product_ids()
    is_own_product = bool(
        g.user.vendor_profile and g.user.vendor_profile.id == product.vendor_id
    )

    return render_template(
        "marketplace/product_detail.html",
        product=product,
        estimated_shipping=estimated_shipping,
        reviews=reviews,
        is_saved=is_saved,
        is_own_product=is_own_product,
    )


@bp.route("/cari")
@login_required
def search():
    # Pada mode vendor, pencarian header memfilter halaman Pesanan toko berdasarkan nama pembeli
    if g.active_mode == "vendor" and request.args.get("dari_header") == "1":
        return redirect(url_for("vendor.orders", q=request.args.get("q", "")))

    q = (request.args.get("q") or "").strip()
    country = (request.args.get("negara") or "").strip()
    category_slug = (request.args.get("kategori") or "").strip()
    min_price_raw = (request.args.get("harga_min") or "").strip()
    max_price_raw = (request.args.get("harga_max") or "").strip()
    max_shipping_raw = (request.args.get("ongkir_max") or "").strip()
    sort_by = (request.args.get("urut") or "relevan").strip()

    error_msg = None
    min_price = int(min_price_raw) if min_price_raw.isdigit() else None
    max_price = int(max_price_raw) if max_price_raw.isdigit() else None
    max_shipping = int(max_shipping_raw) if max_shipping_raw.isdigit() else None

    if min_price is not None and max_price is not None and min_price > max_price:
        error_msg = "Harga minimum tidak boleh lebih besar dari harga maksimum."

    query = (
        Product.query.join(VendorProfile)
        .join(Category)
        .filter(Product.is_active.is_(True), VendorProfile.is_active.is_(True))
        .options(joinedload(Product.vendor), joinedload(Product.category))
    )

    if q:
        like = f"%{q}%"
        query = query.filter(
            db.or_(
                Product.name.ilike(like),
                Product.description.ilike(like),
                VendorProfile.store_name.ilike(like),
                VendorProfile.country.ilike(like),
                VendorProfile.city.ilike(like),
                Category.name.ilike(like),
            )
        )
    if country:
        query = query.filter(db.func.lower(VendorProfile.country) == country.lower())
    if category_slug:
        query = query.filter(Category.slug == category_slug)
    if min_price is not None and not error_msg:
        query = query.filter(Product.price >= min_price)
    if max_price is not None and not error_msg:
        query = query.filter(Product.price <= max_price)

    products = query.all()

    # Filter berdasarkan estimasi ongkir maksimum per negara asal barang
    if max_shipping is not None:
        products = [
            p for p in products if get_country_shipping(p.vendor.country) <= max_shipping
        ]

    if sort_by == "harga_terendah":
        products.sort(key=lambda p: p.price)
    elif sort_by == "harga_tertinggi":
        products.sort(key=lambda p: p.price, reverse=True)
    elif sort_by == "rating":
        products.sort(key=lambda p: p.rating_value, reverse=True)

    # Blok "Vendor yang cocok" jika kata kunci cocok dengan vendor atau negara
    matching_vendors = []
    if q:
        like = f"%{q}%"
        matching_vendors = (
            VendorProfile.query.filter(
                VendorProfile.is_active.is_(True),
                db.or_(
                    VendorProfile.store_name.ilike(like),
                    VendorProfile.country.ilike(like),
                    VendorProfile.city.ilike(like),
                ),
            )
            .limit(4)
            .all()
        )

    return render_template(
        "marketplace/search.html",
        products=products,
        matching_vendors=matching_vendors,
        fav_ids=_fav_product_ids(),
        error_msg=error_msg,
        filters={
            "q": q,
            "negara": country,
            "kategori": category_slug,
            "harga_min": min_price_raw,
            "harga_max": max_price_raw,
            "ongkir_max": max_shipping_raw,
            "urut": sort_by,
        },
    )


@bp.route("/tersimpan")
@buyer_required
def saved_products():
    country_filter = (request.args.get("negara") or "").strip()
    favs = (
        Favorite.query.filter_by(user_id=g.user.id)
        .join(Product)
        .join(VendorProfile)
        .options(joinedload(Favorite.product).joinedload(Product.vendor))
        .order_by(Favorite.created_at.desc())
        .all()
    )
    if country_filter:
        favs = [
            f
            for f in favs
            if f.product.vendor.country.lower() == country_filter.lower()
        ]
    return render_template(
        "marketplace/saved.html",
        favorites=favs,
        country_filter=country_filter,
        fav_ids=_fav_product_ids(),
    )


@bp.route("/tersimpan/toggle/<int:product_id>", methods=["POST"])
@login_required
def toggle_favorite(product_id: int):
    product = db.session.get(Product, product_id)
    if not product:
        abort(404)

    existing = Favorite.query.filter_by(user_id=g.user.id, product_id=product.id).first()
    if existing:
        db.session.delete(existing)
        saved = False
    else:
        db.session.add(Favorite(user_id=g.user.id, product_id=product.id))
        saved = True
    db.session.commit()

    if request.is_json or request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"ok": True, "saved": saved})

    flash(
        "Barang ditambahkan ke Barang Tersimpan."
        if saved
        else "Barang dihapus dari Barang Tersimpan.",
        "success",
    )
    return redirect(request.referrer or url_for("marketplace.home"))
