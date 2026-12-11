"""
Blueprint Account: Profil (Pembeli & Vendor) dan Pengaturan Akun.
"""
from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from justtips.extensions import db
from justtips.models import Favorite, User
from justtips.utils import login_required

bp = Blueprint("account", __name__)


@bp.route("/profil")
@login_required
def profile():
    saved_count = Favorite.query.filter_by(user_id=g.user.id).count()
    return render_template("account/profile.html", saved_count=saved_count)


@bp.route("/akun/pengaturan", methods=["GET", "POST"])
@login_required
def settings():
    error_msg = None
    if request.method == "POST":
        full_name = (request.form.get("full_name") or "").strip()
        username = (request.form.get("username") or "").strip().lower()
        phone = (request.form.get("phone") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        shipping_address = (request.form.get("shipping_address") or "").strip()

        current_password = request.form.get("current_password") or ""
        new_password = request.form.get("new_password") or ""
        confirm_password = request.form.get("confirm_password") or ""

        if not full_name or not username or not email or not phone:
            error_msg = "Nama profil, username, nomor telepon, dan email wajib diisi."
        elif (
            User.query.filter(db.func.lower(User.email) == email, User.id != g.user.id).first()
        ):
            error_msg = "Email tersebut sudah dipakai akun lain."
        elif (
            User.query.filter(
                db.func.lower(User.username) == username, User.id != g.user.id
            ).first()
        ):
            error_msg = "Username tersebut sudah dipakai akun lain."
        else:
            # Validasi ubah password bila diisi
            if new_password or confirm_password or current_password:
                if not g.user.check_password(current_password):
                    error_msg = "Password saat ini tidak sesuai."
                elif len(new_password) < 8:
                    error_msg = "Password baru minimal 8 karakter."
                elif new_password != confirm_password:
                    error_msg = "Konfirmasi password baru tidak cocok."

        if not error_msg:
            g.user.full_name = full_name
            g.user.username = username
            g.user.phone = phone
            g.user.email = email
            g.user.shipping_address = shipping_address
            if new_password:
                g.user.set_password(new_password)
            db.session.commit()
            flash("Perubahan akun berhasil disimpan.", "success")
            return redirect(url_for("account.settings"))

    return render_template("account/settings.html", error_msg=error_msg)
