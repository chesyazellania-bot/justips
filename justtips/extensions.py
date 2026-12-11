"""
Inisialisasi ekstensi Flask (SQLAlchemy dan CSRFProtect).
Dipisahkan di file ini untuk menghindari circular import antar modul.
"""
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

db = SQLAlchemy()
csrf = CSRFProtect()
