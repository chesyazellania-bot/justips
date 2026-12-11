"""
Blueprint Auth: Masuk (Pembeli/Vendor), Daftar Pembeli (validasi 17+),
Lupa Password 3 langkah, Pendaftaran Vendor 4 langkah, Beralih Mode, dan Keluar.
"""
from datetime import date, datetime
from flask import (
    Blueprint,
    current_app,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

from justtips.extensions import db
from justtips.models import Category, Product, User, VendorProfile
from justtips.utils import (
    calculate_age,
    create_notification,
    login_required,
    save_uploaded_file,
)

bp = Blueprint("auth", __name__)


def _parse_date(val: str) -> date | None:
    try:
        return datetime.strptime(val.strip(), "%Y-%m-%d").date()
    except (ValueError, AttributeError):
        return None


@bp.route("/masuk", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(
            url_for("vendor.dashboard") if g.active_mode == "vendor" else url_for("marketplace.home")
        )

    active_tab = request.args.get("tab", "buyer")
    if active_tab not in ("buyer", "vendor"):
        active_tab = "buyer"

    error_msg = None
    identifier = ""

    if request.method == "POST":
        active_tab = request.form.get("tab", "buyer")
        identifier = (request.form.get("identifier") or "").strip().lower()
        password = request.form.get("password") or ""
        remember = bool(request.form.get("remember"))

        # Pesan error generik sesuai PRD Bagian 7.1 & 15 agar tidak membocorkan keberadaan akun
        generic_err = "Email/username atau password salah. Periksa kembali data masuk Anda."

        user = User.query.filter(
            (db.func.lower(User.email) == identifier)
            | (db.func.lower(User.username) == identifier)
        ).first()

        if not user or not user.check_password(password):
            error_msg = generic_err
        elif active_tab == "vendor" and not user.vendor_profile:
            error_msg = "Akun ini belum memiliki toko vendor. Silakan masuk di tab Pembeli atau daftar menjadi vendor."
        else:
            session.clear()
            session["user_id"] = user.id
            session["active_mode"] = "vendor" if (active_tab == "vendor" and user.vendor_profile) else "buyer"
            session.permanent = remember
            next_url = request.args.get("next") or request.form.get("next")
            if next_url and next_url.startswith("/"):
                return redirect(next_url)
            if session["active_mode"] == "vendor":
                return redirect(url_for("vendor.dashboard"))
            return redirect(url_for("marketplace.home"))

    return render_template(
        "auth/login.html",
        active_tab=active_tab,
        error_msg=error_msg,
        identifier=identifier,
    )


@bp.route("/masuk/demo/<role>", methods=["POST"])
def demo_login(role: str):
    """Tombol cepat akun demo untuk keperluan uji coba prototipe (seperti pada mockup)."""
    if role == "vendor":
        user = User.query.filter_by(email="tokyo@email.com").first()
        mode = "vendor"
    else:
        user = User.query.filter_by(email="rani@email.com").first()
        mode = "buyer"

    if not user:
        flash("Akun demo belum tersedia.", "error")
        return redirect(url_for("auth.login"))

    session.clear()
    session["user_id"] = user.id
    session["active_mode"] = mode
    session.permanent = True
    return redirect(
        url_for("vendor.dashboard") if mode == "vendor" else url_for("marketplace.home")
    )


@bp.route("/daftar", methods=["GET", "POST"])
def register_buyer():
    if g.user:
        return redirect(url_for("marketplace.home"))

    error_msg = None
    form_data = {}

    if request.method == "POST":
        form_data = {
            "full_name": (request.form.get("full_name") or "").strip(),
            "username": (request.form.get("username") or "").strip().lower(),
            "email": (request.form.get("email") or "").strip().lower(),
            "phone": (request.form.get("phone") or "").strip(),
            "birth_date": (request.form.get("birth_date") or "").strip(),
        }
        password = request.form.get("password") or ""
        confirm_password = request.form.get("confirm_password") or password
        agree_age = bool(request.form.get("agree_age"))
        agree_terms = bool(request.form.get("agree_terms"))

        bdate = _parse_date(form_data["birth_date"])
        min_age = current_app.config["MIN_AGE_YEARS"]

        if not all(form_data.values()) or not password:
            error_msg = "Semua kolom wajib diisi."
        elif not bdate:
            error_msg = "Format tanggal lahir tidak valid."
        elif calculate_age(bdate) < min_age:
            # Pesan persis mengikuti mockup 06_daftar_error_usia_kurang_17.png & PRD 7.1
            error_msg = f"Pendaftaran ditolak: usia minimal {min_age} tahun."
        elif len(password) < 8:
            error_msg = "Password minimal terdiri dari 8 karakter."
        elif password != confirm_password:
            error_msg = "Konfirmasi password tidak cocok."
        elif not agree_age or not agree_terms:
            error_msg = "Anda harus menyatakan berusia 17+ dan menyetujui Syarat Penggunaan serta Kebijakan Privasi."
        elif User.query.filter(db.func.lower(User.email) == form_data["email"]).first():
            error_msg = "Email sudah terdaftar. Gunakan email lain atau masuk."
        elif User.query.filter(db.func.lower(User.username) == form_data["username"]).first():
            error_msg = "Username sudah digunakan. Silakan pilih username lain."
        else:
            phone = form_data["phone"]
            if not phone.startswith("+62"):
                phone = "+62 " + phone.lstrip("0").lstrip("+")
            user = User(
                full_name=form_data["full_name"],
                username=form_data["username"],
                email=form_data["email"],
                phone=phone,
                birth_date=bdate,
                role="buyer",
            )
            user.set_password(password)
            db.session.add(user)
            db.session.flush()

            create_notification(
                user.id,
                "Selamat datang di JusTips!",
                "Lengkapi alamat pengiriman di Pengaturan Akun agar proses pengajuan titipan lebih cepat.",
                "Lengkapi profil",
                url_for("account.settings"),
            )
            db.session.commit()

            session.clear()
            session["user_id"] = user.id
            session["active_mode"] = "buyer"
            flash("Akun pembeli berhasil dibuat. Selamat berbelanja di JusTips!", "success")
            return redirect(url_for("marketplace.home"))

    return render_template("auth/register_buyer.html", error_msg=error_msg, form_data=form_data)


@bp.route("/lupa-password", methods=["GET", "POST"])
def forgot_password():
    """Alur Lupa Password 3 langkah sesuai mockup 09–12: Email -> Nomor telepon -> Password baru."""
    step = int(request.form.get("step", request.args.get("step", 1)))
    error_msg = None
    email = session.get("reset_email", "")

    if request.method == "POST":
        if step == 1:
            email_in = (request.form.get("email") or "").strip().lower()
            user = User.query.filter(db.func.lower(User.email) == email_in).first()
            if not email_in or not user:
                error_msg = "Email tidak terdaftar pada sistem kami."
            else:
                session["reset_email"] = user.email
                return redirect(url_for("auth.forgot_password", step=2))

        elif step == 2:
            if not email:
                return redirect(url_for("auth.forgot_password", step=1))
            phone_in = "".join(ch for ch in (request.form.get("phone") or "") if ch.isdigit())
            user = User.query.filter_by(email=email).first()
            user_digits = "".join(ch for ch in (user.phone if user else "") if ch.isdigit())
            if not user or not phone_in or phone_in[-8:] != user_digits[-8:]:
                error_msg = "Nomor telepon tidak cocok dengan akun tersebut."
            else:
                session["reset_verified"] = True
                return redirect(url_for("auth.forgot_password", step=3))

        elif step == 3:
            if not email or not session.get("reset_verified"):
                return redirect(url_for("auth.forgot_password", step=1))
            new_pw = request.form.get("password") or ""
            confirm_pw = request.form.get("confirm_password") or ""
            if len(new_pw) < 8:
                error_msg = "Password baru minimal 8 karakter."
            elif new_pw != confirm_pw:
                error_msg = "Konfirmasi password baru tidak sama."
            else:
                user = User.query.filter_by(email=email).first()
                if user:
                    user.set_password(new_pw)
                    db.session.commit()
                session.pop("reset_email", None)
                session.pop("reset_verified", None)
                flash("Password berhasil diperbarui. Silakan masuk dengan password baru Anda.", "success")
                return redirect(url_for("auth.login"))

    return render_template("auth/forgot_password.html", step=step, email=email, error_msg=error_msg)


@bp.route("/daftar-vendor", methods=["GET", "POST"])
def register_vendor():
    """
    Alur pendaftaran vendor 4 langkah sesuai mockup 13–17:
    1) Data Pemilik (Akun)  2) Profil Toko + Pratinjau  3) Barang Pertama  4) Tinjau & Aktifkan.
    Jika pengguna sudah login sebagai pembeli tanpa toko, langkah 1 otomatis terisi dan
    bisa langsung ke langkah 2.
    """
    if g.user and g.user.vendor_profile:
        session["active_mode"] = "vendor"
        flash("Akun Anda sudah memiliki toko vendor aktif.", "info")
        return redirect(url_for("vendor.dashboard"))

    draft = session.get("vendor_wizard", {})
    if "products" not in draft:
        draft["products"] = []

    default_step = 2 if g.user else 1
    try:
        step = int(request.args.get("step", default_step))
    except ValueError:
        step = default_step
    step = max(1, min(4, step))
    if g.user and step == 1:
        step = 2

    error_msg = None
    categories = Category.query.order_by(Category.sort_order.asc()).all()

    if request.method == "POST":
        action = request.form.get("action", "next")
        current_step = int(request.form.get("step", step))

        if current_step == 1:
            owner = {
                "full_name": (request.form.get("full_name") or "").strip(),
                "username": (request.form.get("username") or "").strip().lower(),
                "email": (request.form.get("email") or "").strip().lower(),
                "phone": (request.form.get("phone") or "").strip(),
                "birth_date": (request.form.get("birth_date") or "").strip(),
                "password": request.form.get("password") or "",
                "confirm_password": request.form.get("confirm_password") or "",
            }
            bdate = _parse_date(owner["birth_date"])
            min_age = current_app.config["MIN_AGE_YEARS"]

            if not all(
                owner[k] for k in ("full_name", "username", "email", "phone", "birth_date", "password")
            ):
                error_msg = "Lengkapi seluruh data pemilik terlebih dahulu."
            elif not bdate:
                error_msg = "Tanggal lahir tidak valid."
            elif calculate_age(bdate) < min_age:
                error_msg = f"Pendaftaran ditolak: usia minimal {min_age} tahun."
            elif len(owner["password"]) < 8:
                error_msg = "Password minimal 8 karakter."
            elif owner["password"] != owner["confirm_password"]:
                error_msg = "Ulangi password tidak cocok."
            elif User.query.filter(db.func.lower(User.email) == owner["email"]).first():
                error_msg = "Email sudah digunakan oleh akun lain."
            elif User.query.filter(db.func.lower(User.username) == owner["username"]).first():
                error_msg = "Username sudah digunakan oleh akun lain."
            else:
                draft["owner"] = owner
                session["vendor_wizard"] = draft
                return redirect(url_for("auth.register_vendor", step=2))
            draft["owner"] = owner
            step = 1

        elif current_step == 2:
            cat_ids = [int(c) for c in request.form.getlist("category_ids") if c.isdigit()]
            logo_file = request.files.get("logo_file")
            logo_img = save_uploaded_file(logo_file, "logo") or draft.get("store", {}).get("logo_image", "")
            logo_icon = request.form.get("logo_icon") or "initials"
            store = {
                "store_name": (request.form.get("store_name") or "").strip(),
                "country": (request.form.get("country") or "Jepang").strip(),
                "city": (request.form.get("city") or "").strip(),
                "category_ids": cat_ids,
                "description": (request.form.get("description") or "").strip(),
                "shipping_estimate": (request.form.get("shipping_estimate") or "7–14 hari").strip(),
                "logo_type": "image" if logo_img else ("initials" if logo_icon == "initials" else "icon"),
                "logo_icon": logo_icon,
                "logo_color": (request.form.get("logo_color") or "#FE6D73").strip(),
                "logo_image": logo_img,
            }
            draft["store"] = store
            session["vendor_wizard"] = draft

            if not store["store_name"] or not store["city"]:
                error_msg = "Nama toko dan kota domisili wajib diisi."
                step = 2
            elif not cat_ids:
                error_msg = "Pilih minimal satu jenis barang yang dijual."
                step = 2
            else:
                return redirect(url_for("auth.register_vendor", step=3))

        elif current_step == 3:
            if action == "add_product":
                p_name = (request.form.get("product_name") or "").strip()
                p_price = request.form.get("price") or "0"
                p_fee = request.form.get("service_fee") or "0"
                p_cat = request.form.get("category_id") or ""
                p_desc = (request.form.get("product_description") or "").strip()
                p_variants = (request.form.get("variants") or "Natural, Hitam").strip()
                p_img = save_uploaded_file(request.files.get("product_image"), "prod")

                try:
                    price_int = int(p_price)
                    fee_int = int(p_fee)
                    cat_int = int(p_cat)
                except ValueError:
                    price_int = -1
                    fee_int = -1
                    cat_int = 0

                if not p_name or price_int <= 0 or fee_int < 0 or not cat_int:
                    error_msg = "Isi nama barang, harga (> 0), harga jasa, dan kategori dengan benar."
                else:
                    cat_obj = db.session.get(Category, cat_int)
                    draft["products"].append(
                        {
                            "name": p_name,
                            "price": price_int,
                            "service_fee": fee_int,
                            "category_id": cat_int,
                            "category_name": cat_obj.name if cat_obj else "Lainnya",
                            "description": p_desc,
                            "variants": p_variants or "Natural",
                            "image_path": p_img,
                        }
                    )
                    session["vendor_wizard"] = draft
                    flash(f'"{p_name}" ditambahkan ke daftar barang pertama.', "success")
                    return redirect(url_for("auth.register_vendor", step=3))
                step = 3

            elif action == "remove_product":
                idx = int(request.form.get("index", -1))
                if 0 <= idx < len(draft["products"]):
                    draft["products"].pop(idx)
                    session["vendor_wizard"] = draft
                return redirect(url_for("auth.register_vendor", step=3))

            else:
                # Lanjut ke langkah 4
                if not draft["products"]:
                    error_msg = "Tambahkan minimal satu barang pertama sebelum melanjutkan."
                    step = 3
                else:
                    return redirect(url_for("auth.register_vendor", step=4))

        elif current_step == 4:
            agree_wni = bool(request.form.get("agree_wni"))
            agree_terms = bool(request.form.get("agree_terms"))
            store = draft.get("store")
            owner = draft.get("owner")

            if not store or not draft.get("products"):
                flash("Data toko atau barang pertama belum lengkap.", "error")
                return redirect(url_for("auth.register_vendor", step=2))
            if not g.user and not owner:
                return redirect(url_for("auth.register_vendor", step=1))
            if not agree_wni or not agree_terms:
                error_msg = "Centang pernyataan WNI 17+ serta persetujuan Syarat Penggunaan dan Kebijakan Privasi."
                step = 4
            else:
                # Buat akun baru jika belum login, atau gunakan akun pembeli saat ini
                if g.user:
                    user = g.user
                else:
                    bdate = _parse_date(owner["birth_date"])
                    phone = owner["phone"]
                    if not phone.startswith("+62"):
                        phone = "+62 " + phone.lstrip("0").lstrip("+")
                    user = User(
                        full_name=owner["full_name"],
                        username=owner["username"],
                        email=owner["email"],
                        phone=phone,
                        birth_date=bdate,
                        role="vendor",
                        city=f"{store['city']}, {store['country']}",
                    )
                    user.set_password(owner["password"])
                    db.session.add(user)
                    db.session.flush()

                vp = VendorProfile(
                    user_id=user.id,
                    store_name=store["store_name"],
                    country=store["country"],
                    city=store["city"],
                    description=store["description"],
                    shipping_estimate=store["shipping_estimate"],
                    logo_type=store["logo_type"],
                    logo_icon=store["logo_icon"],
                    logo_color=store["logo_color"],
                    logo_image=store["logo_image"],
                    is_active=True,
                )
                for cid in store["category_ids"]:
                    cat_obj = db.session.get(Category, cid)
                    if cat_obj:
                        vp.categories.append(cat_obj)
                db.session.add(vp)
                db.session.flush()

                for item in draft["products"]:
                    db.session.add(
                        Product(
                            vendor_id=vp.id,
                            category_id=item["category_id"],
                            name=item["name"],
                            price=item["price"],
                            service_fee=item["service_fee"],
                            description=item["description"],
                            variants=item.get("variants", "Natural"),
                            image_path=item.get("image_path", ""),
                            in_stock=True,
                            is_active=True,
                            base_rating=0.0,
                            base_review_count=0,
                        )
                    )

                create_notification(
                    user.id,
                    f"{vp.store_name} resmi aktif di JusTips!",
                    "Toko dan katalog awal Anda kini tampil di halaman belanja pembeli.",
                    "Buka dasbor vendor",
                    url_for("vendor.dashboard"),
                )
                db.session.commit()

                session.pop("vendor_wizard", None)
                session["user_id"] = user.id
                session["active_mode"] = "vendor"
                return redirect(url_for("auth.vendor_success", vendor_id=vp.id))

    selected_cat_names = [
        c.name for c in categories if c.id in draft.get("store", {}).get("category_ids", [])
    ]

    return render_template(
        "auth/register_vendor.html",
        step=step,
        draft=draft,
        categories=categories,
        selected_cat_names=selected_cat_names,
        error_msg=error_msg,
    )


@bp.route("/daftar-vendor/berhasil/<int:vendor_id>")
@login_required
def vendor_success(vendor_id: int):
    vp = db.session.get(VendorProfile, vendor_id)
    if not vp or vp.user_id != g.user.id:
        return redirect(url_for("vendor.dashboard"))
    return render_template("auth/vendor_success.html", vendor=vp)


@bp.route("/beralih-mode/<mode>", methods=["POST"])
@login_required
def switch_mode(mode: str):
    if mode == "vendor":
        if not g.user.vendor_profile:
            return redirect(url_for("auth.register_vendor"))
        session["active_mode"] = "vendor"
        return redirect(url_for("vendor.dashboard"))
    session["active_mode"] = "buyer"
    return redirect(url_for("marketplace.home"))


@bp.route("/keluar", methods=["POST", "GET"])
def logout():
    session.clear()
    flash("Anda telah keluar dari akun JusTips.", "info")
    return redirect(url_for("public.landing"))
