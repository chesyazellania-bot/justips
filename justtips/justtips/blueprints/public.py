"""
Blueprint Public: Landing page, Pusat Bantuan (FAQ), dan Layanan Pelanggan (JusTalk).
"""
from flask import Blueprint, g, jsonify, redirect, render_template, request, url_for
from justtips.models import Order, PurchaseRequest
from justtips.utils import format_rupiah, login_required

bp = Blueprint("public", __name__)

BUYER_FAQS = [
    {
        "q": "Bagaimana cara memesan di JusTips?",
        "a": "Pilih barang dari katalog vendor WNI di luar negeri, tentukan warna dan jumlah, lalu klik Ajukan pembelian atau masukkan ke Keranjang. Setelah vendor mengonfirmasi ketersediaan beserta ongkir dan biaya impor (jika ada), Anda dapat membayar melalui QRIS.",
    },
    {
        "q": "Bagaimana biaya dihitung?",
        "a": "Total pembayaran terdiri dari Harga barang + Biaya jasa vendor + Ongkos kirim internasional + Biaya impor (bila dikenakan). Seluruh rincian biaya dikonfirmasi oleh vendor secara transparan sebelum Anda membayar.",
    },
    {
        "q": "Kapan pesanan tiba?",
        "a": "Estimasi waktu tiba bergantung pada negara asal dan jadwal kirim vendor, umumnya 4–16 hari setelah pembayaran terverifikasi (rata-rata 7–14 hari untuk Jepang dan Korea).",
    },
    {
        "q": "Apa yang dilakukan jika barang tidak sesuai atau terlambat?",
        "a": "Dana Anda ditahan aman selama pesanan dikirim. Jika ada kendala, tekan tombol Laporkan masalah pada halaman Detail Pesanan agar pencairan dana ke vendor ditunda sementara tim membantu penyelesaiannya.",
    },
    {
        "q": "Siapa yang dapat menjadi vendor di JusTips?",
        "a": "Warga Negara Indonesia (WNI) berusia minimal 17 tahun yang berdomisili di salah satu dari lima negara tujuan (Jepang, Korea, Tiongkok, Thailand, atau Singapura) dapat mendaftar sebagai vendor.",
    },
]

VENDOR_FAQS = [
    {
        "q": "Bagaimana cara menerima pengajuan pembeli?",
        "a": "Buka Dasbor Vendor atau halaman Pengajuan masuk. Isi nominal Ongkir (Rp) dan Biaya impor (Rp) bila ada, lalu tekan Terima & kirim rincian biaya. Pembeli akan langsung mendapat notifikasi untuk membayar via QRIS.",
    },
    {
        "q": "Bagaimana cara mengemas dan mengirim pesanan?",
        "a": "Setelah pembeli membayar, pesanan masuk ke tab Perlu dikemas. Klik Mulai kemas, centang 4 tahapan pengemasan hingga selesai, lalu masukkan nomor resi pengiriman dan tekan Kirim barang.",
    },
    {
        "q": "Kapan pendapatan saya cair?",
        "a": "Dana pembeli ditahan sementara dan otomatis dicairkan ke saldo Dana sudah cair setelah pembeli mengonfirmasi pesanan diterima, atau otomatis 7 hari setelah barang dikirim jika tidak ada laporan masalah.",
    },
    {
        "q": "Bagaimana cara mengatur stok dan katalog barang?",
        "a": "Buka menu Katalog barang. Anda dapat menambah barang baru, mengubah detail harga/deskripsi, menghapus barang, atau mencentang/menghapus centang kotak Stok agar status Tersedia/Stok habis langsung tampil di halaman belanja.",
    },
]


@bp.route("/")
def landing():
    if g.user:
        if g.active_mode == "vendor":
            return redirect(url_for("vendor.dashboard"))
        return redirect(url_for("marketplace.home"))
    return render_template("public/landing.html")


@bp.route("/bantuan")
def help_center():
    faqs = VENDOR_FAQS if g.active_mode == "vendor" else BUYER_FAQS
    return render_template("public/bantuan.html", faqs=faqs)


@bp.route("/layanan-pelanggan")
@login_required
def justalk():
    if g.active_mode == "vendor":
        quick_prompts = [
            "Cara mengirim pesanan",
            "Kapan pendapatan cair?",
            "Cara atur stok",
        ]
    else:
        quick_prompts = [
            "Status pesanan saya",
            "Cara membayar",
            "Biaya impor?",
        ]
    return render_template("public/justalk.html", quick_prompts=quick_prompts)


