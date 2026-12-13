"""
Application Factory untuk JusTips.

Semua Blueprint, filter Jinja2, dan context processor didaftarkan di sini
sehingga struktur aplikasi mudah dipahami dan dimodifikasi.
"""
import os
from flask import Flask, g, render_template

from config import Config
from justtips.extensions import csrf, db
from justtips.models import Category
from justtips.seed import seed_database
from justtips.utils import (
    format_long_date,
    format_rupiah,
    format_short_dt,
    get_active_mode,
    get_current_user,
    get_nav_badges,
    media_url,
    process_auto_complete_orders,
)

def create_app(config_class=Config) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    # Pastikan folder instance dan uploads tersedia
    try:
        os.makedirs(app.instance_path, exist_ok=True)
        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
    except OSError:
        pass
    # Inisialisasi ekstensi
    db.init_app(app)
    csrf.init_app(app)

    # Filter Jinja2 untuk pemformatan Rupiah & tanggal Bahasa Indonesia
    app.jinja_env.filters["rupiah"] = format_rupiah
    app.jinja_env.filters["short_dt"] = format_short_dt
    app.jinja_env.filters["long_date"] = format_long_date
    app.jinja_env.globals["media_url"] = media_url

    # Muat pengguna aktif & jalankan pengecekan penyelesaian otomatis 7 hari sebelum request
    @app.before_request
    def load_request_context():
        g.user = get_current_user()
        g.active_mode = get_active_mode(g.user)
        # Cek pesanan otomatis selesai setelah 7 hari (ringan pada SQLite)
        if not app.config.get("SKIP_AUTO_COMPLETE", False):
            process_auto_complete_orders()

    # Sediakan variabel global di semua template Jinja2
    @app.context_processor
    def inject_globals():
        user = getattr(g, "user", None)
        mode = getattr(g, "active_mode", "guest")
        badges = get_nav_badges(user, mode)
        categories = Category.query.order_by(Category.sort_order.asc()).all()
        return {
            "current_user": user,
            "active_mode": mode,
            "nav_badges": badges,
            "countries": app.config["COUNTRIES"],
            "all_categories": categories,
            "packing_steps_labels": app.config["PACKING_STEPS"],
        }

    # Daftarkan seluruh Blueprint secara modular
    from justtips.blueprints.public import bp as public_bp
    from justtips.blueprints.auth import bp as auth_bp
    from justtips.blueprints.marketplace import bp as marketplace_bp
    from justtips.blueprints.transactions import bp as transactions_bp
    from justtips.blueprints.vendor import bp as vendor_bp
    from justtips.blueprints.communication import bp as communication_bp
    from justtips.blueprints.account import bp as account_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(marketplace_bp)
    app.register_blueprint(transactions_bp)
    app.register_blueprint(vendor_bp)
    app.register_blueprint(communication_bp)
    app.register_blueprint(account_bp)

    # Halaman error ramah pengguna
    @app.errorhandler(403)
    def forbidden(_err):
        return (
            render_template(
                "public/error.html",
                code=403,
                title="Akses ditolak",
                message="Anda tidak memiliki hak akses untuk membuka halaman atau data ini.",
            ),
            403,
        )

    @app.errorhandler(404)
    def not_found(_err):
        return (
            render_template(
                "public/error.html",
                code=404,
                title="Halaman tidak ditemukan",
                message="Halaman yang Anda cari tidak tersedia atau sudah dipindahkan.",
            ),
            404,
        )

    # Buat tabel SQLite & isi data awal jika belum ada
    with app.app_context():
        db.create_all()
        if not app.config.get("TESTING", False):
            seed_database()

    return app
