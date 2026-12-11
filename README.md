# JusTips — Marketplace Jasa Titip Lintas Negara

Aplikasi web responsif yang dibangun berdasarkan **PRD.md (Versi 1.3)** menggunakan **Python, Flask, SQLite (Flask-SQLAlchemy), Jinja2, HTML, CSS, dan Vanilla JavaScript** tanpa build tool yang rumit agar sangat mudah dipahami dan dimodifikasi secara manual.

## Cara Menjalankan Aplikasi

1. Aktifkan atau gunakan virtual environment lokal (`.venv`):
   ```bash
   .venv/bin/python app.py
   ```
2. Buka browser ke: `http://127.0.0.1:5000`

### Akun Demo (Otomatis Dibuat di Database Awal)

| Peran | Email / Username | Password | Catatan |
|---|---|---|---|
| **Pembeli** | `rani@email.com` (`raniputri`) | `password123` | Memiliki favorit, chat, dan contoh pesanan |
| **Vendor** | `tokyo@email.com` (`titiptokyo`) | `password123` | Toko **Titip Tokyo** (Tokyo, Jepang) |
| **Vendor lain** | `seoul@email.com`, `osaka@email.com`, `bangkok@email.com`, `shanghai@email.com`, `singapura@email.com` | `password123` | Vendor WNI di 5 negara tujuan |

> Untuk mereset database ke kondisi awal, cukup hapus file `instance/justips.db` lalu jalankan kembali `.venv/bin/python app.py`.

## Struktur Source Code (Panduan Modifikasi Manual)

```text
justtips/
├── app.py                        # Entrypoint untuk menjalankan server lokal
├── config.py                     # Ubah aturan bisnis: usia 17+, daftar negara & estimasi ongkir, 4 tahap kemas
├── requirements.txt              # Daftar paket Python
├── justtips/
│   ├── __init__.py               # Application factory, registrasi Blueprint, filter Jinja2
│   ├── extensions.py             # Instance SQLAlchemy (db) dan CSRFProtect (csrf)
│   ├── models.py                 # Definisi seluruh tabel SQLite (User, VendorProfile, Product, Order, dll.)
│   ├── utils.py                  # Helper Rupiah, tanggal ID, validasi usia 17+, dekorator peran, generator QRIS SVG
│   ├── seed.py                   # Data awal kategori, vendor, produk, dan transaksi demo
│   ├── blueprints/               # Setiap modul fitur dipisah ke file sendiri:
│   │   ├── public.py             # Landing page, Pusat Bantuan (FAQ), JusTalk (Asisten AI)
│   │   ├── auth.py               # Masuk, Daftar Pembeli, Lupa Password 3 langkah, Wizard Daftar Vendor 4 langkah
│   │   ├── marketplace.py        # Beranda, Negara, Kategori, Daftar Vendor, Profil Vendor, Detail Produk, Cari, Tersimpan
│   │   ├── transactions.py       # Keranjang multi-vendor, Pengajuan, Pesanan Saya, Pembayaran QRIS + webhook, Rating
│   │   ├── vendor.py             # Dasbor Vendor, Pengajuan Masuk, Pesanan Toko, Checklist 4/4 & Resi, Katalog CRUD, Edit Toko
│   │   ├── communication.py      # Chat 2 panel (HTTP polling) dan Notifikasi
│   │   └── account.py            # Halaman Profil dan Pengaturan Akun
│   ├── static/
│   │   ├── css/style.css         # Variabel warna (:root) di baris paling atas, mudah ganti tema/layout
│   │   └── js/app.js             # Interaksi browser (stepper, modal QRIS 10 menit, polling chat, rating bintang)
│   └── templates/                # Template HTML Jinja2 dikelompokkan sesuai nama Blueprint
└── tests/
    └── test_app.py               # Pengujian otomatis (pytest) alur fungsional & keamanan
```

### Tips Cepat Modifikasi Manual

- **Mengubah warna atau font**: edit variabel CSS di bagian `:root` pada `justtips/static/css/style.css`.
- **Menambah/mengubah negara & estimasi ongkir**: edit `COUNTRIES` di `config.py`.
- **Menambah pertanyaan FAQ atau jawaban JusTalk**: edit `BUYER_FAQS`, `VENDOR_FAQS`, dan `justalk_reply()` di `justtips/blueprints/public.py`.
- **Menambah kolom baru di database**: tambahkan kolom pada kelas terkait di `justtips/models.py`.

## Menjalankan Pengujian Otomatis

```bash
.venv/bin/pytest -v
```