@bp.route("/layanan-pelanggan/kirim", methods=["POST"])
@login_required
def justalk_reply():
    """
    Chatbot JusTalk berbasis aturan (MVP sesuai PRD 7.17).
    Hanya membaca informasi transaksi milik pengguna yang login dan tidak pernah
    mengubah status pesanan apa pun.
    """
    data = request.get_json(silent=True) or {}
    msg = (data.get("message") or "").strip()
    lower = msg.lower()

    if not msg:
        return jsonify({"reply": "Silakan ketik pertanyaan Anda agar saya bisa membantu."})

    # Respons khusus mode vendor
    if g.active_mode == "vendor" and g.user.vendor_profile:
        vp = g.user.vendor_profile
        if "kirim" in lower or "resi" in lower or "kemas" in lower:
            reply = (
                "Untuk mengirim pesanan: buka Pesanan toko → pilih pesanan pada tab Perlu dikemas → "
                "klik Mulai kemas → selesaikan 4 tahap pengemasan → masukkan Nomor resi lalu klik Kirim barang."
            )
        elif "cair" in lower or "pendapatan" in lower or "dana" in lower:
            held = sum(
                o.total_amount
                for o in Order.query.filter(
                    Order.vendor_id == vp.id, Order.fund_status.in_(["held", "disputed"])
                ).all()
            )
            released = sum(
                o.total_amount
                for o in Order.query.filter_by(vendor_id=vp.id, fund_status="released").all()
            )
            reply = (
                f"Dana dicairkan setelah pembeli mengonfirmasi barang diterima, atau otomatis 7 hari "
                f"setelah barang dikirim jika tidak ada laporan masalah. Saat ini toko {vp.store_name} memiliki "
                f"Dana ditahan {format_rupiah(held)} dan Dana sudah cair {format_rupiah(released)}."
            )
        elif "stok" in lower or "katalog" in lower:
            reply = (
                "Buka halaman Katalog barang dari Profil atau Dasbor Vendor. Anda dapat mencentang atau "
                "menghapus centang kotak Stok untuk mengubah ketersediaan barang secara langsung."
            )
        elif "pengajuan" in lower or "status" in lower:
            pending_cnt = PurchaseRequest.query.filter_by(vendor_id=vp.id, status="pending").count()
            reply = (
                f"Saat ini terdapat {pending_cnt} pengajuan baru yang menunggu keputusan toko {vp.store_name}. "
                "Silakan buka Dasbor Vendor untuk mengisi ongkir dan biaya impor."
            )
        else:
            reply = (
                "Terima kasih atas pertanyaannya. Saya JusTalk (Asisten AI JusTips) yang dapat membantu "
                "seputar cara menerima pengajuan, pengemasan & resi, pencairan dana, serta pengelolaan stok."
            )
        return jsonify({"reply": reply})

    # Respons khusus mode pembeli
    if "status" in lower or "pesanan" in lower or "lacak" in lower:
        latest_orders = (
            Order.query.filter_by(buyer_id=g.user.id)
            .order_by(Order.created_at.desc())
            .limit(3)
            .all()
        )
        pending_reqs = PurchaseRequest.query.filter_by(
            buyer_id=g.user.id, status="pending"
        ).count()
        if latest_orders:
            lines = [
                f"• {o.order_number} ({o.vendor.store_name}) — status: {o.status_label} ({format_rupiah(o.total_amount)})"
                for o in latest_orders
            ]
            extra = (
                f" Anda juga memiliki {pending_reqs} pengajuan menunggu konfirmasi vendor."
                if pending_reqs
                else ""
            )
            reply = "Berikut ringkasan pesanan terbaru Anda:\n" + "\n".join(lines) + extra
        elif pending_reqs:
            reply = (
                f"Anda memiliki {pending_reqs} pengajuan yang sedang menunggu konfirmasi rincian biaya dari vendor. "
                "Anda dapat memantaunya di halaman Pesanan Saya."
            )
        else:
            reply = (
                "Anda belum memiliki pesanan aktif saat ini. Silakan jelajahi produk di Beranda "
                "untuk mulai mengajukan titipan!"
            )
    elif "bayar" in lower or "qris" in lower:
        reply = (
            "Pembayaran menggunakan QRIS dinamis setelah vendor mengonfirmasi pengajuan dan rincian biaya. "
            "Kode QR berlaku selama 10 menit. Setelah dibayar, dana ditahan aman oleh JusTips hingga barang Anda terima."
        )
    elif "impor" in lower or "bea" in lower or "pajak" in lower or "biaya" in lower:
        reply = (
            "Biaya impor (bila dikenakan) dan ongkir final akan diisi oleh vendor saat mengonfirmasi pengajuan Anda, "
            "sehingga Anda selalu melihat total yang jelas sebelum melakukan pembayaran QRIS."
        )
    elif "masalah" in lower or "kendala" in lower or "rusak" in lower or "telat" in lower:
        reply = (
            "Jika barang terlambat atau tidak sesuai, buka Detail Pesanan lalu klik tombol Laporkan masalah. "
            "Pencairan dana ke vendor akan ditunda sampai kendala diselesaikan."
        )
    else:
        reply = (
            "Halo! Saya JusTalk (Asisten AI JusTips). Anda bisa menanyakan status pesanan Anda, "
            "cara pembayaran QRIS, perhitungan biaya impor, atau pelaporan masalah pesanan."
        )

    return jsonify({"reply": reply})
