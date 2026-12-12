"""
Konfigurasi utama aplikasi JusTips.

Ubah nilai-nilai di file ini (misalnya daftar negara, estimasi ongkir per negara,
atau pengaturan sesi) tanpa perlu menyentuh kode logika bisnis.
"""
import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Di Vercel, hanya folder /tmp yang bisa ditulis
IS_VERCEL = os.environ.get("VERCEL") is not None
WRITABLE_DIR = "/tmp" if IS_VERCEL else BASE_DIR


class Config:
    # Ganti SECRET_KEY melalui environment variable pada lingkungan produksi
    SECRET_KEY = os.environ.get("SECRET_KEY", "justips-dev-secret-key-ubah-di-produksi")

    # Database SQLite (tersimpan di folder instance/justips.db)
    # Database SQLite (di Vercel memakai /tmp karena filesystem read-only)
    if IS_VERCEL:
        _DEFAULT_DB = "sqlite:////tmp/justips.db"
    else:
        _DEFAULT_DB = f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'justips.db')}"

    _DB_URL = os.environ.get("DATABASE_URL") or _DEFAULT_DB
    if _DB_URL.startswith("postgres://"):
        _DB_URL = _DB_URL.replace("postgres://", "postgresql+psycopg2://", 1)
    elif _DB_URL.startswith("postgresql://"):
        _DB_URL = _DB_URL.replace("postgresql://", "postgresql+psycopg2://", 1)

    SQLALCHEMY_DATABASE_URI = _DB_URL
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Pengaturan sesi & keamanan cookie
    PERMANENT_SESSION_LIFETIME = timedelta(days=14)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # Folder unggahan foto produk/logo toko (opsional)
    UPLOAD_FOLDER = (
        "/tmp/uploads"
        if IS_VERCEL
        else os.path.join(BASE_DIR, "justtips", "static", "uploads")
    )
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # Maksimal 5 MB
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

    # Aturan bisnis JusTips (mudah diubah secara manual)
    MIN_AGE_YEARS = 17
    QRIS_EXPIRY_MINUTES = 10
    AUTO_COMPLETE_DAYS = 7

    # Daftar 5 negara asal sesuai PRD beserta kota populer dan estimasi ongkir (Rp)
    COUNTRIES = [
        {
            "slug": "jepang",
            "name": "Jepang",
            "cities": ["Tokyo", "Osaka", "Kyoto"],
            "cities_label": "Tokyo · Osaka",
            "estimated_shipping": 45000,
        },
        {
            "slug": "korea",
            "name": "Korea",
            "cities": ["Seoul", "Busan"],
            "cities_label": "Seoul · Busan",
            "estimated_shipping": 42000,
        },
        {
            "slug": "tiongkok",
            "name": "Tiongkok",
            "cities": ["Shanghai", "Guangzhou"],
            "cities_label": "Shanghai · Guangzhou",
            "estimated_shipping": 38000,
        },
        {
            "slug": "thailand",
            "name": "Thailand",
            "cities": ["Bangkok", "Chiang Mai"],
            "cities_label": "Bangkok · Chiang Mai",
            "estimated_shipping": 35000,
        },
        {
            "slug": "singapura",
            "name": "Singapura",
            "cities": ["Singapura"],
            "cities_label": "Singapura",
            "estimated_shipping": 30000,
        },
    ]

    # Urutan 4 tahap pengemasan vendor sesuai mockup
    PACKING_STEPS = [
        "Barang dibeli",
        "Kualitas dicek",
        "Dibungkus aman",
        "Foto bukti kemas dikirim",
    ]
