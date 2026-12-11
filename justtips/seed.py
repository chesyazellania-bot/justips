"""
Data awal (seeding) untuk database SQLite JusTips.

Dijalankan otomatis saat aplikasi pertama kali dijalankan pada database kosong.
Semua akun demo, vendor WNI, kategori, produk, dan contoh pesanan diselaraskan
dengan PRD.md dan mockup desktop.

Akun Demo:
- Pembeli : rani@email.com  / password123  (username: raniputri)
- Vendor  : tokyo@email.com / password123  (username: titiptokyo — Titip Tokyo)
"""
from datetime import date, timedelta
from justtips.extensions import db
from justtips.models import (
    Category,
    Conversation,
    Favorite,
    Message,
    Notification,
    Order,
    OrderStatusHistory,
    Payment,
    Product,
    PurchaseRequest,
    PurchaseRequestItem,
    Review,
    User,
    VendorProfile,
    utcnow,
)


def seed_database() -> None:
    """Mengisi data awal hanya jika tabel kategori masih kosong."""
    if Category.query.first() is not None:
        return

    # 1. Kategori produk (Bahasa Indonesia sesuai mockup 10_kategori_produk.png)
    category_specs = [
        ("Pakaian", "pakaian", "shirt", 1),
        ("Minuman", "minuman", "cup", 2),
        ("Aksesoris", "aksesoris", "bag", 3),
        ("Herbal", "herbal", "leaf", 4),
        ("Skincare", "skincare", "bottle", 5),
        ("Furnitur", "furnitur", "chair", 6),
        ("Merchandise", "merchandise", "gift", 7),
    ]
    categories = {}
    for name, slug, icon_name, order in category_specs:
        cat = Category(name=name, slug=slug, icon_name=icon_name, sort_order=order)
        db.session.add(cat)
        categories[name] = cat
    db.session.flush()

    # 2. Akun Pembeli Demo (Rani Putri)
    rani = User(
        full_name="Rani Putri",
        username="raniputri",
        email="rani@email.com",
        phone="+62 812 3456 7890",
        birth_date=date(1999, 5, 14),
        role="buyer",
        shipping_address="Jl. Melati No. 12, Jakarta Selatan, DKI Jakarta 12345, Indonesia",
        city="Jakarta Selatan, Indonesia",
    )
    rani.set_password("password123")
    db.session.add(rani)

    budi = User(
        full_name="Budi Santoso",
        username="budisantoso",
        email="budi@email.com",
        phone="+62 813 9988 7766",
        birth_date=date(1996, 8, 20),
        role="buyer",
        shipping_address="Jl. Dago Asri No. 8, Bandung, Jawa Barat 40135, Indonesia",
        city="Bandung, Indonesia",
    )
    budi.set_password("password123")
    db.session.add(budi)

    # 3. Akun & Profil Vendor WNI di 5 Negara Tujuan
    vendor_specs = [
        {
            "full_name": "Andi Pratama",
            "username": "titiptokyo",
            "email": "tokyo@email.com",
            "phone": "+62 811 2233 4455",
            "birth_date": date(1995, 3, 10),
            "store_name": "Titip Tokyo",
            "country": "Jepang",
            "city": "Tokyo",
            "description": "Menerima Pakaian, Aksesoris, Skincare, Merchandise dari Tokyo. Pengiriman rutin tiap pekan.",
            "shipping_estimate": "7–14 hari",
            "logo_color": "#E4F6F3",
            "base_rating": 4.9,
            "base_completed_orders": 128,
            "joined_year": 2024,
            "cats": ["Pakaian", "Aksesoris", "Skincare", "Merchandise"],
        },
        {
            "full_name": "Nadia Kusuma",
            "username": "osakacorner",
            "email": "osaka@email.com",
            "phone": "+62 812 5566 7788",
            "birth_date": date(1997, 7, 19),
            "store_name": "Osaka Corner",
            "country": "Jepang",
            "city": "Osaka",
            "description": "Jastip camilan, matcha, minuman khas Kansai, dan suvenir Osaka langsung dari toko resmi.",
            "shipping_estimate": "7–14 hari",
            "logo_color": "#FFCB77",
            "base_rating": 4.8,
            "base_completed_orders": 74,
            "joined_year": 2024,
            "cats": ["Minuman", "Herbal", "Merchandise"],
        },
        {
            "full_name": "Siti Rahma",
            "username": "seoultitip",
            "email": "seoul@email.com",
            "phone": "+62 815 1122 3344",
            "birth_date": date(1998, 11, 2),
            "store_name": "Seoul Titip",
            "country": "Korea",
            "city": "Seoul",
            "description": "Spesialis skincare Korea, jaket streetwear, dan tumbler kekinian dari Myeongdong & Hongdae.",
            "shipping_estimate": "7–12 hari",
            "logo_color": "#E4F6F3",
            "base_rating": 4.9,
            "base_completed_orders": 96,
            "joined_year": 2024,
            "cats": ["Skincare", "Pakaian", "Aksesoris"],
        },
        {
            "full_name": "Darma Wijaya",
            "username": "titipbangkok",
            "email": "bangkok@email.com",
            "phone": "+62 816 4455 6677",
            "birth_date": date(1994, 1, 25),
            "store_name": "Titip Bangkok Bareng",
            "country": "Thailand",
            "city": "Bangkok",
            "description": "Titip teh Thailand, balsem herbal tradisional, dan aksesoris lokal Bangkok terpercaya.",
            "shipping_estimate": "5–10 hari",
            "logo_color": "#BDF3CD",
            "base_rating": 4.7,
            "base_completed_orders": 63,
            "joined_year": 2025,
            "cats": ["Minuman", "Herbal", "Aksesoris", "Pakaian"],
        },
        {
            "full_name": "Kevin Halim",
            "username": "shanghaijastip",
            "email": "shanghai@email.com",
            "phone": "+62 817 8899 0011",
            "birth_date": date(1993, 9, 12),
            "store_name": "Shanghai Pilihan",
            "country": "Tiongkok",
            "city": "Shanghai",
            "description": "Barang rumah tangga minimalis, furnitur lipat, teh oolong, dan merchandise koleksi Shanghai.",
            "shipping_estimate": "10–16 hari",
            "logo_color": "#E4F6F3",
            "base_rating": 4.8,
            "base_completed_orders": 52,
            "joined_year": 2025,
            "cats": ["Furnitur", "Minuman", "Merchandise", "Aksesoris"],
        },
        {
            "full_name": "Lina Tanoto",
            "username": "singapurakita",
            "email": "singapura@email.com",
            "phone": "+62 818 3344 5566",
            "birth_date": date(1996, 4, 30),
            "store_name": "Singapura Kita",
            "country": "Singapura",
            "city": "Singapura",
            "description": "Jastip cepat dari Orchard & Jewel Changi: suplemen herbal, skincare, dan aksesoris harian.",
            "shipping_estimate": "4–7 hari",
            "logo_color": "#FFCB77",
            "base_rating": 4.9,
            "base_completed_orders": 84,
            "joined_year": 2024,
            "cats": ["Herbal", "Skincare", "Aksesoris", "Minuman"],
        },
    ]

    vendors = {}
    for spec in vendor_specs:
        u = User(
            full_name=spec["full_name"],
            username=spec["username"],
            email=spec["email"],
            phone=spec["phone"],
            birth_date=spec["birth_date"],
            role="vendor",
            city=f"{spec['city']}, {spec['country']}",
        )
        u.set_password("password123")
        db.session.add(u)
        db.session.flush()

        vp = VendorProfile(
            user_id=u.id,
            store_name=spec["store_name"],
            country=spec["country"],
            city=spec["city"],
            description=spec["description"],
            shipping_estimate=spec["shipping_estimate"],
            logo_type="initials",
            logo_color=spec["logo_color"],
            base_rating=spec["base_rating"],
            base_completed_orders=spec["base_completed_orders"],
            joined_year=spec["joined_year"],
        )
        for cat_name in spec["cats"]:
            vp.categories.append(categories[cat_name])
        db.session.add(vp)
        db.session.flush()
        vendors[spec["store_name"]] = vp

    # 4. Katalog Produk (18 produk lintas 5 negara & 7 kategori)
    product_specs = [
        ("Titip Tokyo", "Pakaian", "Tas kanvas Jepang", 250000, 35000, "Natural, Hitam", 4.9, 32,
         "Barang untuk kebutuhan sehari-hari. Warna natural, ukuran sedang, bahan katun kanvas tebal."),
        ("Seoul Titip", "Aksesoris", "Botol minum Korea", 180000, 28000, "Putih, Sage, Hitam", 4.8, 24,
         "Tumbler stainless insulasi ganda dari Seoul, menjaga suhu minuman hingga 12 jam."),
        ("Titip Bangkok Bareng", "Minuman", "Teh pilihan Thailand", 120000, 32000, "Original, Green Tea", 4.7, 19,
         "Daun teh autentik Bangkok kemasan kaleng 200 g, wangi khas untuk Thai Tea rumahan."),
        ("Seoul Titip", "Skincare", "Serum wajah Korea", 220000, 30000, "Natural, Sensitive", 4.9, 46,
         "Serum hidrasi ringan dengan ekstrak centella asli Korea untuk menenangkan kulit."),
        ("Titip Tokyo", "Pakaian", "Kaos katun Jepang", 280000, 28000, "Natural, Hitam, Navy", 4.8, 24,
         "Kaos katun sisir premium potongan santai, nyaman dipakai di iklim tropis."),
        ("Titip Tokyo", "Merchandise", "Gantungan karakter", 95000, 32000, "Natural, Biru", 4.7, 19,
         "Gantungan kunci karakter edisi terbatas dari distrik Shibuya & Akihabara."),
        ("Titip Tokyo", "Aksesoris", "Topi polos Jepang", 180000, 30000, "Natural, Hitam, Khaki", 4.9, 46,
         "Topi katun bergaya minimalis dengan pengait belakang yang dapat disesuaikan."),
        ("Osaka Corner", "Minuman", "Mochi package", 120000, 32000, "Matcha, Stroberi", 4.7, 21,
         "Paket mochi lembut isi 12 potong dari toko oleh-oleh populer di Dotonbori Osaka."),
        ("Seoul Titip", "Pakaian", "Jaket windbreaker Korea", 450000, 40000, "Hitam, Abu-abu", 4.8, 37,
         "Jaket windbreaker tahan angin ringan, cocok untuk perjalanan maupun aktivitas luar ruang."),
        ("Seoul Titip", "Skincare", "Sheet mask Korea (10 pcs)", 135000, 25000, "Hidrasi, Cerah", 4.9, 88,
         "Paket 10 lembar masker wajah esensi tinggi langsung dari toko resmi di Seoul."),
        ("Titip Tokyo", "Skincare", "Sunscreen SPF50 Jepang", 160000, 28000, "Natural, Tone Up", 4.8, 63,
         "Tabir surya tekstur gel cepat meresap tanpa whitecast, perlindungan SPF50+ PA++++."),
        ("Osaka Corner", "Minuman", "Matcha premium 100 g", 175000, 30000, "Ceremonial, Culinary", 4.9, 54,
         "Bubuk matcha Uji murni warna hijau cerah dengan aroma segar tanpa pemanis tambahan."),
        ("Titip Tokyo", "Pakaian", "Kaus kaki Jepang (3 pasang)", 85000, 22000, "Natural, Hitam", 4.8, 29,
         "Paket 3 pasang kaus kaki katun tebal dengan sol empuk untuk aktivitas harian."),
        ("Titip Tokyo", "Merchandise", "Figur koleksi anime", 310000, 40000, "Natural, Edisi Spesial", 4.9, 17,
         "Figur koleksi orisinal bersegel lengkap dengan kotak resmi dari toko hobi Tokyo."),
        ("Titip Bangkok Bareng", "Herbal", "Balsem herbal Thailand", 65000, 22000, "Natural, Serai", 4.7, 41,
         "Balsem aromaterapi herbal khas Thailand untuk membantu meredakan pegal dan relaksasi."),
        ("Shanghai Pilihan", "Furnitur", "Meja lipat minimalis", 340000, 45000, "Kayu Natural, Putih", 4.8, 15,
         "Meja lipat serbaguna bergaya modern ringkas, kokoh untuk laptop atau sudut baca."),
        ("Shanghai Pilihan", "Aksesoris", "Tas bahu kanvas Shanghai", 195000, 28000, "Krem, Hitam", 4.7, 22,
         "Tas bahu dengan banyak kompartemen dalam dan tali lebar yang nyaman."),
        ("Singapura Kita", "Herbal", "Minyak angin herbal Singapura", 110000, 20000, "Original, Eucalyptus", 4.9, 38,
         "Minyak angin herbal klasik Singapura kemasan botol 50 ml yang praktis dibawa bepergian."),
    ]

    products = {}
    for v_name, c_name, p_name, price, fee, variants, rating, rev_cnt, desc in product_specs:
        prod = Product(
            vendor_id=vendors[v_name].id,
            category_id=categories[c_name].id,
            name=p_name,
            price=price,
            service_fee=fee,
            variants=variants,
            base_rating=rating,
            base_review_count=rev_cnt,
            description=desc,
            in_stock=True,
            is_active=True,
        )
        db.session.add(prod)
        db.session.flush()
        products[p_name] = prod

    # 5. Barang tersimpan awal untuk Rani
    for fav_name in ["Tas kanvas Jepang", "Serum wajah Korea", "Sunscreen SPF50 Jepang"]:
        db.session.add(Favorite(user_id=rani.id, product_id=products[fav_name].id))

    # 6. Contoh Pengajuan & Pesanan agar Dasbor Vendor & Pesanan Saya langsung hidup
    now = utcnow()

    # Pengajuan pending ke Titip Tokyo (#AJ-001)
    req_pending = PurchaseRequest(
        code="#AJ-001",
        buyer_id=rani.id,
        vendor_id=vendors["Titip Tokyo"].id,
        status="pending",
        shipping_address=rani.shipping_address,
        notes="Tolong pilihkan yang warna Natural ya kak.",
        items_subtotal=170000,
        service_subtotal=44000,
        shipping_fee=45000,
        import_fee=0,
        total_amount=259000,
        created_at=now - timedelta(hours=3),
    )
    db.session.add(req_pending)
    db.session.flush()
    db.session.add(
        PurchaseRequestItem(
            request_id=req_pending.id,
            product_id=products["Kaus kaki Jepang (3 pasang)"].id,
            product_name="Kaus kaki Jepang (3 pasang)",
            category_icon="shirt",
            variant="Natural",
            quantity=2,
            unit_price=85000,
            unit_service_fee=22000,
        )
    )

    # Pesanan sedang dikemas (#JT-001) - sudah dibayar, dana ditahan, siap dikemas
    req_packed = PurchaseRequest(
        code="#AJ-002",
        buyer_id=rani.id,
        vendor_id=vendors["Titip Tokyo"].id,
        status="confirmed",
        shipping_address=rani.shipping_address,
        items_subtotal=250000,
        service_subtotal=35000,
        shipping_fee=45000,
        import_fee=0,
        total_amount=330000,
        created_at=now - timedelta(days=2),
        decided_at=now - timedelta(days=2, hours=-1),
    )
    db.session.add(req_packed)
    db.session.flush()
    db.session.add(
        PurchaseRequestItem(
            request_id=req_packed.id,
            product_id=products["Tas kanvas Jepang"].id,
            product_name="Tas kanvas Jepang",
            category_icon="shirt",
            variant="Natural",
            quantity=1,
            unit_price=250000,
            unit_service_fee=35000,
        )
    )
    ord_packed = Order(
        order_number="#JT-001",
        request_id=req_packed.id,
        buyer_id=rani.id,
        vendor_id=vendors["Titip Tokyo"].id,
        status="packed",
        fund_status="held",
        packing_started=False,
        packing_step=0,
        shipping_address=rani.shipping_address,
        items_subtotal=250000,
        service_subtotal=35000,
        shipping_fee=45000,
        import_fee=0,
        total_amount=330000,
        created_at=now - timedelta(days=2),
        paid_at=now - timedelta(days=1, hours=20),
    )
    db.session.add(ord_packed)
    db.session.flush()
    db.session.add(
        Payment(
            order_id=ord_packed.id,
            reference_code="QRIS-JT001-SEED",
            amount=330000,
            status="paid",
            qr_payload="JUSTIPS|QRIS|#JT-001|330000",
            expires_at=now - timedelta(days=1, hours=19),
            paid_at=now - timedelta(days=1, hours=20),
            webhook_processed=True,
        )
    )
    for st, note, actor, delta in [
        ("Pesanan diajukan", "Pengajuan dibuat oleh pembeli.", "Rani Putri", timedelta(days=2)),
        ("Rincian biaya dikonfirmasi", "Vendor mengonfirmasi ongkir Rp45.000.", "Titip Tokyo", timedelta(days=2, hours=-1)),
        ("Pembayaran diterima", "Pembayaran QRIS terverifikasi. Dana ditahan JusTips.", "Gateway QRIS", timedelta(days=1, hours=20)),
    ]:
        db.session.add(
            OrderStatusHistory(
                order_id=ord_packed.id, status=st, note=note, actor_name=actor, created_at=now - delta
            )
        )

    # Pesanan sedang dikirim (#JT-002) - ada resi, bisa dites Terima / Lapor Masalah / Demo +7 hari
    req_shipped = PurchaseRequest(
        code="#AJ-003",
        buyer_id=rani.id,
        vendor_id=vendors["Titip Tokyo"].id,
        status="confirmed",
        shipping_address=rani.shipping_address,
        items_subtotal=310000,
        service_subtotal=40000,
        shipping_fee=45000,
        import_fee=0,
        total_amount=395000,
        created_at=now - timedelta(days=5),
        decided_at=now - timedelta(days=5, hours=-1),
    )
    db.session.add(req_shipped)
    db.session.flush()
    db.session.add(
        PurchaseRequestItem(
            request_id=req_shipped.id,
            product_id=products["Figur koleksi anime"].id,
            product_name="Figur koleksi anime",
            category_icon="gift",
            variant="Natural",
            quantity=1,
            unit_price=310000,
            unit_service_fee=40000,
        )
    )
    shipped_at = now - timedelta(days=2)
    ord_shipped = Order(
        order_number="#JT-002",
        request_id=req_shipped.id,
        buyer_id=rani.id,
        vendor_id=vendors["Titip Tokyo"].id,
        status="shipped",
        fund_status="held",
        packing_started=True,
        packing_step=4,
        shipping_address=rani.shipping_address,
        tracking_number="JNE-88900231",
        items_subtotal=310000,
        service_subtotal=40000,
        shipping_fee=45000,
        import_fee=0,
        total_amount=395000,
        created_at=now - timedelta(days=5),
        paid_at=now - timedelta(days=4),
        packed_at=now - timedelta(days=3),
        shipped_at=shipped_at,
        auto_release_at=shipped_at + timedelta(days=7),
    )
    db.session.add(ord_shipped)
    db.session.flush()
    db.session.add(
        Payment(
            order_id=ord_shipped.id,
            reference_code="QRIS-JT002-SEED",
            amount=395000,
            status="paid",
            qr_payload="JUSTIPS|QRIS|#JT-002|395000",
            expires_at=now - timedelta(days=4),
            paid_at=now - timedelta(days=4),
            webhook_processed=True,
        )
    )
    for st, note, actor, delta in [
        ("Pesanan diajukan", "Pengajuan dibuat oleh pembeli.", "Rani Putri", timedelta(days=5)),
        ("Rincian biaya dikonfirmasi", "Vendor mengonfirmasi rincian biaya.", "Titip Tokyo", timedelta(days=5, hours=-1)),
        ("Pembayaran diterima", "Pembayaran QRIS terverifikasi.", "Gateway QRIS", timedelta(days=4)),
        ("Barang dibeli & dikemas", "4/4 tahap pengemasan selesai.", "Titip Tokyo", timedelta(days=3)),
        ("Dikirim", "Resi JNE-88900231 telah diinput.", "Titip Tokyo", timedelta(days=2)),
    ]:
        db.session.add(
            OrderStatusHistory(
                order_id=ord_shipped.id, status=st, note=note, actor_name=actor, created_at=now - delta
            )
        )

    # Pesanan selesai (#JT-003) dengan ulasan dari Budi untuk Titip Tokyo
    req_done = PurchaseRequest(
        code="#AJ-004",
        buyer_id=budi.id,
        vendor_id=vendors["Titip Tokyo"].id,
        status="confirmed",
        shipping_address=budi.shipping_address,
        items_subtotal=280000,
        service_subtotal=28000,
        shipping_fee=45000,
        import_fee=0,
        total_amount=353000,
        created_at=now - timedelta(days=14),
        decided_at=now - timedelta(days=14),
    )
    db.session.add(req_done)
    db.session.flush()
    db.session.add(
        PurchaseRequestItem(
            request_id=req_done.id,
            product_id=products["Kaos katun Jepang"].id,
            product_name="Kaos katun Jepang",
            category_icon="shirt",
            variant="Hitam",
            quantity=1,
            unit_price=280000,
            unit_service_fee=28000,
        )
    )
    ord_done = Order(
        order_number="#JT-003",
        request_id=req_done.id,
        buyer_id=budi.id,
        vendor_id=vendors["Titip Tokyo"].id,
        status="completed",
        fund_status="released",
        packing_started=True,
        packing_step=4,
        shipping_address=budi.shipping_address,
        tracking_number="JNE-77401120",
        items_subtotal=280000,
        service_subtotal=28000,
        shipping_fee=45000,
        import_fee=0,
        total_amount=353000,
        created_at=now - timedelta(days=14),
        paid_at=now - timedelta(days=13),
        packed_at=now - timedelta(days=11),
        shipped_at=now - timedelta(days=10),
        completed_at=now - timedelta(days=5),
    )
    db.session.add(ord_done)
    db.session.flush()
    db.session.add(
        Review(
            order_id=ord_done.id,
            product_id=products["Kaos katun Jepang"].id,
            buyer_id=budi.id,
            vendor_id=vendors["Titip Tokyo"].id,
            rating=5,
            comment="Barang sesuai foto, pengemasan rapi dan vendor sangat responsif!",
            created_at=now - timedelta(days=5),
        )
    )

    # 7. Percakapan chat awal antara Rani dan Titip Tokyo
    conv = Conversation(buyer_id=rani.id, vendor_id=vendors["Titip Tokyo"].id, updated_at=now - timedelta(minutes=30))
    db.session.add(conv)
    db.session.flush()
    db.session.add(
        Message(
            conversation_id=conv.id,
            sender_id=rani.id,
            body="Halo kak, kaus kaki Jepang warna natural-nya ready kan? Saya sudah ajukan pembelian ya.",
            is_read=True,
            created_at=now - timedelta(hours=2),
        )
    )
    db.session.add(
        Message(
            conversation_id=conv.id,
            sender_id=vendors["Titip Tokyo"].user_id,
            body="Halo kak Rani, ready kak! Sebentar lagi saya cek ongkir dan kirim rincian biayanya ya.",
            is_read=False,
            created_at=now - timedelta(minutes=30),
        )
    )

    # 8. Notifikasi awal
    db.session.add(
        Notification(
            user_id=rani.id,
            title="Selamat datang di JusTips!",
            body="Lengkapi alamat pengiriman di Pengaturan Akun agar proses pengajuan titipan lebih cepat.",
            action_label="Lengkapi profil",
            action_url="/akun/pengaturan",
            is_read=False,
            created_at=now - timedelta(days=1),
        )
    )
    db.session.add(
        Notification(
            user_id=vendors["Titip Tokyo"].user_id,
            title="Pengajuan baru #AJ-001 dari Rani Putri",
            body="Kaus kaki Jepang (3 pasang) · 2 barang menunggu konfirmasi ongkir dan biaya impor.",
            action_label="Lihat pengajuan",
            action_url="/vendor/pengajuan",
            is_read=False,
            created_at=now - timedelta(hours=3),
        )
    )

    db.session.commit()
