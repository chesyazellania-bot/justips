# PRODUCT REQUIREMENTS DOCUMENT (PRD)
## JusTips — Marketplace Jasa Titip Lintas Negara

| Informasi | Detail |
|---|---|
| Nama produk | JusTips |
| Jenis dokumen | Product Requirements Document (PRD) |
| Versi | 1.3 — Penyelarasan Mockup Desktop + Spesifikasi UI |
| Tanggal | 4 Desember 2026 |
| Platform | Web responsif (desktop, tablet, mobile) |
| Backend | Python dengan Flask |
| Database | SQLite |
| Bahasa antarmuka | Bahasa Indonesia |
| Font antarmuka | Plus Jakarta Sans (diperkirakan dari mockup; lihat 6.1) |
| Referensi visual | 120 screenshot mockup desktop 1280 px (rujukan berupa nama berkas; lihat Lampiran A) |
| Metode pembayaran yang direncanakan | QRIS dengan Gateway |
| Negara asal barang | Jepang, Korea, Tiongkok, Thailand, Singapura |

> **Catatan status:** Dokumen ini disusun dari dokumen rencana produk, wireframe desktop, dan prototipe HTML JusTips yang diberikan. Kebutuhan yang tertulis pada sumber diperlakukan sebagai kebutuhan produk. Dokumen ini berfokus pada spesifikasi produk dan gambaran teknologi; tidak memuat source code, contoh query SQL, atau struktur berkas program. Detail teknis yang belum ditetapkan—misalnya verifikasi identitas vendor, aturan pajak/impor, dan mekanisme escrow—ditandai sebagai keputusan yang perlu dikonfirmasi, bukan dianggap sudah tersedia.

### Riwayat revisi v1.3

Perubahan utama dari v1.2 setelah seluruh 120 screenshot ditinjau:

- Setiap kebutuhan fungsional (bagian 7 dan 8) kini memiliki **rujukan mockup** dan blok **Penyelarasan mockup** berisi apa yang benar-benar terlihat di layar.
- Ditambahkan **6.1 Spesifikasi Desain Antarmuka** (font, warna, ukuran, komponen) hasil pembacaan screenshot.
- Kategori produk diseragamkan ke Bahasa Indonesia (`10_kategori_produk.png`); aturan selesai otomatis dipastikan **7 hari setelah barang dikirim** (`49_detail_pesanan_dana_ditahan_cair_otomatis_7_hari.png`).
- Status pengajuan (13.2) dan status pesanan (13.4) dirapikan mengikuti label di mockup.
- Ditambahkan daftar keputusan baru di bagian 19 untuk hal yang tidak konsisten antar layar.
- Ditambahkan **Lampiran A** (daftar 120 screenshot per folder).

### Cara membaca rujukan mockup

Rujukan ditulis sebagai **nama berkas screenshot** dalam ZIP `JusTips_Screenshots_desktop`, misalnya `16_detail_produk.png`. Berkas berada di tiga folder: `01_publik` (17 layar), `02_pembeli` (63 layar), dan `03_vendor` (40 layar). Rentang ditulis dengan "s.d." (misalnya `07_jelajah_negara.png` s.d. `11_kategori_skincare_daftar_produk.png` berarti semua berkas bernomor 07 sampai 11 dalam folder yang sama). Daftar lengkap ada di Lampiran A.

---

## 1. Ringkasan Produk

JusTips adalah platform marketplace jasa titip (jastip) lintas negara yang mempertemukan pembeli di Indonesia dengan vendor Warga Negara Indonesia (WNI) yang berada di luar negeri. Pada tahap awal, cakupan negara vendor adalah Jepang, Korea, Tiongkok, Thailand, dan Singapura.

Pembeli dapat menemukan produk yang ditawarkan vendor, mencari vendor berdasarkan negara atau kategori, menyimpan produk favorit, mengajukan pembelian, berkomunikasi melalui chat, melihat rincian biaya yang disiapkan vendor pada proses pengajuan/konfirmasi pesanan, membayar melalui QRIS dengan Gateway, dan memantau perkembangan pesanan. Jika produk yang dicari belum tersedia di katalog, pembeli dapat mengirim permintaan titipan kepada vendor.

Vendor dapat mengelola profil toko, katalog barang, kategori barang yang dapat ditangani, pengajuan titipan, rincian biaya, status pesanan, serta informasi resi pengiriman.

JusTips ditujukan untuk pengguna Indonesia berusia minimal 17 tahun. Platform mengutamakan kejelasan informasi harga barang, biaya jasa, ongkos kirim, kemungkinan biaya impor, estimasi waktu tiba, lokasi vendor, dan reputasi vendor.

## 2. Latar Belakang dan Masalah

Membeli barang dari luar negeri melalui jasa titip dapat melibatkan komunikasi dan perhitungan biaya yang tersebar di berbagai kanal. Pembeli perlu mengetahui apakah vendor dapat membantu memperoleh barang tertentu, berapa harga barang dan jasa, bagaimana ongkos kirim dihitung, kapan barang diperkirakan tiba, serta bagaimana status pesanan dipantau.

JusTips dirancang untuk menyatukan proses tersebut dalam satu platform melalui:

- Katalog produk yang terhubung dengan vendor dan lokasi vendor.
- Informasi harga barang dan biaya jasa.
- Profil vendor yang menampilkan rating, jumlah pesanan selesai, dan jenis barang yang diterima.
- Alur pengajuan dan konfirmasi pesanan oleh vendor.
- Chat untuk diskusi pembeli dan vendor.
- Pembayaran melalui QRIS setelah pengajuan dikonfirmasi vendor dan rincian biaya tersedia.
- Pelacakan status pesanan dan notifikasi.
- Pusat bantuan dan konsep chatbot layanan pelanggan JusTalk.

## 3. Tujuan Produk

### 3.1 Tujuan utama

1. Mempermudah pembeli Indonesia menemukan barang dari lima negara tujuan.
2. Mempertemukan pembeli dengan vendor WNI yang berada di negara asal barang.
3. Membuat rincian biaya jasa titip lebih transparan sebelum pembayaran.
4. Menyediakan alur pengajuan, rincian biaya, pembayaran, dan pelacakan pesanan yang terstruktur.
5. Membantu vendor mengelola katalog, permintaan titipan, komunikasi, dan pesanan.

### 3.2 Indikator keberhasilan (usulan KPI)

Target angka berikut merupakan usulan awal dan perlu divalidasi setelah uji coba.

| Indikator | Definisi pengukuran |
|---|---|
| Aktivasi pembeli | Persentase akun pembeli yang melakukan pencarian atau menyimpan produk setelah mendaftar |
| Aktivasi vendor | Persentase akun vendor yang melengkapi profil dan menerbitkan minimal satu produk |
| Konversi pengajuan | Persentase pengajuan yang diterima vendor dibandingkan total pengajuan |
| Konversi pembayaran | Persentase pengajuan yang dikonfirmasi vendor dan berhasil dibayar |
| Penyelesaian pesanan | Persentase pesanan yang mencapai status Selesai |
| Waktu respons vendor | Rata-rata waktu vendor merespons pengajuan atau chat |
| Kepuasan pengguna | Rating dan ulasan setelah pesanan selesai |

## 4. Target Pengguna dan Hak Akses

### 4.1 Pembeli

- Warga Negara Indonesia.
- Berusia minimal 17 tahun pada tanggal pendaftaran.
- Berdomisili atau memiliki alamat pengiriman di Indonesia.
- Ingin membeli barang dari Jepang, Korea, Tiongkok, Thailand, atau Singapura.

**Kebutuhan pembeli:** menemukan produk/vendor, membandingkan biaya, mengajukan pembelian atau titipan, berdiskusi dengan vendor, membayar pesanan, dan memantau pesanan.

### 4.2 Vendor

- Warga Negara Indonesia yang menetap atau berada di salah satu dari lima negara tujuan.
- Berusia minimal 17 tahun sesuai ketentuan rancangan pendaftaran.
- Menawarkan produk atau layanan jastip.
- Mencantumkan lokasi dan kategori barang yang dapat ditangani.

**Kebutuhan vendor:** mengelola profil toko, katalog, jenis barang yang diterima, pengajuan masuk, rincian biaya, chat, pesanan, dan informasi pengiriman.

### 4.3 Administrator

Peran administrator diperlukan untuk operasional dan moderasi platform, tetapi rincian fitur admin belum dijabarkan secara lengkap dalam rancangan. Untuk pengembangan, disarankan menyediakan akses internal terbatas untuk mengelola akun, kategori, laporan, dan konten bantuan. Ruang lingkup final perlu disepakati.

### 4.4 Aturan akses

- Pengunjung yang belum masuk hanya dapat mengakses halaman publik seperti landing page, masuk, dan daftar.
- Pengguna yang sudah masuk diarahkan ke halaman sesuai perannya.
- Pembeli tidak dapat membuka fungsi khusus vendor.
- Vendor tidak dapat menggunakan fungsi khusus pembeli sebagai pemilik transaksi.
- Mockup menunjukkan vendor dapat melihat tampilan publik tokonya sendiri dengan tombol Edit profil toko (`29_profil_toko_tampilan_publik_milik_sendiri.png`).
- Profil vendor memiliki tombol **Beralih ke mode belanja** (`33_profil_vendor.png`, `40_profil_vendor_toko_baru_beralih_mode.png`), dan profil pembeli memiliki tombol **Buka toko (jadi vendor)** (`04_profil_pembeli.png`, `61_profil_pembeli_akhir.png`). Artinya satu akun tampaknya dapat berganti mode. Hal ini belum sejalan dengan pendaftaran vendor yang meminta data pemilik baru (`13_daftar_vendor_langkah1_data_pemilik.png`), sehingga perlu diputuskan (lihat bagian 19).
- Sistem harus memeriksa hak akses di backend Flask, bukan hanya menyembunyikan tombol pada antarmuka.

## 5. Ruang Lingkup Produk

### 5.1 Termasuk dalam ruang lingkup

- Landing page.
- Registrasi dan login dengan pilihan peran Pembeli atau Vendor.
- Alur pendaftaran vendor bertahap: data pemilik, profil toko, barang pertama, lalu tinjau dan aktifkan toko.
- Validasi usia minimal 17 tahun.
- Beranda dan katalog produk.
- Jelajahi negara dan kategori produk.
- Pencarian produk dan vendor beserta filter.
- Detail produk dan profil vendor.
- Produk tersimpan.
- Keranjang yang dikelompokkan per vendor.
- Pengajuan pembelian.
- Chat pembeli-vendor.
- Dasbor vendor.
- Rincian biaya dari vendor.
- Pembayaran melalui QRIS.
- Pesanan Saya dan pelacakan status.
- Notifikasi.
- Pengaturan akun dan alamat pengiriman.
- Pusat Bantuan/FAQ dan konsep chatbot JusTalk.

### 5.2 Di luar ruang lingkup atau belum dipastikan

- Aplikasi native Android/iOS.
- Integrasi logistik lintas negara secara otomatis.
- Perhitungan bea masuk/pajak impor otomatis.
- Escrow atau rekening penampungan dana.
- Verifikasi dokumen identitas vendor secara otomatis.
- Rekomendasi produk berbasis machine learning.
- Moderasi AI otomatis.
- Integrasi penyedia QRIS/Payment Gateway yang sungguhan pada tahap prototipe. Mockup menyimulasikan pembayaran dan menampilkan catatan "Prototipe: konfirmasi pembayaran disimulasikan" (`30_qris_kode_qr_dinamis.png`, `41_qris_bayar_pesanan_vendor.png`).

Fitur-fitur tersebut tidak boleh dianggap tersedia sebelum ada keputusan produk dan implementasi teknis.

## 6. Struktur Navigasi dan Modul

| Modul | Fungsi |
|---|---|
| Landing page | Memperkenalkan JusTips dan mengarahkan pengguna untuk masuk atau mendaftar |
| Masuk/Daftar | Autentikasi dan pemilihan peran |
| Beranda | Menampilkan rekomendasi produk, negara, kategori, dan vendor |
| Jelajahi Negara | Menampilkan Jepang, Korea, Tiongkok, Thailand, dan Singapura |
| Kategori Produk | Menjelajahi produk berdasarkan kategori |
| Pencarian | Mencari produk atau vendor dengan filter |
| Detail Produk | Menampilkan informasi barang, vendor, varian, biaya, dan aksi pembelian |
| Profil Vendor | Menampilkan identitas toko, lokasi, rating, kategori, barang, dan ulasan |
| Barang Tersimpan | Menyimpan produk favorit |
| Keranjang | Mengelola produk pilihan dan ringkasan biaya per vendor |
| Chat | Komunikasi pembeli dan vendor |
| Pesanan Saya | Melihat daftar dan progres pesanan pembeli |
| Notifikasi | Memberi informasi rincian biaya, pembayaran, dan status pesanan |
| Profil/Pengaturan | Mengelola data pribadi, alamat, dan password |
| Dasbor Vendor | Mengelola pengajuan, pesanan, pendapatan, katalog, dan profil toko |
| Pusat Bantuan | Menyajikan FAQ dan akses layanan pelanggan/JusTalk |

Navigasi global pada mockup berupa header gradien dengan logo **JusTips** di kiri, kolom pencarian **"Cari barang atau vendor..."** di tengah, dan kelompok ikon di kanan (`10_kategori_produk.png`, `01_dasbor_vendor_pengajuan_masuk.png`):

- **Pembeli:** Notifikasi (lonceng), Chat, Keranjang, Profil.
- **Vendor:** Notifikasi (lonceng), Chat, Pesanan toko (ikon kotak), Profil. Dasbor, Katalog, dan Pengajuan masuk dijangkau dari dasbor dan menu Profil (`33_profil_vendor.png`).
- **Pengunjung (belum masuk):** hanya logo dan tombol **Masuk** (putih) serta **Daftar** (oranye) (`01_landing_page.png`). Halaman publik tanpa kolom pencarian.
- Setiap halaman memakai footer kecil: "JusTips · Jastip lintas negara untuk Indonesia · Pusat Bantuan".

### 6.1 Spesifikasi Desain Antarmuka (dari mockup)

Nilai di bawah dibaca dari screenshot desktop. Warna diambil langsung dari piksel (akurat). Font dan ukuran adalah **perkiraan** dari tampilan dan perlu dicocokkan dengan CSS prototipe HTML sebelum dijadikan standar final. Mockup hanya tersedia untuk desktop dengan lebar 1280 px; layout tablet dan mobile belum ada.

**Tipografi**

| Elemen | Spesifikasi | Rujukan |
|---|---|---|
| Font keluarga | Plus Jakarta Sans untuk judul dan isi; fallback sans-serif sistem | `01_landing_page.png` |
| Judul hero / halaman katalog | ExtraBold (800), sekitar 40–44 px, line-height ± 1,1 | `01_landing_page.png`, `10_kategori_produk.png` |
| Judul halaman fungsional (Keranjang, Chat, Pesanan Saya) | Bold, sekitar 28–32 px | `22_keranjang_kosong.png`, `21_chat_belum_ada_percakapan.png` |
| Judul kartu / seksi | Bold, sekitar 18–20 px | `27_keranjang_banyak_vendor.png`, `01_dasbor_vendor_pengajuan_masuk.png` |
| Isi teks | Regular (400), sekitar 15–16 px | `01_landing_page.png` |
| Label form, nama produk, tombol | SemiBold/Bold (600–700), sekitar 13–14 px | `05_daftar_akun_pembeli.png`, `16_detail_produk.png` |
| Teks bantu, footer, keterangan | Regular, sekitar 12–13 px | `05_daftar_akun_pembeli.png` |
| Angka harga dan total | Bold; total dan judul panel dibuat lebih tebal dari baris rincian | `40_pembayaran_penawaran_vendor_ongkir_dan_impor.png` |

**Palet warna**

| Token | Hex | Pemakaian | Rujukan |
|---|---|---|---|
| `bg-page` | `#FFF8E8` | Latar halaman (krem) | semua layar |
| `header-gradient` | `#2EE0D2` ke `#2BA0B9` (kiri ke kanan) | Header dan banner hero beranda | `01_landing_page.png`, `01_beranda.png` |
| `primary` | `#227C9D` | Tombol utama, tab/chip terpilih, menu aktivitas profil, tautan aksi | `02_masuk_tab_pembeli.png`, `04_profil_pembeli.png` |
| `text` | `#0F2E3D` | Teks utama dan judul | semua layar |
| `accent` | `#FFCB77` | Tombol sekunder (Daftar, Jadi vendor), chip filter, bubble chat pengguna, badge status kuning | `01_landing_page.png`, `26_chat_pesan_terkirim.png` |
| `surface` | `#FFFFFF` | Kartu, input, modal | `16_detail_produk.png` |
| `border` | `#DBE0E2` | Garis tepi kartu dan input | `16_detail_produk.png` |
| `tint-mint` | `#E4F6F3` | Placeholder foto produk, blok estimasi tiba, avatar inisial | `16_detail_produk.png`, `32_detail_pesanan_setelah_bayar_dikemas.png` |
| `success-soft` | `#BDF3CD` | Chip "Dana ditahan · siap dikemas" di dasbor vendor | `01_dasbor_vendor_pengajuan_masuk.png` |
| `stage-done` | `#2EE0D2` | Chip tahap yang sudah dilalui di stepper vendor | `01_dasbor_vendor_pengajuan_masuk.png` |
| `danger` | `#C0392B` | Tombol Tolak dan pesan error | `04_pengajuan_isi_ongkir_dan_biaya_impor.png`, `04_masuk_error_akun_tidak_ditemukan.png` |
| `coral` | `#FE6D73` | Badge "Ditolak", penanda angka notifikasi, logo toko baru | `37_pesanan_saya_semua_ada_belum_bayar_dan_ditolak.png`, `17_daftar_vendor_berhasil_toko_aktif.png` |

**Layout dan komponen**

| Komponen | Spesifikasi | Rujukan |
|---|---|---|
| Header | Tinggi sekitar 67 px; logo teks kiri; kelompok ikon dalam pill putih di kanan dengan badge angka | `10_kategori_produk.png` |
| Lebar konten | Sekitar 1.150 px (margin samping sekitar 64 px) pada halaman katalog dan detail | `16_detail_produk.png` |
| Tombol utama | Latar `primary`, teks putih, tinggi sekitar 41 px, sudut membulat | `02_masuk_tab_pembeli.png` |
| Tombol sekunder / outline | Latar `accent`, atau putih dengan garis tepi `border` | `01_landing_page.png`, `27_keranjang_banyak_vendor.png` |
| Tombol destruktif | Latar `danger`, teks putih (Tolak) | `04_pengajuan_isi_ongkir_dan_biaya_impor.png` |
| Kartu | Putih, garis tepi tipis, sudut membulat, bayangan ringan | `16_detail_produk.png` |
| Kartu produk | Foto placeholder "FOTO PRODUK" dengan ikon kategori, ikon hati kanan atas, nama, harga, link vendor, "Jasa Rp…", rating dan jumlah ulasan, lokasi | `01_beranda.png`, `08_negara_jepang_daftar_produk.png` |
| Chip / pill / tab | Sudut membulat penuh; tab tidak aktif berwarna biru-teal (turunan `primary`), tab aktif berwarna `accent` | `02_masuk_tab_pembeli.png`, `37_pesanan_saya_semua_ada_belum_bayar_dan_ditolak.png`, `18_pesanan_toko_tab_dikemas.png` |
| Form | Label tebal kecil di atas input; input putih bergaris tepi; placeholder abu; teks bantu kecil; error merah di atas tombol kirim | `05_daftar_akun_pembeli.png`, `06_daftar_error_usia_kurang_17.png` |
| Modal | Overlay gelap kebiruan, kartu putih di tengah, tombol tutup (X) kanan atas | `30_qris_kode_qr_dinamis.png`, `46_modal_rating_barang.png` |
| Timeline vertikal | Titik biru terisi = selesai, titik kuning = sedang berjalan, titik kosong = belum; garis penghubung vertikal | `32_detail_pesanan_setelah_bayar_dikemas.png`, `45_detail_pesanan_laporan_masalah_dana_ditahan.png` |
| Progress bar | Garis tipis di bawah blok estimasi tiba | `32_detail_pesanan_setelah_bayar_dikemas.png` |
| Stepper wizard | 4 segmen bar berlabel (Akun, Toko, Barang, Aktifkan) dengan lingkaran bernomor/centang | `13_daftar_vendor_langkah1_data_pemilik.png` s.d. `16_daftar_vendor_langkah4_tinjau_dan_aktifkan.png` |
| Status badge | Pill kecil; kuning untuk proses, koral untuk ditolak | `24_pesanan_saya_pengajuan_menunggu_vendor.png`, `37_pesanan_saya_semua_ada_belum_bayar_dan_ditolak.png` |

**Pola layar yang dipakai berulang**

- **Daftar + panel samping:** hasil pencarian (filter kiri, grid kanan, `18_hasil_pencarian_tas.png`), katalog vendor (daftar kiri, form kanan, `25_katalog_barang.png`), keranjang (daftar kiri, ringkasan kanan, `27_keranjang_banyak_vendor.png`), pembayaran (rincian kiri, ringkasan/metode kanan, `28_pembayaran_checkout_barang_vendor_langsung.png`).
- **Detail pesanan 2 kolom:** kiri Pelacakan pesanan, kanan Ringkasan, Dana pesanan, dan Aksi (`32_detail_pesanan_setelah_bayar_dikemas.png`, `13_detail_pesanan_perlu_dikemas_dana_ditahan.png`).
- **Empty state:** satu kartu berisi kalimat singkat dan satu tombol tindakan, misalnya "Keranjang masih kosong." + Mulai belanja (`22_keranjang_kosong.png`), "Belum ada percakapan…" + Lihat daftar vendor (`21_chat_belum_ada_percakapan.png`), "Tidak ada pengajuan baru." (`38_dasbor_vendor_toko_baru.png`).
- **Placeholder aset:** foto produk dan foto bukti kemas masih berupa kotak bertuliskan "FOTO PRODUK" atau ikon (`16_detail_produk.png`, `44_detail_pesanan_dikirim_lacak_resi.png`); aset foto final belum ada.

## 7. Kebutuhan Fungsional

Prioritas:
- **P0 — Wajib:** diperlukan untuk alur utama MVP.
- **P1 — Penting:** mendukung pengalaman produk secara lengkap.
- **P2 — Lanjutan:** dapat dikembangkan setelah MVP stabil.

### 7.1 Registrasi dan autentikasi

**Prioritas: P0**

**Rujukan mockup:** `01_landing_page.png` s.d. `06_daftar_error_usia_kurang_17.png`, `08_daftar_akun_pembeli_terisi.png` s.d. `12_masuk_setelah_reset_password.png`, `03_pengaturan_akun.png`

**Penyelarasan mockup:**
- Formulir daftar pembeli: Nama lengkap, Username, Email, Nomor telepon (awalan +62), Tanggal lahir, Password (minimal 8 karakter), dengan teks bantu "Wajib berusia 17+ pada tanggal pendaftaran." (`05_daftar_akun_pembeli.png`).
- Pendaftaran usia di bawah 17 tahun ditolak dengan pesan "Pendaftaran ditolak: usia minimal 17 tahun." (`06_daftar_error_usia_kurang_17.png`).
- Halaman Masuk memiliki tab **Pembeli | Vendor**, opsi Ingat saya, dan tautan Lupa password? (`02_masuk_tab_pembeli.png`, `03_masuk_tab_vendor_dengan_akun_demo.png`). Tombol **Coba akun demo (Titip Tokyo)** hanya untuk prototipe (`03_masuk_tab_vendor_dengan_akun_demo.png`).
- Pesan error login di mockup berbunyi "Akun tidak ditemukan. Periksa email/username, atau daftar dulu." (`04_masuk_error_akun_tidak_ditemukan.png`). Pesan ini membedakan akun tidak ada dari password salah sehingga berisiko membocorkan keberadaan akun. Disarankan memakai pesan generik sesuai tabel bagian 15.
- Lupa password terdiri dari **3 langkah**: verifikasi email (`09_lupa_password_langkah1_email.png`), cocokkan nomor telepon (`10_lupa_password_langkah2_nomor_telepon.png`), buat password baru dan konfirmasi (`11_lupa_password_langkah3_password_baru.png`), lalu kembali ke halaman Masuk (`12_masuk_setelah_reset_password.png`). Mockup tidak menampilkan OTP atau tautan email, sehingga mekanisme verifikasinya perlu diputuskan.

Fungsi:
- Pengguna memilih jenis akun Pembeli atau Vendor.
- Formulir memuat nama lengkap, username, email, nomor telepon, tanggal lahir, dan password.
- Pengguna menyatakan berusia minimal 17 tahun dan menyetujui Syarat Penggunaan serta Kebijakan Privasi.
- Sistem menolak pendaftaran jika usia belum mencapai 17 tahun.
- Sistem memeriksa keunikan email dan username.
- Login menggunakan email atau username dan password.
- Tersedia opsi ingat saya dan lupa password.

Kriteria penerimaan:
- Akun tidak dapat dibuat jika usia kurang dari 17 tahun.
- Email dan username tidak boleh duplikat.
- Password minimal 8 karakter sesuai rancangan.
- Password disimpan dalam bentuk hash, bukan teks asli.
- Pengguna diarahkan ke dashboard sesuai peran setelah login.

### 7.2 Beranda dan katalog

**Prioritas: P0**

**Rujukan mockup:** `01_beranda.png`, `02_beranda_semua_barang.png`, `62_beranda_setelah_toko_baru_bergabung.png`, `29_profil_toko_tampilan_publik_milik_sendiri.png`

**Penyelarasan mockup:**
- Banner hero "Mau titip dari mana hari ini?" dengan tiga tombol pintasan: **Jelajahi Negara**, **Kategori Produk**, **Daftar Vendor** (`01_beranda.png`).
- Bagian "Barang yang mungkin Anda sukai" berupa grid 5 kolom. Tombol **Lihat lebih banyak (15)** memuat sisa produk (`01_beranda.png` ke `02_beranda_semua_barang.png`).
- Produk yang stoknya habis diberi badge merah **Stok habis** (`29_profil_toko_tampilan_publik_milik_sendiri.png`, `62_beranda_setelah_toko_baru_bergabung.png`).
- Toko yang baru bergabung langsung muncul di beranda dan Daftar vendor (`62_beranda_setelah_toko_baru_bergabung.png`, `63_daftar_vendor_dengan_toko_baru.png`).

Fungsi:
- Menampilkan bagian “Barang yang mungkin Anda sukai”.
- Menampilkan negara tujuan.
- Menampilkan kategori produk.
- Menampilkan daftar vendor.
- Kartu produk memuat foto, nama, harga barang, harga jasa, rating/ulasan, serta lokasi vendor.
- Ikon hati digunakan untuk menyimpan produk.

Kriteria penerimaan:
- Produk yang tampil memiliki relasi ke vendor.
- Informasi harga dan lokasi konsisten dengan data detail produk.
- Produk yang tidak aktif atau dihapus tidak ditampilkan sebagai produk tersedia.

### 7.3 Jelajahi negara dan kategori

**Prioritas: P1**

**Rujukan mockup:** `07_jelajah_negara.png` s.d. `11_kategori_skincare_daftar_produk.png`

**Penyelarasan mockup:**
- Halaman **Jelajahi negara** menampilkan 5 kartu (Jepang, Korea, Tiongkok, Thailand, Singapura) dengan daftar kota dan tombol Lihat produk (`07_jelajah_negara.png`).
- Halaman negara berjudul "Yuk, pilih barang berkualitas dari <Negara>!" (`08_negara_jepang_daftar_produk.png`, `09_negara_korea_daftar_produk.png`).
- **Kategori produk** memakai Bahasa Indonesia: Pakaian, Minuman, Aksesoris, Herbal, Skincare, Furnitur, Merchandise (`10_kategori_produk.png`). Halaman kategori berjudul sesuai nama kategori (`11_kategori_skincare_daftar_produk.png`).

Negara:
- Jepang — contoh kota pada rancangan: Tokyo dan Osaka.
- Korea — Seoul dan Busan.
- Tiongkok — Shanghai dan Guangzhou.
- Thailand — Bangkok dan Chiang Mai.
- Singapura — Singapura.

Kategori pada mockup (Bahasa Indonesia, `10_kategori_produk.png`):
- Pakaian.
- Minuman.
- Aksesoris.
- Herbal.
- Skincare.
- Furnitur.
- Merchandise.

(Rancangan awal memakai istilah Inggris Clothing, Beverages, Accessories, Herbs, Skincare, Furniture, Merchandise. Mockup sudah memakai istilah Indonesia, sehingga ini yang dijadikan acuan.) Sistem sebaiknya menyimpan kategori sebagai data terstruktur agar admin dapat mengubah label tanpa mengubah kode program.

### 7.4 Pencarian dan filter

**Prioritas: P0**

**Rujukan mockup:** `12_daftar_vendor.png`, `13_daftar_vendor_filter_jepang.png`, `18_hasil_pencarian_tas.png` s.d. `20_pencarian_dengan_vendor_cocok.png`, `37_pencarian_pesanan_toko.png`

**Penyelarasan mockup:**
- Panel filter di kiri: Kata kunci, Negara, Kategori, Harga minimum, Harga maksimum, **Harga ongkir (estimasi maksimum)**, Urutan (Paling relevan, Harga terendah), tombol **Terapkan filter** dan **Reset filter**. Catatan di bawahnya: "Ongkir dihitung per negara asal barang." (`18_hasil_pencarian_tas.png`, `19_pencarian_filter_negara_jepang_harga_terendah.png`).
- Header hasil: "Hasil untuk "tas" · 5 barang ditemukan" dan "Harga belum termasuk jasa dan ongkir" (`18_hasil_pencarian_tas.png`).
- Jika kata kunci cocok dengan vendor atau negara, muncul blok **Vendor yang cocok** di atas hasil (`20_pencarian_dengan_vendor_cocok.png`).
- Daftar vendor punya filter Negara dan Kategori, jumlah "n vendor Indonesia tersedia", dan tombol **+ Buka toko** (`12_daftar_vendor.png`, `13_daftar_vendor_filter_jepang.png`).
- Pada akun vendor, kolom pencarian header memfilter halaman **Pesanan toko** berdasarkan nama pembeli (contoh "Hasil untuk "rani"", `37_pencarian_pesanan_toko.png`).

Fungsi:
- Mencari produk atau jasa berdasarkan kata kunci.
- Mencari vendor.
- Filter berdasarkan negara, kategori, harga minimum, harga maksimum, harga ongkir, dan urutan hasil.
- Menampilkan hasil yang relevan dan kondisi kosong jika tidak ada hasil.

Kriteria penerimaan:
- Filter dapat digunakan sendiri-sendiri maupun bersamaan.
- Rentang harga minimum tidak boleh lebih besar dari harga maksimum.
- Hasil pencarian hanya menampilkan produk/vendor yang aktif.

### 7.5 Detail produk

**Prioritas: P0**

**Rujukan mockup:** `16_detail_produk.png`, `17_detail_produk_jumlah_2_warna_hitam.png`, `54_detail_produk_dengan_ulasan_pembeli.png`

**Penyelarasan mockup:**
- Layout 3 kolom: foto dan kartu vendor mini (kiri), info produk (tengah), panel **Ringkasan pembelian** (kanan) (`16_detail_produk.png`).
- Info produk: badge "JEPANG / PAKAIAN", nama, rating dan jumlah ulasan, status Tersedia, harga, harga jasa, "Dijual oleh", deskripsi, negara asal dan lokasi, **Jumlah barang** (stepper), **Pilihan warna**, tombol Hubungi vendor.
- Ringkasan pembelian: Harga barang, Harga jasa, Subtotal barang + jasa, Estimasi ongkir, Biaya impor ("Dikonfirmasi vendor"), Estimasi total, lalu tombol **Ajukan pembelian** dan **Tambah ke keranjang**.
- Ringkasan ikut berubah saat jumlah diubah (jumlah 2 menjadi total Rp615.000, `17_detail_produk_jumlah_2_warna_hitam.png`). Estimasi ongkir tampak tetap (Rp45.000) walau jumlah bertambah.
- Di bawahnya ada blok **Pengiriman & ketentuan** (estimasi tiba 7–14 hari setelah barang dibeli) dan **Ulasan pembeli** (`54_detail_produk_dengan_ulasan_pembeli.png`).
- Varian di mockup hanya **warna** (Natural, Hitam). Ukuran belum tampak. Ketersediaan hanya berupa status "Tersedia", bukan jumlah stok.

Informasi yang ditampilkan:
- Nama, foto, deskripsi, kategori, negara, dan lokasi produk.
- Nama dan profil vendor.
- Harga barang dan harga jasa.
- Jumlah stok atau ketersediaan.
- Varian, misalnya warna dan ukuran.
- Estimasi ongkos kirim dan waktu tiba jika tersedia.
- Informasi biaya impor jika dikenakan.
- Rating dan jumlah pesanan selesai vendor.
- Tombol Hubungi Vendor, Ajukan Pembelian, dan aksi simpan produk.

Kriteria penerimaan:
- Vendor pemilik produk terlihat jelas.
- Pembeli wajib memilih varian dan jumlah yang valid sebelum mengajukan pembelian.
- Pembayaran belum tersedia sebelum vendor menerima pengajuan dan mengonfirmasi rincian biaya.

### 7.6 Profil vendor

**Prioritas: P1**

**Rujukan mockup:** `14_profil_vendor_tab_barang.png`, `15_profil_vendor_tab_ulasan.png`, `55_profil_vendor_ulasan_setelah_rating.png`, `63_daftar_vendor_dengan_toko_baru.png`, `29_profil_toko_tampilan_publik_milik_sendiri.png`

**Penyelarasan mockup:**
- Header profil: avatar inisial, nama toko, "Vendor Indonesia · Tokyo, Jepang", "4.9 / 5 · 128 pesanan selesai · Bergabung 2024", dan "Menerima Pakaian, Aksesoris, Merchandise. Estimasi pengiriman 7–14 hari setelah barang dibeli." (`14_profil_vendor_tab_barang.png`, `15_profil_vendor_tab_ulasan.png`).
- Tombol yang tersedia hanya **Hubungi vendor**. Tombol "Ajukan Titipan" pada PRD v1.2 tidak tampak di mockup.
- Tab **Barang | Ulasan**. Kartu ulasan memuat bintang, nama dan kota pembeli, nama produk, dan komentar (`55_profil_vendor_ulasan_setelah_rating.png`).
- Toko baru menampilkan "Belum ada ulasan" (`63_daftar_vendor_dengan_toko_baru.png`). Vendor melihat profil publiknya sendiri dengan tombol **Edit profil toko** (`29_profil_toko_tampilan_publik_milik_sendiri.png`).

Informasi:
- Nama toko/username.
- Negara dan kota lokasi vendor.
- Status toko.
- Rating dan jumlah pesanan selesai.
- Kategori barang yang diterima.
- Tab Barang dan Ulasan.
- Tombol Ajukan Titipan dan Hubungi Vendor.

### 7.7 Barang tersimpan

**Prioritas: P1**

**Rujukan mockup:** `05_barang_tersimpan.png`, `06_barang_tersimpan_filter_negara_jepang.png`

**Penyelarasan mockup:**
- Filter **Negara**, keterangan jumlah "6 barang disimpan · urut terakhir disimpan", dan ikon hati merah terisi pada kartu (`05_barang_tersimpan.png`, `06_barang_tersimpan_filter_negara_jepang.png`).

Fungsi:
- Pembeli menyimpan atau menghapus produk melalui ikon hati.
- Halaman Barang Tersimpan menampilkan seluruh produk favorit.
- Filter berdasarkan negara.
- Pengurutan, misalnya terakhir disimpan.

Kriteria penerimaan:
- Satu produk tidak boleh tersimpan dua kali oleh pengguna yang sama.
- Data favorit setiap pengguna terpisah.
- Produk yang tidak lagi aktif diberi penanda atau tidak ditawarkan untuk checkout.

### 7.8 Keranjang

**Prioritas: P0**

**Rujukan mockup:** `22_keranjang_kosong.png`, `27_keranjang_banyak_vendor.png`

**Penyelarasan mockup:**
- Keranjang dikelompokkan per vendor (nama toko, lokasi, rating), tiap item punya checkbox, stepper jumlah, dan tombol Hapus. Ada **Pilih semua** dan **Hapus terpilih** (`27_keranjang_banyak_vendor.png`).
- Panel **Ringkasan** menampilkan Harga barang, Harga jasa, Subtotal barang + jasa, Estimasi ongkir, Biaya impor ("Dikonfirmasi vendor"), dan Estimasi total, dengan catatan "Tiap vendor menjadi satu pengajuan terpisah. Harga final dan biaya impor, bila ada, dikonfirmasi vendor sebelum pembayaran."
- Tombol **Ajukan pembelian (n)** dan **Lanjut belanja**. Keranjang kosong menampilkan "Keranjang masih kosong." dan tombol Mulai belanja (`22_keranjang_kosong.png`).

Fungsi:
- Menambahkan produk, memilih varian, mengubah jumlah, dan menghapus produk.
- Mengelompokkan item berdasarkan vendor.
- Menampilkan ringkasan harga barang, total jasa, estimasi ongkir, dan estimasi total.
- Setiap vendor menjadi satu pengajuan terpisah.
- Menjelaskan bahwa biaya final dan biaya impor (jika ada) dikonfirmasi vendor sebelum pembayaran.

Kriteria penerimaan:
- Jumlah barang minimal satu dan tidak melebihi ketersediaan yang tercatat.
- Perhitungan subtotal dan total dilakukan di backend, bukan hanya mengandalkan angka dari browser.
- Sistem memisahkan pengajuan jika item berasal dari vendor berbeda.
- Perubahan harga/ketersediaan harus divalidasi kembali saat pengajuan.

### 7.9 Pengajuan pembelian dan konfirmasi vendor

**Prioritas: P0**

**Rujukan mockup:** `24_pesanan_saya_pengajuan_menunggu_vendor.png`, `35_notifikasi_penawaran_dari_vendor.png`, `37_pesanan_saya_semua_ada_belum_bayar_dan_ditolak.png`, `01_dasbor_vendor_pengajuan_masuk.png`, `03_pengajuan_masuk_daftar.png` s.d. `05_pengajuan_masuk_setelah_diterima_dan_ditolak.png`, `11_dasbor_vendor_pesanan_perlu_dikemas.png`

**Penyelarasan mockup:**
- Pengajuan pembeli muncul di Pesanan Saya pada bagian **Pengajuan ke vendor** dengan ID `#AJ-xxx` dan status "Menunggu keputusan vendor" atau "Ditolak" (`24_pesanan_saya_pengajuan_menunggu_vendor.png`, `37_pesanan_saya_semua_ada_belum_bayar_dan_ditolak.png`).
- Kartu pengajuan di dasbor vendor memuat nama pembeli, **Anggaran barang**, alamat kirim, stepper 6 tahap (Pengajuan, Diterima, Dibayar, Dikemas, Dikirim, Selesai), kolom **Ongkir (Rp)** dan **Biaya impor (Rp)**, serta tombol **Terima & kirim penawaran** dan **Tolak** (`01_dasbor_vendor_pengajuan_masuk.png`, `04_pengajuan_isi_ongkir_dan_biaya_impor.png`).
- Menerima pengajuan dan mengirim rincian biaya adalah **satu aksi**. Setelah itu pembeli menerima notifikasi "Penawaran dari <vendor>" dengan tombol Bayar sekarang (`35_notifikasi_penawaran_dari_vendor.png`) dan pesanan berstatus Belum bayar (`38_pesanan_saya_tab_belum_bayar.png`, `39_detail_pesanan_belum_bayar.png`). Pengajuan yang sudah diproses tetap terdaftar di halaman Pengajuan masuk (`05_pengajuan_masuk_setelah_diterima_dan_ditolak.png`).
- Permintaan titipan barang di luar katalog belum memiliki formulir sendiri di mockup. Permintaan tersebut tampak diajukan lewat chat, misalnya "Kak, bisa titip kamera film?" (`09_chat_vendor_daftar_percakapan.png`). Perlu diputuskan apakah formulir permintaan titipan akan dibuat.

Fungsi:
- Pembeli mengajukan pembelian produk katalog atau mengirim permintaan titipan kepada vendor.
- Pengajuan memuat produk/permintaan, varian, jumlah, alamat tujuan, dan catatan yang diperlukan.
- Vendor melihat pengajuan masuk pada Dasbor Vendor.
- Vendor dapat menerima atau menolak pengajuan.
- Saat memproses pengajuan, vendor mengisi atau mengonfirmasi rincian biaya yang diperlukan, termasuk ongkos kirim dan biaya impor bila ada.
- Setelah vendor mengonfirmasi pengajuan dan rincian biaya, pembeli menerima notifikasi dan dapat melanjutkan ke pembayaran.
- Pembeli dapat menggunakan chat untuk meminta klarifikasi sebelum membayar.

Kriteria penerimaan:
- Setiap pengajuan memiliki ID unik.
- Status dan waktu perubahan status tercatat.
- Vendor hanya dapat memproses pengajuan miliknya.
- Pengajuan yang ditolak tidak dapat dilanjutkan ke pembayaran.
- Pengajuan yang belum dikonfirmasi vendor tidak dapat dibayar.
- Rincian biaya yang ditampilkan kepada pembeli harus sama dengan nilai yang digunakan backend saat membuat transaksi pembayaran.

### 7.10 Rincian biaya pesanan

**Prioritas: P0**

**Rujukan mockup:** `28_pembayaran_checkout_barang_vendor_langsung.png`, `29_pembayaran_ubah_alamat.png`, `39_detail_pesanan_belum_bayar.png`, `40_pembayaran_penawaran_vendor_ongkir_dan_impor.png`, `04_pengajuan_isi_ongkir_dan_biaya_impor.png`

**Penyelarasan mockup:**
- Halaman **Pembayaran** dua kolom. Kiri: ringkasan pesanan (`#JT-xxx`, item, vendor) dan **Alamat penerima** dengan tombol **Ubah alamat**. Kanan: **Rincian biaya** (Harga barang, Harga jasa, Subtotal barang + jasa, Ongkir, Biaya impor, Total) dan **Metode pembayaran** QRIS (`40_pembayaran_penawaran_vendor_ongkir_dan_impor.png`).
- Ubah alamat membuka kolom teks alamat dan tombol **Simpan alamat** (`29_pembayaran_ubah_alamat.png`).
- Subjudul halaman: "Tinjau rincian, alamat, dan biaya impor sebelum mengonfirmasi."
- Badge pesanan berbunyi **"Penawaran dikonfirmasi"** dan tombol vendor berbunyi **"Terima & kirim penawaran"**. Istilah "penawaran" bertentangan dengan keputusan bahwa tidak ada fitur penawaran harga terpisah. Disarankan label diganti menjadi "Rincian biaya dikonfirmasi".
- Pada `28_pembayaran_checkout_barang_vendor_langsung.png`, biaya impor masih berlabel "Dikonfirmasi vendor" padahal badge sudah "Penawaran dikonfirmasi", dan baris ongkir berlabel "Estimasi ongkir" sedangkan di `40_pembayaran_penawaran_vendor_ongkir_dan_impor.png` berlabel "Ongkir". Label perlu diseragamkan.

Rincian biaya ditampilkan sebagai bagian dari proses konfirmasi pengajuan dan halaman pembayaran, bukan sebagai fitur penawaran harga atau negosiasi terpisah.

Rincian sekurang-kurangnya dapat memuat:
- Harga barang.
- Biaya jasa vendor.
- Ongkos kirim.
- Biaya impor bila dikenakan/diketahui.
- Biaya tambahan lain yang disepakati, bila ada.
- Estimasi total yang harus dibayar.
- Estimasi waktu tiba jika tersedia.

Ketentuan:
- Vendor mengisi atau mengonfirmasi komponen biaya yang menjadi tanggung jawabnya sebelum pembeli membayar.
- Pembeli dapat melihat rincian biaya dan alamat penerima pada halaman pembayaran.
- Pembeli dapat mengubah alamat penerima sebelum pembayaran jika alur mockup menyediakan opsi tersebut.
- Total dihitung ulang dan divalidasi di backend.
- Perubahan rincian setelah pembeli melanjutkan pembayaran harus ditangani sebagai perubahan pesanan yang tercatat dan tidak boleh mengubah transaksi yang sudah dibayar secara diam-diam.
- Sistem tidak menyediakan alur persetujuan/penolakan penawaran harga yang berdiri sendiri.

### 7.11 Chat

**Prioritas: P1**

**Rujukan mockup:** `21_chat_belum_ada_percakapan.png`, `25_chat_percakapan_baru_dengan_vendor.png`, `26_chat_pesan_terkirim.png`, `56_chat_pembeli_dengan_balasan_vendor.png`, `09_chat_vendor_daftar_percakapan.png`, `10_chat_vendor_balas_pembeli.png`, `32_chat_vendor_setelah_pesanan.png`

**Penyelarasan mockup:**
- Dua panel: daftar percakapan (kolom pencarian "Cari nama...", avatar inisial, preview pesan terakhir, badge belum dibaca) dan panel percakapan dengan nama lawan bicara di atas (`09_chat_vendor_daftar_percakapan.png`).
- Panel percakapan punya tombol **A− / A+** untuk mengatur ukuran teks, dan kotak pesan yang tingginya dapat ditarik ("Tarik pojok kanan bawah kotak pesan untuk mengatur tinggi.").
- Bubble pesan pengguna berwarna `accent` di kanan; bubble lawan bicara putih di kiri; keduanya memuat nama dan jam (`56_chat_pembeli_dengan_balasan_vendor.png`).
- Percakapan dibuat dari tombol **Hubungi vendor**. Empty state: "Belum ada percakapan. Buka toko vendor lalu tekan Hubungi vendor." + tombol Lihat daftar vendor (`21_chat_belum_ada_percakapan.png`).

Fungsi:
- Daftar percakapan pembeli/vendor.
- Melihat riwayat pesan.
- Mengirim pesan teks.
- Menampilkan identitas lawan bicara dan waktu pesan.
- Menampilkan indikator pesan belum dibaca.
- Percakapan dapat digunakan untuk membahas ketersediaan barang, varian, biaya, dan kendala.

Catatan implementasi:
- MVP dapat menggunakan HTTP polling berkala.
- WebSocket dapat dipertimbangkan jika diperlukan komunikasi real-time.
- Unggah gambar/file tidak diperlukan.

### 7.12 Pembayaran QRIS melalui Payment Gateway

Prioritas: P0 untuk integrasi pembayaran; bergantung pada kesiapan akun Payment Gateway, kredensial API, dan dukungan mekanisme penahanan serta pencairan dana.

**Rujukan mockup:** `30_qris_kode_qr_dinamis.png`, `31_qris_kode_kedaluwarsa.png`, `32_detail_pesanan_setelah_bayar_dikemas.png`, `41_qris_bayar_pesanan_vendor.png`, `42_detail_pesanan_dibayar_dana_ditahan.png`, `44_detail_pesanan_dikirim_lacak_resi.png`, `45_detail_pesanan_laporan_masalah_dana_ditahan.png`, `49_detail_pesanan_dana_ditahan_cair_otomatis_7_hari.png`, `20_dasbor_vendor_dana_cair_dan_ditahan.png`, `36_layanan_pelanggan_asisten_ai_vendor.png`

**Penyelarasan mockup:**
- Modal **Bayar dengan QRIS** berisi nominal, nomor pesanan, kode QR dinamis, hitung mundur "Berlaku 09:59" (**10 menit**), petunjuk pindai, dan tombol **Saya sudah membayar** (`30_qris_kode_qr_dinamis.png`, `41_qris_bayar_pesanan_vendor.png`). Kode yang habis masa berlakunya diganti pesan "Kode QR kedaluwarsa" dan tombol **Buat kode QR baru** (`31_qris_kode_kedaluwarsa.png`).
- Panel **Dana pesanan** terdiri dari 3 tahap: Pembayaran QRIS diterima, **Dana ditahan JusTips**, Dana dicairkan ke vendor (`42_detail_pesanan_dibayar_dana_ditahan.png`).
- Aturan 7 hari di mockup: "Dana baru diteruskan ke vendor setelah Anda mengonfirmasi pesanan diterima, atau otomatis 7 hari setelah barang dikirim jika tidak ada laporan masalah." Tanggal pencairan otomatis ditampilkan (contoh "4 Desember 2026") dan ada tombol prototipe **Demo: majukan 7 hari** (`49_detail_pesanan_dana_ditahan_cair_otomatis_7_hari.png`).
- Laporan masalah: tahap pencairan berubah menjadi "Ditunda karena ada laporan masalah" dan tersedia tombol **Batalkan laporan masalah** (`45_detail_pesanan_laporan_masalah_dana_ditahan.png`).
- Pembeli melihat "Dana ditahan JusTips", tetapi Asisten AI untuk vendor menyebut dana "ditahan gateway pembayaran" (`36_layanan_pelanggan_asisten_ai_vendor.png`). Pihak penahan dana perlu dipastikan (bagian 19).
- Dasbor vendor menampilkan **Dana sudah cair** dan **Dana ditahan** (`20_dasbor_vendor_dana_cair_dan_ditahan.png`).

Fungsi:
- Sistem menyediakan metode pembayaran QRIS setelah vendor menyetujui pengajuan dari pembeli.
- Sistem membuat transaksi pembayaran melalui Payment Gateway berdasarkan total pengajuan yang telah disepakati.
- Pembeli melakukan pembayaran dengan memindai kode QRIS yang dihasilkan oleh Payment Gateway.
- Sistem menerima dan memverifikasi status pembayaran melalui mekanisme resmi Payment Gateway, seperti callback atau webhook.
- Setelah pembayaran berhasil diverifikasi, dana ditahan sementara dan belum diteruskan kepada vendor.
- Sistem memperbarui status pembayaran dan menampilkan informasi pembayaran kepada pembeli dan vendor.
- Pembeli dapat mengonfirmasi penerimaan barang setelah pesanan diterima.
- Mockup juga menampilkan pelaporan masalah saat dana masih ditahan.
- Jika pembeli tidak melakukan konfirmasi atau pelaporan masalah dalam **7 hari setelah barang dikirim** (sesuai teks di `49_detail_pesanan_dana_ditahan_cair_otomatis_7_hari.png`), pesanan selesai otomatis dan dana diproses untuk pencairan kepada vendor. Aturan ini masih perlu disahkan secara bisnis.
- Setelah pesanan dinyatakan selesai, sistem memproses pencairan atau penerusan dana kepada vendor melalui mekanisme Payment Gateway.
- Sistem mengirimkan notifikasi kepada pembeli dan vendor ketika pembayaran berhasil serta ketika dana berhasil diteruskan kepada vendor.

Kriteria penerimaan:
- Pembayaran hanya dapat dilakukan setelah vendor menyetujui pengajuan.
- Setiap transaksi memiliki nomor referensi unik.
- Status pembayaran tidak boleh diubah menjadi berhasil hanya berdasarkan redirect browser atau tampilan halaman pembayaran.
- Backend wajib memverifikasi status transaksi melalui callback/webhook resmi dari Payment Gateway.
- Dana yang telah dibayarkan pembeli tidak langsung diteruskan kepada vendor sebelum pesanan dinyatakan selesai. Mockup menunjukkan mekanisme dana ditahan, pelaporan masalah, dan pencairan otomatis setelah 7 hari; aturan operasional final tetap perlu disepakati.
- Pencairan dana kepada vendor hanya dapat diproses setelah pesanan dinyatakan selesai, baik melalui konfirmasi pembeli maupun penyelesaian otomatis sesuai aturan 7 hari yang disepakati.
- Proses penerimaan callback/webhook dan pencairan dana harus bersifat idempotent agar pemrosesan berulang tidak menyebabkan transaksi atau pencairan ganda.
- Sistem harus mencatat riwayat pembayaran, penahanan dana, konfirmasi penerimaan, dan pencairan dana.
- Pembeli dan vendor dapat melihat status pembayaran serta status pencairan dana secara transparan.

Catatan:
- Payment Gateway yang dipilih harus mendukung QRIS serta mekanisme penahanan dana sementara dan pencairan dana kepada vendor (delayed settlement, marketplace settlement, atau mekanisme sejenis).
- Tidak semua Payment Gateway menyediakan fitur escrow atau penahanan dana. Ketersediaan fitur tersebut perlu dikonfirmasi kepada penyedia layanan sebelum integrasi.
- Mekanisme pencairan dana, biaya transaksi, biaya administrasi, dan jadwal settlement perlu disepakati.
- Ketentuan pembatalan pesanan, sengketa transaksi, dan kondisi ketika pembeli tidak mengonfirmasi penerimaan barang perlu ditentukan.
- Mekanisme penahanan dan penyaluran dana harus mengikuti ketentuan hukum serta kebijakan Payment Gateway yang digunakan.

### 7.13 Pesanan dan pelacakan

**Prioritas: P0**

**Rujukan mockup:** `24_pesanan_saya_pengajuan_menunggu_vendor.png`, `32_detail_pesanan_setelah_bayar_dikemas.png` s.d. `34_pesanan_saya_tab_dikemas.png`, `37_pesanan_saya_semua_ada_belum_bayar_dan_ditolak.png` s.d. `39_detail_pesanan_belum_bayar.png`, `42_detail_pesanan_dibayar_dana_ditahan.png` s.d. `53_pesanan_saya_semua_status_lengkap.png`, `06_pesanan_toko_semua.png` s.d. `08_detail_pesanan_menunggu_pembayaran.png`, `12_pesanan_toko_tab_perlu_dikemas.png` s.d. `24_detail_pesanan_dikemas_2_dari_4.png`

**Penyelarasan mockup:**
- **Daftar Pesanan Saya:** bagian "Pengajuan ke vendor" di atas, lalu tab **Semua, Belum bayar, Dikemas, Dikirim, Selesai** (`33_pesanan_saya_semua_pengajuan_dan_dikemas.png`, `37_pesanan_saya_semua_ada_belum_bayar_dan_ditolak.png`, `43_pesanan_saya_tab_dikirim.png`, `52_pesanan_saya_tab_selesai.png`). Tiap kartu memuat nomor, vendor, item, total, estimasi tiba, progress bar, dan tombol (Bayar sekarang, Lacak pesanan/Lihat pesanan, Hubungi vendor, Butuh bantuan?).
- **Detail pesanan** (`32_detail_pesanan_setelah_bayar_dikemas.png`, `44_detail_pesanan_dikirim_lacak_resi.png`): blok Estimasi tiba ("7–14 hari setelah pembayaran"), **Pelacakan pesanan** (Pesanan diajukan, Penawaran dikonfirmasi, Pembayaran diterima, Barang dibeli & dikemas, Dikirim, Selesai), Ringkasan, Dana pesanan, dan Aksi.
- Tahap **Barang dibeli & dikemas** memiliki 4 sub-tahap: Barang dibeli, Kualitas dicek, Dibungkus aman, Foto bukti kemas dikirim, ditambah dua thumbnail foto bukti kemas (`44_detail_pesanan_dikirim_lacak_resi.png`). Setelah dikirim tampil nomor resi (contoh format "JNE-…").
- **Aksi pembeli** menurut kondisi: Bayar sekarang (`39_detail_pesanan_belum_bayar.png`); Hubungi vendor dan Butuh bantuan? (`42_detail_pesanan_dibayar_dana_ditahan.png`); Pesanan diterima, Laporkan masalah (`44_detail_pesanan_dikirim_lacak_resi.png`); Beri rating (`51_detail_pesanan_selesai_otomatis_belum_dirating.png`); setelah dirating tampil bintang "Rating Anda" (`48_detail_pesanan_selesai_dengan_rating.png`).
- **Sisi vendor:** tab **Semua, Belum bayar, Perlu dikemas, Dikemas, Dikirim, Selesai** (`06_pesanan_toko_semua.png`, `12_pesanan_toko_tab_perlu_dikemas.png`, `18_pesanan_toko_tab_dikemas.png`, `19_pesanan_toko_tab_dikirim.png`, `21_pesanan_toko_tab_selesai_dana_cair.png`). Pada kartu daftar, pesanan yang sudah dibayar menampilkan chip **Dana ditahan · siap dikemas** dan tombol **Mulai kemas barang** (`18_pesanan_toko_tab_dikemas.png`). Urutan tombol di panel **Kelola pesanan** pada halaman detail: **Mulai kemas** (`13_detail_pesanan_perlu_dikemas_dana_ditahan.png`), lalu tombol "Selesai: <tahap>" untuk menandai tahap checklist (`14_pengemasan_mulai_0_dari_4.png`, `15_pengemasan_2_dari_4.png`), lalu kolom **Nomor resi** (placeholder "Contoh: JNE-12345") dan tombol **Kirim barang** (`16_pengemasan_selesai_isi_resi.png`). Setelah itu muncul "Menunggu pembeli mengonfirmasi barang diterima" (`17_detail_pesanan_dikirim_resi_terisi.png`, `23_detail_pesanan_dikirim_menunggu_konfirmasi_pembeli.png`).
- Pesanan selesai menampilkan ulasan pembeli di sisi vendor (`22_detail_pesanan_selesai_ulasan_pembeli.png`) dan dana cair pada dasbor (`20_dasbor_vendor_dana_cair_dan_ditahan.png`).
- Kondisi "Dilaporkan bermasalah" dan "Selesai otomatis" belum memiliki label status sendiri; keduanya muncul sebagai teks pada panel Dana pesanan (`45_detail_pesanan_laporan_masalah_dana_ditahan.png`, `51_detail_pesanan_selesai_otomatis_belum_dirating.png`).

Tab Pesanan Saya:
- Semua.
- Belum Bayar.
- Dikemas.
- Dikirim.
- Selesai.

Informasi pesanan:
- Nomor pesanan.
- Vendor.
- Daftar barang dan varian.
- Total pembayaran.
- Lokasi asal dan tujuan.
- Estimasi tiba.
- Status dan riwayat progres.
- Nomor resi jika tersedia.
- Tombol Hubungi Vendor dan Butuh Bantuan.

Vendor dapat memperbarui status dan resi dari Dasbor Vendor. Mockup vendor memperlihatkan proses pengemasan bertahap menggunakan checklist (misalnya 0/4 hingga selesai), lalu vendor mengisi nomor resi sebelum pesanan ditandai Dikirim. Pembeli dapat melihat progres pengemasan, resi, dan aksi pelacakan. Pada detail pesanan, pembeli juga dapat melaporkan masalah ketika dana masih ditahan.

Kriteria penerimaan:
- Perubahan status memiliki waktu dan pelaku perubahan.
- Pembeli hanya dapat melihat pesanan miliknya.
- Vendor hanya dapat memperbarui pesanan yang menjadi tanggung jawabnya.
- Transisi status divalidasi oleh backend.

Status yang tampak pada rancangan utama adalah Belum Bayar, Dikemas, Dikirim, dan Selesai. Mockup juga memperlihatkan kondisi dana ditahan, pelaporan masalah, pesanan selesai otomatis setelah 7 hari, pencairan dana, dan pemberian rating. Status teknis untuk Menunggu Konfirmasi, Dilaporkan Bermasalah, dan Selesai Otomatis perlu ditetapkan agar alur tersebut dapat dicatat secara konsisten.

### 7.14 Notifikasi

**Prioritas: P1**

**Rujukan mockup:** `23_notifikasi_awal_akun_baru.png`, `35_notifikasi_penawaran_dari_vendor.png`, `36_notifikasi_tab_belum_dibaca.png`, `60_notifikasi_pembeli_lengkap.png`, `02_notifikasi_vendor_awal.png`, `31_notifikasi_vendor_lengkap.png`

**Penyelarasan mockup:**
- Tab **Semua | Belum dibaca (n)** dan tombol **Tandai semua dibaca**. Tiap item memiliki badge "Belum dibaca", judul, isi, waktu, dan tombol aksi.
- Tombol aksi yang terlihat: **Lengkapi profil** (`23_notifikasi_awal_akun_baru.png`), **Lihat pesanan** untuk pengajuan ditolak, **Bayar sekarang** untuk rincian biaya dari vendor (`35_notifikasi_penawaran_dari_vendor.png`), dan **Lihat pengajuan** pada notifikasi vendor (`02_notifikasi_vendor_awal.png`).
- Ikon lonceng menampilkan badge jumlah notifikasi belum dibaca.

Jenis notifikasi:
- Rincian biaya pesanan tersedia dari vendor.
- Pengajuan diterima/ditolak.
- Pembayaran berhasil/gagal.
- Pesanan mulai dikemas.
- Pesanan dikirim dan nomor resi diperbarui.
- Pesanan selesai.
- Informasi akun.

Fungsi:
- Daftar Semua dan Belum Dibaca.
- Penanda jumlah notifikasi belum dibaca.
- Tautan tindakan, misalnya Lihat Pesanan, Lihat Pembayaran, atau Buka Chat.

### 7.15 Profil dan pengaturan akun

**Prioritas: P1**

**Rujukan mockup:** `03_pengaturan_akun.png`, `04_profil_pembeli.png`, `61_profil_pembeli_akhir.png`, `33_profil_vendor.png`, `34_pengaturan_akun_vendor.png`

**Penyelarasan mockup:**
- **Profil pembeli:** avatar inisial, nama, `@username · Pembeli`, email; tombol **Edit profil** dan **Buka toko (jadi vendor)**; menu aktivitas Pesanan Saya, Barang tersimpan, Pengaturan akun, Pusat Bantuan / FAQ; tombol **Keluar** (`04_profil_pembeli.png`).
- **Pengaturan akun:** Nama profil, Username, Nomor telepon, Email, Alamat pengiriman, Password saat ini, Password baru, Konfirmasi password baru, tombol **Simpan perubahan** (`03_pengaturan_akun.png`). Akun vendor memakai halaman yang sama dengan kolom Alamat pengiriman yang masih kosong (`34_pengaturan_akun_vendor.png`).
- **Profil vendor:** menu Pesanan toko, Katalog barang, Pengajuan masuk, Pengaturan akun, Pusat Bantuan / FAQ, tombol **Edit profil toko** dan **Beralih ke mode belanja** (`33_profil_vendor.png`).

Pembeli dapat mengelola:
- Nama profil.
- Username.
- Nomor telepon.
- Email.
- Alamat pengiriman.
- Password saat ini, password baru, dan konfirmasi password.

Kriteria penerimaan:
- Perubahan data divalidasi.
- Perubahan password memerlukan verifikasi password saat ini.
- Password baru minimal 8 karakter.
- Data pribadi tidak ditampilkan kepada pengguna yang tidak berhak.

### 7.16 Dasbor vendor

**Prioritas: P0**

**Rujukan mockup:** `13_daftar_vendor_langkah1_data_pemilik.png` s.d. `17_daftar_vendor_berhasil_toko_aktif.png`, `01_dasbor_vendor_pengajuan_masuk.png`, `11_dasbor_vendor_pesanan_perlu_dikemas.png`, `20_dasbor_vendor_dana_cair_dan_ditahan.png`, `25_katalog_barang.png` s.d. `30_edit_profil_toko.png`, `33_profil_vendor.png`, `38_dasbor_vendor_toko_baru.png` s.d. `40_profil_vendor_toko_baru_beralih_mode.png`

**Penyelarasan mockup:**
- **Pendaftaran vendor 4 langkah** dengan stepper: (1) Akun: Nama lengkap, Username, Email, Nomor telepon, Tanggal lahir, Password, Ulangi password (`13_daftar_vendor_langkah1_data_pemilik.png`); (2) Toko: Nama toko, Negara domisili, Kota, Jenis barang yang dijual (chip), Deskripsi singkat, Estimasi pengiriman, Logo toko (ikon atau unggah foto, pilihan warna), disertai **pratinjau kartu toko** (`14_daftar_vendor_langkah2_profil_toko_dengan_pratinjau.png`); (3) Barang pertama: Nama barang, Harga barang, Harga jasa, Kategori, Deskripsi, Foto barang, tombol **+ Tambah barang ini** dan daftar barang yang sudah ditambahkan (`15_daftar_vendor_langkah3_barang_pertama.png`); (4) Aktifkan: ringkasan Pemilik, Toko, Barang dengan tombol **Ubah**, dua checkbox (WNI berusia 17+ berdomisili di negara terkait; setuju Syarat Penggunaan dan Kebijakan Privasi), tombol **Aktifkan toko saya** (`16_daftar_vendor_langkah4_tinjau_dan_aktifkan.png`).
- Layar sukses "<Nama toko> resmi bergabung!" dengan tombol **Lihat di halaman belanja** dan **Buka dasbor vendor** (`17_daftar_vendor_berhasil_toko_aktif.png`). Tidak ada langkah verifikasi dokumen identitas di mockup.
- **Dasbor vendor:** empat kartu angka **Pengajuan baru, Pesanan dikemas, Dana sudah cair, Dana ditahan** (menggantikan "Pendapatan bulan ini" pada rancangan awal); bagian **Pengajuan terbaru** dan **Pesanan berjalan**; tombol Lihat profil toko, Edit profil toko, + Upload barang, Buka semua pesan, Keluar (`01_dasbor_vendor_pengajuan_masuk.png`, `11_dasbor_vendor_pesanan_perlu_dikemas.png`, `20_dasbor_vendor_dana_cair_dan_ditahan.png`). Toko baru menampilkan angka 0 dan empty state (`38_dasbor_vendor_toko_baru.png`).
- **Katalog barang:** daftar barang dengan checkbox **Stok** (tersedia/habis), tombol Ubah dan Hapus; form **Tambah barang** (Nama barang, Harga, Harga jasa, Kategori, Deskripsi, Foto barang opsional, "Negara asal" terisi otomatis dari toko) dengan tombol **Tambah ke katalog**; mode ubah memakai **Simpan barang** dan **Batal** (`25_katalog_barang.png` s.d. `28_katalog_ubah_barang.png`, `39_katalog_toko_baru_barang_dari_pendaftaran.png`). Stok di mockup adalah penanda ketersediaan, bukan jumlah.
- **Edit profil toko:** Nama toko, Kota dan negara, Jenis barang (chip), Deskripsi toko, Estimasi pengiriman, Logo toko, tombol **Simpan perubahan** (`30_edit_profil_toko.png`).

Komponen:
- Ringkasan toko dan lokasi.
- Rating dan status toko.
- Jumlah pengajuan baru.
- Jumlah pesanan yang sedang dikemas/berjalan.
- Pendapatan bulan ini.
- Daftar pengajuan terbaru.
- Aksi Terima dan Tolak pengajuan.
- Form konfirmasi rincian biaya pada pengajuan yang diterima.
- Daftar pesanan berjalan.
- Checklist tahapan pengemasan.
- Aksi Update Status/Resi.
- Katalog dan jenis barang.
- Kelola katalog.
- Edit profil toko.
- Akses chat.

Kriteria penerimaan:
- Angka ringkasan dihitung dari data transaksi yang relevan.
- Vendor hanya melihat data tokonya sendiri.
- Aksi Terima/Tolak dan update status dicatat dalam riwayat aktivitas.

### 7.17 Pusat Bantuan dan JusTalk

**Prioritas: P1 untuk FAQ; P2 untuk chatbot AI**

**Rujukan mockup:** `07_pusat_bantuan_faq_publik.png`, `57_pusat_bantuan_pembeli_login.png` s.d. `59_layanan_pelanggan_asisten_ai_percakapan.png`, `35_pusat_bantuan_vendor.png`, `36_layanan_pelanggan_asisten_ai_vendor.png`

**Penyelarasan mockup:**
- **FAQ** berbentuk akordeon. Pembeli dan publik: Bagaimana cara memesan? Bagaimana biaya dihitung? Kapan pesanan tiba? Barang tidak sesuai atau terlambat? (`07_pusat_bantuan_faq_publik.png`, `57_pusat_bantuan_pembeli_login.png`). Vendor: Bagaimana cara menerima pengajuan? Bagaimana mengemas dan mengirim? Kapan pendapatan cair? Bagaimana mengatur stok? (`35_pusat_bantuan_vendor.png`). Pertanyaan "Siapa yang dapat menjadi vendor?" dari wireframe awal tidak tampak.
- Tombol di bawah FAQ: **Chat AI Layanan Pelanggan** (pembeli, vendor) atau **Masuk untuk chat dengan Asisten AI** (publik).
- Halaman **Layanan Pelanggan** menampilkan Asisten AI dengan sapaan bernama pengguna dan tombol jawaban cepat (pembeli: Status pesanan saya, Cara membayar, Biaya impor?; vendor: Cara mengirim pesanan, Kapan pendapatan cair?, Cara atur stok) (`58_layanan_pelanggan_asisten_ai_awal.png`, `59_layanan_pelanggan_asisten_ai_percakapan.png`, `36_layanan_pelanggan_asisten_ai_vendor.png`).
- Asisten AI di mockup menjawab dengan data pesanan pengguna (misalnya status pesanan `#JT-011`). Cara kerjanya (aturan atau model AI) belum ditetapkan. Batasan pada paragraf berikut tetap berlaku.
- Nama di mockup adalah **Asisten AI JusTips**; PRD memakai nama **JusTalk**. Nama perlu diseragamkan.

FAQ pada wireframe mencakup:
- Bagaimana cara memesan?
- Bagaimana biaya dihitung?
- Kapan pesanan tiba?
- Apa yang dilakukan jika barang tidak sesuai atau terlambat?
- Siapa yang dapat menjadi vendor?

JusTalk direncanakan sebagai chatbot layanan pelanggan 24/7 yang menjawab pertanyaan umum dan mengarahkan pengguna ke menu bantuan. Untuk MVP, chatbot dapat dimulai sebagai FAQ berbasis aturan/daftar jawaban. Integrasi model AI generatif merupakan pengembangan lanjutan dan harus memiliki batasan: tidak mengubah status pesanan, dan tidak memberikan informasi transaksi yang tidak dapat diverifikasi.

---

## 8. Alur Bisnis Utama

### 8.1 Alur pembelian produk katalog

1. Pembeli mencari atau menjelajahi produk.
2. Pembeli memilih produk, varian, dan jumlah.
3. Pembeli mengajukan pembelian atau memasukkan produk ke keranjang.
4. Sistem membuat pengajuan untuk vendor terkait.
5. Vendor melihat pengajuan melalui Dasbor Vendor.
6. Vendor menerima atau menolak pengajuan.
7. Jika diterima, vendor mengisi/mengonfirmasi rincian biaya yang diperlukan, termasuk ongkir dan biaya impor bila ada.
8. Pembeli menerima notifikasi bahwa pengajuan telah dikonfirmasi dan rincian pembayaran tersedia.
9. Pembeli memeriksa rincian biaya serta alamat penerima, kemudian membayar melalui QRIS.
10. Backend memverifikasi pembayaran melalui callback/webhook resmi Payment Gateway.
11. Setelah pembayaran terverifikasi, pesanan masuk ke proses pemenuhan dan dana ditahan sesuai mekanisme layanan pembayaran yang digunakan.
12. Vendor memproses pengemasan. Mockup memperlihatkan tahapan checklist pengemasan dan pengisian resi.
13. Vendor memperbarui status menjadi Dikirim dan mengisi nomor resi.
14. Pembeli memantau perjalanan pesanan, dapat melaporkan masalah, dan mengonfirmasi penerimaan bila diperlukan.
15. Jika tidak ada laporan masalah/konfirmasi, pesanan diselesaikan otomatis 7 hari setelah barang dikirim (`49_detail_pesanan_dana_ditahan_cair_otomatis_7_hari.png`).
16. Setelah pesanan selesai, dana diproses untuk pencairan kepada vendor dan pembeli dapat memberikan rating/ulasan.

**Pemetaan langkah ke layar mockup:**

| Langkah | Layar rujukan |
|---|---|
| 1–2 Cari dan pilih produk | `18_hasil_pencarian_tas.png`, `19_pencarian_filter_negara_jepang_harga_terendah.png`, `16_detail_produk.png`, `17_detail_produk_jumlah_2_warna_hitam.png` |
| 3–4 Ajukan atau masukkan keranjang | `27_keranjang_banyak_vendor.png`, `24_pesanan_saya_pengajuan_menunggu_vendor.png` |
| 5–6 Vendor menerima atau menolak | `01_dasbor_vendor_pengajuan_masuk.png`, `03_pengajuan_masuk_daftar.png`, `05_pengajuan_masuk_setelah_diterima_dan_ditolak.png` |
| 7–8 Rincian biaya dan notifikasi | `04_pengajuan_isi_ongkir_dan_biaya_impor.png`, `35_notifikasi_penawaran_dari_vendor.png` |
| 9 Cek rincian, alamat, bayar QRIS | `39_detail_pesanan_belum_bayar.png`, `40_pembayaran_penawaran_vendor_ongkir_dan_impor.png`, `29_pembayaran_ubah_alamat.png`, `30_qris_kode_qr_dinamis.png`, `31_qris_kode_kedaluwarsa.png`, `41_qris_bayar_pesanan_vendor.png` |
| 10–11 Verifikasi pembayaran dan dana ditahan | `32_detail_pesanan_setelah_bayar_dikemas.png`, `42_detail_pesanan_dibayar_dana_ditahan.png` (layar hanya menampilkan hasil; webhook tidak tampak di UI) |
| 12–13 Pengemasan dan resi | `13_detail_pesanan_perlu_dikemas_dana_ditahan.png` s.d. `17_detail_pesanan_dikirim_resi_terisi.png`, `24_detail_pesanan_dikemas_2_dari_4.png` |
| 14 Pantau, laporkan masalah, konfirmasi | `43_pesanan_saya_tab_dikirim.png`, `44_detail_pesanan_dikirim_lacak_resi.png`, `45_detail_pesanan_laporan_masalah_dana_ditahan.png` |
| 15–16 Selesai, pencairan, rating | `49_detail_pesanan_dana_ditahan_cair_otomatis_7_hari.png` s.d. `52_pesanan_saya_tab_selesai.png`, `21_pesanan_toko_tab_selesai_dana_cair.png`, `22_detail_pesanan_selesai_ulasan_pembeli.png`, `46_modal_rating_barang.png` s.d. `48_detail_pesanan_selesai_dengan_rating.png` |

### 8.2 Aturan pengelompokan keranjang

**Rujukan mockup:** `27_keranjang_banyak_vendor.png`

Item dalam keranjang dikelompokkan berdasarkan vendor. Jika keranjang berisi barang dari tiga vendor, sistem membuat tiga pengajuan terpisah. Masing-masing vendor mengonfirmasi rincian biaya dan memproses pesanan sendiri. Sistem tidak boleh menggabungkan item lintas vendor menjadi satu pengajuan vendor.

---

## 9. Kebutuhan Non-Fungsional

| Area | Persyaratan |
|---|---|
| Keamanan | Password di-hash; validasi input; proteksi CSRF; query database terparameterisasi; pembatasan akses berbasis peran |
| Privasi | Data alamat dan kontak hanya dapat diakses oleh pihak yang berwenang sesuai kebutuhan transaksi |
| Kinerja | Halaman utama dan daftar produk dioptimalkan dengan pagination dan query database yang efisien |
| Responsivitas | Antarmuka mendukung desktop, tablet, dan mobile |
| Ketersediaan data | Backup database SQLite secara berkala dan prosedur pemulihan |
| Konsistensi transaksi | Perubahan pengajuan, pembayaran, dan status pesanan menggunakan transaksi database |
| Auditabilitas | Perubahan status, rincian biaya, dan pembayaran memiliki timestamp serta identitas pelaku |
| Aksesibilitas | Label form jelas, navigasi keyboard, kontras memadai, dan pesan error mudah dipahami |
| Maintainability | Kode Flask dipisah ke dalam modul/Blueprint dan logika bisnis tidak dicampur seluruhnya dengan template |
| Skalabilitas | Struktur aplikasi memungkinkan migrasi dari SQLite ke database server seperti PostgreSQL jika beban dan kebutuhan konkurensi meningkat |

SQLite cocok untuk prototipe, tugas akademik, dan MVP dengan trafik serta pola penulisan data terbatas. Untuk layanan marketplace produksi dengan banyak transaksi bersamaan, database server seperti PostgreSQL lebih layak dipertimbangkan. Pilihan ini tidak mengubah kebutuhan awal bahwa implementasi tahap ini menggunakan SQLite.

---

## 10. Teknologi dan Tools yang Digunakan

Bagian ini menjelaskan teknologi yang direncanakan untuk membangun JusTips beserta fungsi masing-masing dalam produk. Penjelasan dibuat pada tingkat kebutuhan dan peran teknologi, bukan berupa source code atau petunjuk pemrograman.

### 10.1 Python

**Peran:** bahasa pemrograman utama untuk sisi backend atau server.

Python akan digunakan untuk menjalankan logika utama JusTips, seperti:
- Memproses registrasi, login, dan pengelolaan akun.
- Memvalidasi data pengguna, produk, dan pengajuan.
- Mengelola proses pembelian serta permintaan titipan.
- Menghitung rincian biaya dan total rincian biaya.
- Mengatur perubahan status pesanan.
- Mengelola komunikasi data antara aplikasi dan database.
- Mendukung integrasi layanan pembayaran serta notifikasi.

Python dipilih karena sintaksnya relatif mudah dipahami, memiliki ekosistem pustaka yang luas, dan dapat digunakan bersama Flask serta SQLite.

### 10.2 Flask

**Peran:** framework web berbasis Python yang menjadi penghubung antara tampilan aplikasi, proses bisnis, dan database.

Flask akan menangani:
- **Pengelolaan halaman dan navigasi:** memastikan pengguna dapat membuka halaman sesuai kebutuhan dan hak aksesnya.
- **Autentikasi:** mengelola proses masuk, keluar, dan sesi pengguna.
- **Pengelolaan peran:** membedakan hak akses Pembeli, Vendor, dan Administrator.
- **Pemrosesan formulir:** menerima serta memvalidasi data registrasi, produk, pengajuan, alamat, dan rincian biaya.
- **Logika transaksi:** mengatur alur pengajuan, konfirmasi rincian biaya, pembayaran, dan pesanan.
- **Pengelolaan respons:** menyampaikan informasi, pesan keberhasilan, dan pesan kesalahan kepada antarmuka.
- **Pengorganisasian aplikasi:** memisahkan kelompok fungsi seperti akun, marketplace, vendor, pesanan, pembayaran, chat, dan bantuan agar aplikasi mudah dirawat.

Flask dipilih karena ringan, fleksibel, dan sesuai untuk aplikasi web skala prototipe maupun MVP.

### 10.3 SQLite

**Peran:** sistem database relasional untuk menyimpan seluruh data utama JusTips.

SQLite direncanakan menyimpan:
- Data akun dan profil pembeli/vendor.
- Data produk, kategori, harga, stok, dan varian.
- Data favorit dan keranjang.
- Data pengajuan pembelian dan titipan.
- Data rincian biaya dan pesanan.
- Data pembayaran serta riwayat status.
- Data percakapan, pesan, notifikasi, dan ulasan.

SQLite dipilih karena ringan, tidak membutuhkan server database terpisah, mendukung relasi antardata, dan mudah digunakan dalam pengembangan lokal. SQLite sesuai untuk prototipe dan MVP dengan kebutuhan transaksi terbatas. Jika jumlah pengguna dan transaksi meningkat secara signifikan, tim dapat mengevaluasi database server seperti PostgreSQL pada tahap pengembangan berikutnya.

### 10.4 SQL

**Peran:** bahasa pengelolaan data yang digunakan oleh SQLite.

SQL memungkinkan aplikasi menyimpan, membaca, memperbarui, dan menghapus data. Dalam JusTips, pengelolaan tersebut diperlukan untuk menampilkan katalog, mencari vendor, memperbarui stok, menyimpan pengajuan, mencatat pembayaran, dan menampilkan riwayat pesanan. Penggunaan SQL merupakan bagian dari pengelolaan database dan tidak perlu ditampilkan sebagai potongan kode di dalam PRD.

### 10.5 Flask-SQLAlchemy

**Peran:** alat bantu penghubung antara aplikasi Python/Flask dengan database melalui pendekatan ORM (Object Relational Mapper).

Flask-SQLAlchemy membantu pengelolaan data aplikasi melalui representasi objek, sehingga hubungan data seperti pengguna dengan profil, vendor dengan produk, pembeli dengan pesanan, serta percakapan dengan pesan dapat dikelola secara lebih terstruktur. Penggunaannya direkomendasikan agar pengelolaan database lebih konsisten. Alternatifnya, tim dapat menggunakan pustaka SQLite bawaan Python; tim sebaiknya memilih satu pendekatan utama agar pengelolaan data tetap seragam.

### 10.6 Werkzeug Security

**Peran:** komponen keamanan dalam ekosistem Flask yang membantu pengelolaan password.

Teknologi ini digunakan untuk mengubah password menjadi bentuk hash sebelum disimpan dan memeriksa kecocokan password ketika pengguna login. Dengan demikian, password asli tidak disimpan sebagai teks biasa di database.

### 10.7 Flask-WTF / WTForms

**Peran:** alat bantu pengelolaan dan validasi formulir.

Teknologi ini dapat digunakan untuk membantu memeriksa kelengkapan dan format data pada formulir pendaftaran, login, produk, pengajuan, serta rincian biaya. Flask-WTF juga mendukung perlindungan CSRF pada formulir yang mengubah data.

### 10.8 Flask-Migrate

**Peran:** alat bantu pengelolaan perubahan struktur database.

Jika di kemudian hari JusTips membutuhkan data atau fitur baru, misalnya tambahan informasi produk atau status pesanan, perubahan struktur database dapat dikelola secara bertahap dan tercatat. Penggunaan alat ini membantu menjaga konsistensi database selama pengembangan.

### 10.9 HTML

**Peran:** membentuk struktur dan konten halaman website.

HTML digunakan untuk menyusun header, navigasi, kartu produk, formulir, detail produk, keranjang, halaman pesanan, chat, dan dasbor vendor. File HTML JusTips yang diberikan menjadi referensi prototipe tampilan dan struktur halaman.

### 10.10 CSS

**Peran:** mengatur tampilan visual website.

CSS digunakan untuk mengatur warna, tipografi, jarak, ukuran, tombol, kartu, formulir, tata letak, serta responsivitas halaman. Prototipe JusTips menjadi acuan visual untuk mempertahankan identitas tampilan saat antarmuka diintegrasikan dengan backend.

### 10.11 JavaScript

**Peran:** memberikan interaksi pada halaman yang dibuka melalui browser.

JavaScript mendukung interaksi seperti penggunaan tab, perubahan jumlah barang, pembaruan tampilan keranjang, notifikasi singkat, navigasi, dan komunikasi data dengan backend. Validasi yang dilakukan di browser hanya membantu kenyamanan pengguna; pemeriksaan akhir tetap harus dilakukan oleh backend.

### 10.12 Jinja2

**Peran:** template engine yang digunakan Flask untuk menampilkan halaman dengan data dinamis.

Jinja2 memungkinkan halaman menampilkan nama pengguna, daftar produk, informasi vendor, status pesanan, dan menu yang sesuai dengan peran pengguna. Dengan demikian, halaman tidak hanya berupa tampilan statis, tetapi dapat menyesuaikan isi berdasarkan data yang tersimpan.

### 10.13 QRIS dengan Sistem Gateway
**Peran:** layanan pembayaran eksternal yang direncanakan untuk memproses pembayaran pesanan melalui QRIS serta mendukung mekanisme penahanan dan pencairan dana kepada vendor.

QRIS digunakan sebagai metode pembayaran setelah vendor menyetujui pengajuan dari pembeli. Sistem akan membuat transaksi melalui Payment Gateway dan menampilkan kode QRIS yang dapat dipindai oleh pembeli untuk menyelesaikan pembayaran.

Setelah pembayaran berhasil diverifikasi melalui mekanisme resmi Payment Gateway, dana akan ditahan sementara dan belum langsung diteruskan kepada vendor. Dana baru dapat diproses untuk dicairkan kepada vendor setelah pembeli mengonfirmasi bahwa barang telah diterima, atau otomatis 7 hari setelah barang dikirim jika tidak ada laporan masalah (`49_detail_pesanan_dana_ditahan_cair_otomatis_7_hari.png`).

Sistem perlu memastikan bahwa status pembayaran dan pencairan dana diperbarui berdasarkan hasil verifikasi dari Payment Gateway, bukan hanya berdasarkan redirect browser. Riwayat pembayaran, penahanan dana, konfirmasi penerimaan barang, dan pencairan dana juga perlu tercatat agar transaksi dapat dipantau oleh pembeli maupun vendor.

Catatan: Selama pengembangan, pengujian pembayaran sebaiknya menggunakan lingkungan sandbox atau mode pengujian yang disediakan oleh Payment Gateway. Ketersediaan fitur penahanan dana dan pencairan kepada vendor perlu dipastikan sebelum menentukan penyedia layanan.

### 10.14 Session dan Cookie

**Peran:** membantu menjaga sesi pengguna ketika berpindah halaman.

Komponen ini mendukung pengalaman login sehingga pengguna tidak perlu masuk kembali pada setiap halaman. Pengelolaannya harus memperhatikan keamanan, termasuk penggunaan secret key yang kuat dan pengaturan cookie yang sesuai.

### 10.15 Git dan GitHub

**Peran:** alat pendukung untuk pengelolaan versi dan kolaborasi tim.

Git membantu mencatat perubahan dokumen maupun aplikasi. GitHub dapat digunakan sebagai tempat kerja bersama, pembagian tugas, peninjauan perubahan, dan penyimpanan repository. Data pribadi, file database berisi data pengguna, serta kredensial rahasia tidak boleh dibagikan ke repository publik.

### 10.16 Visual Studio Code

**Peran:** editor yang dapat digunakan untuk menulis dan mengelola berkas proyek.

Visual Studio Code mendukung pekerjaan dengan Python, Flask, HTML, CSS, JavaScript, dan Markdown. Ekstensi pendukung dapat membantu penulisan kode, pemeriksaan kesalahan, pengelolaan database, dan kolaborasi. Visual Studio Code merupakan alat pengembangan, bukan bagian dari fitur yang digunakan langsung oleh pengguna JusTips.

---

## 11. Gambaran Arsitektur Sistem

JusTips direncanakan menggunakan arsitektur web dengan pembagian peran sebagai berikut:

1. **Antarmuka pengguna:** halaman website yang dibangun menggunakan HTML, CSS, dan JavaScript. Bagian ini menjadi tempat pembeli dan vendor berinteraksi dengan fitur JusTips.
2. **Backend aplikasi:** Python dengan Flask memproses permintaan pengguna, menjalankan aturan bisnis, memvalidasi data, mengatur hak akses, serta menghubungkan antarmuka dengan database.
3. **Pengelolaan data:** SQLite menyimpan informasi akun, katalog, pengajuan, rincian biaya, pesanan, pembayaran, chat, dan notifikasi.
4. **Template halaman:** Jinja2 membantu menampilkan informasi dari backend ke halaman website secara dinamis.
5. **Layanan eksternal:** QRIS digunakan untuk mendukung proses pembayaran setelah vendor mengonfirmasi pengajuan dan rincian biaya tersedia.

Dengan pembagian tersebut, antarmuka bertanggung jawab pada penyajian informasi dan interaksi, Flask mengelola proses aplikasi, sedangkan SQLite menyimpan data agar dapat digunakan kembali ketika pengguna mengakses aplikasi.

### 11.1 Hubungan teknologi dengan kebutuhan produk

| Kebutuhan JusTips | Teknologi yang berperan |
|---|---|
| Menampilkan halaman dan komponen antarmuka | HTML, CSS, JavaScript, Jinja2 |
| Registrasi, login, dan hak akses | Python, Flask, Werkzeug Security, Session/Cookie |
| Menampilkan dan mencari produk/vendor | Flask, SQLite, SQL, HTML/CSS |
| Mengelola keranjang dan pengajuan | Python, Flask, SQLite |
| Mengelola rincian biaya dan pesanan | Python, Flask, SQLite |
| Menyimpan chat dan notifikasi | Python, Flask, SQLite |
| Memproses pembayaran | Flask dan QRIS dengan Gateway |
| Menjaga keamanan dan konsistensi data | Flask, Werkzeug, Flask-WTF, SQLite |
| Kolaborasi pengembangan | Git, GitHub, Visual Studio Code |

---

## 12. Gambaran Pengelolaan Database

Database JusTips menggunakan SQLite dan dirancang untuk menyimpan data yang saling berhubungan. Tabel-tabel berikut merupakan gambaran konseptual kebutuhan penyimpanan data, bukan instruksi SQL atau kode implementasi.

### 12.1 Kelompok data utama

| Kelompok data | Informasi yang disimpan | Tujuan dalam aplikasi |
|---|---|---|
| Akun pengguna | Nama, username, email, nomor telepon, tanggal lahir, password yang telah di-hash, dan peran pengguna | Mengelola akun Pembeli dan Vendor |
| Profil pembeli | Alamat pengiriman dan informasi wilayah | Mendukung tujuan pengiriman pesanan |
| Profil vendor | Nama toko, negara, kota, deskripsi, dan status toko | Menampilkan identitas serta informasi vendor |
| Kategori | Nama dan kelompok kategori produk | Mengelompokkan produk agar mudah dijelajahi |
| Produk | Nama, deskripsi, harga barang, biaya jasa, stok, dan status ketersediaan | Menampilkan katalog produk |
| Varian produk | Ukuran, warna, atau pilihan produk lainnya | Menyimpan pilihan yang dapat dipilih pembeli |
| Favorit | Hubungan antara akun pembeli dan produk tersimpan | Menampilkan barang yang disukai pembeli |
| Keranjang | Produk, varian, jumlah, dan pemilik keranjang | Menyimpan barang yang akan diajukan |
| Pengajuan | Pembeli, vendor tujuan, jenis pengajuan, status, anggaran, dan catatan | Mencatat permintaan pembelian atau titipan |
| Rincian pengajuan | Produk, varian, jumlah, dan informasi harga saat pengajuan | Menyimpan detail barang yang diminta |
| Rincian biaya | Harga barang, biaya jasa, ongkir, biaya impor, biaya tambahan, total, dan estimasi tiba | Menyajikan rincian biaya dari vendor |
| Pesanan | Nomor pesanan, pembeli, vendor, rincian biaya pesanan yang dikonfirmasi, dan status | Mencatat transaksi yang berjalan |
| Pembayaran | Penyedia pembayaran, referensi transaksi, jumlah, mata uang, dan status | Mencatat hasil pembayaran |
| Riwayat status | Status pesanan, waktu perubahan, dan pihak yang melakukan perubahan | Memungkinkan pembeli memantau progres pesanan |
| Percakapan dan pesan | Pihak yang terlibat, isi pesan, waktu, dan status dibaca | Mendukung komunikasi pembeli dan vendor |
| Notifikasi | Penerima, judul, isi, tujuan, dan status dibaca | Menyampaikan informasi terkait aktivitas akun dan pesanan |
| Ulasan | Pesanan, pembeli, vendor, rating, dan komentar | Menampilkan reputasi vendor |
| Kategori layanan vendor | Jenis barang yang dapat ditangani oleh vendor | Menjelaskan cakupan layanan setiap vendor |

### 12.2 Hubungan antar data

- Satu akun pengguna memiliki peran sebagai pembeli atau vendor dan terhubung dengan profil sesuai perannya.
- Satu vendor dapat memiliki banyak produk.
- Satu kategori dapat digunakan oleh banyak produk.
- Satu pembeli dapat menyimpan banyak produk favorit dan memiliki banyak item keranjang.
- Satu pengajuan dimiliki oleh satu pembeli dan ditujukan kepada satu vendor.
- Satu pengajuan dapat berisi beberapa rincian barang dan satu rangkaian rincian biaya yang dikonfirmasi vendor.
- Pengajuan yang dikonfirmasi vendor beserta rincian biayanya menjadi dasar pembuatan pesanan.
- Satu pesanan memiliki informasi pembayaran dan riwayat perubahan status.
- Satu percakapan dapat berisi banyak pesan.
- Satu pengguna dapat menerima banyak notifikasi.

### 12.3 Ketentuan pengelolaan data

- Setiap data utama harus memiliki identitas unik.
- Hubungan antardata harus dijaga agar tidak menghasilkan data yang saling bertentangan.
- Email dan username harus unik untuk setiap akun.
- Produk favorit yang sama tidak boleh tercatat berulang untuk pembeli yang sama.
- Harga, biaya, dan jumlah barang tidak boleh bernilai negatif.
- Perubahan harga katalog tidak boleh mengubah rincian transaksi yang sudah diajukan sebelumnya.
- Perubahan status pengajuan, pembayaran, dan pesanan harus tercatat.
- Data pribadi hanya dapat diakses oleh pihak yang berwenang.
- Database perlu dicadangkan secara berkala agar data dapat dipulihkan jika terjadi masalah.

## 13. Aturan Bisnis dan Perhitungan

### 13.1 Perhitungan estimasi biaya

Rancangan menampilkan komponen:
- Harga barang.
- Harga jasa.
- Estimasi ongkos kirim.
- Biaya impor jika dikenakan.
- Biaya tambahan lain jika disepakati.

Rumus konseptual:

Estimasi total merupakan penjumlahan harga barang, biaya jasa, estimasi ongkir, biaya impor, dan biaya lain yang disepakati.

Jika kuantitas lebih dari satu:

Subtotal barang merupakan harga satuan dikalikan jumlah barang.

Subtotal jasa merupakan biaya jasa per barang dikalikan jumlah barang.

Total final harus berasal dari rincian biaya vendor yang disetujui, bukan sekadar estimasi di keranjang.

### 13.2 Status pengajuan

Status yang disarankan, dipetakan ke label di mockup:

| Status | Label mockup | Rujukan |
|---|---|---|
| pending | Menunggu keputusan vendor | `24_pesanan_saya_pengajuan_menunggu_vendor.png`, `01_dasbor_vendor_pengajuan_masuk.png` |
| confirmed | Penawaran dikonfirmasi (disarankan diganti "Rincian biaya dikonfirmasi") | `28_pembayaran_checkout_barang_vendor_langsung.png`, `39_detail_pesanan_belum_bayar.png` |
| rejected | Ditolak | `37_pesanan_saya_semua_ada_belum_bayar_dan_ditolak.png` |

Catatan: di mockup, vendor menerima pengajuan dan mengirim rincian biaya dalam satu aksi (`04_pengajuan_isi_ongkir_dan_biaya_impor.png`), sehingga status `accepted` yang terpisah dari `confirmed` tidak tampak. Status ini hanya dipakai jika tim memisahkan langkah terima dan isi rincian biaya. Disarankan menambah status `expired` untuk pengajuan yang tidak direspons (lihat bagian 18).

### 13.3 Status pembayaran

Status yang disarankan:
- unpaid
- pending
- paid
- failed

### 13.4 Status pesanan

Status utama mengikuti rancangan:
- unpaid — Belum Bayar.
- packed — Dikemas.
- shipped — Dikirim.
- completed — Selesai.

Status tambahan seperti cancelled, on_hold, atau disputed memerlukan aturan bisnis dan persetujuan tim.

Pemetaan ke tampilan mockup:

| Status internal | Label pembeli | Tampilan vendor | Rujukan |
|---|---|---|---|
| unpaid | Belum bayar | Tab Belum bayar | `38_pesanan_saya_tab_belum_bayar.png`, `07_pesanan_toko_tab_belum_bayar.png` |
| packed (belum mulai dikemas) | Dikemas | Tab **Perlu dikemas**; chip "Dana ditahan · siap dikemas" | `12_pesanan_toko_tab_perlu_dikemas.png`, `01_dasbor_vendor_pengajuan_masuk.png` |
| packed (sedang dikemas) | Dikemas | Tab Dikemas; "Pengemasan 2/4" | `15_pengemasan_2_dari_4.png`, `20_dasbor_vendor_dana_cair_dan_ditahan.png` |
| shipped | Dikirim | Tab Dikirim; "Menunggu pembeli mengonfirmasi" | `43_pesanan_saya_tab_dikirim.png`, `19_pesanan_toko_tab_dikirim.png`, `23_detail_pesanan_dikirim_menunggu_konfirmasi_pembeli.png` |
| completed | Selesai | Tab Selesai; dana cair | `52_pesanan_saya_tab_selesai.png`, `21_pesanan_toko_tab_selesai_dana_cair.png` |

Perbedaan penting: vendor memiliki tab **Perlu dikemas** yang tidak ada di sisi pembeli, dan tahap pengemasan memiliki sub-progress 0/4 sampai 4/4. Laporan masalah tidak mengubah label status pesanan (tetap Dikirim), hanya menunda pencairan dana (`45_detail_pesanan_laporan_masalah_dana_ditahan.png`).

### 13.5 Ketentuan penting

- Vendor tidak boleh mengubah harga rincian biaya yang sudah dikonfirmasi tanpa persetujuan pembeli.
- Pembeli tidak boleh membayar pengajuan yang belum memiliki rincian biaya sah.
- Vendor hanya dapat memperbarui pesanan yang menjadi tanggung jawabnya.
- Pembeli hanya dapat melihat pesanan dan percakapannya sendiri.
- Rating hanya dapat diberikan setelah pesanan selesai; mockup menampilkan modal rating setelah penyelesaian/pencairan dana.
- Setiap perubahan penting harus disimpan di riwayat.

---

## 14. Keamanan dan Privasi

1. Hash password menggunakan algoritma yang sesuai melalui Werkzeug.
2. Gunakan HTTPS pada lingkungan produksi.
3. Aktifkan proteksi CSRF pada form yang mengubah data.
4. Validasi semua input di backend.
5. Gunakan parameter binding/ORM untuk mencegah SQL injection.
6. Terapkan otorisasi berbasis role dan kepemilikan data.
7. Simpan secret key dan kredensial QRIS pada environment variable.
8. Jangan mencatat password, token pembayaran, atau data sensitif ke log.
9. Batasi akses ke alamat pembeli dan informasi kontak.
10. Sediakan prosedur backup dan pemulihan database.
11. Terapkan rate limiting pada login dan fitur sensitif sebagai penguatan keamanan.
12. Tentukan masa retensi data dan prosedur penghapusan akun sesuai kebijakan privasi.

## 15. Validasi dan Penanganan Error

| Kondisi | Respons sistem yang diharapkan |
|---|---|
| Usia di bawah 17 tahun | Pendaftaran ditolak dan alasan ditampilkan, misalnya "Pendaftaran ditolak: usia minimal 17 tahun." (`06_daftar_error_usia_kurang_17.png`) |
| Email/username sudah digunakan | Tampilkan pesan validasi |
| Password salah | Login ditolak tanpa membocorkan detail akun |
| Produk tidak tersedia | Pengajuan/checkout dihentikan dan pengguna diberi informasi |
| Jumlah melebihi stok | Minta pengguna mengubah jumlah |
| Vendor menolak pengajuan | Status berubah dan notifikasi dikirim |
| Rincian Biaya kedaluwarsa | Pembayaran tidak dapat dilanjutkan |
| Pembayaran gagal | Status tetap gagal/belum dibayar dan pengguna diberi opsi mencoba kembali |
| Kode QRIS kedaluwarsa (10 menit) | Tampilkan "Kode QR kedaluwarsa" dan tombol Buat kode QR baru (`31_qris_kode_kedaluwarsa.png`) |
| Webhook pembayaran duplikat | Tidak membuat pembayaran atau pesanan ganda |
| Pengguna membuka data milik orang lain | Akses ditolak |
| Database/service error | Tampilkan pesan umum dan catat detail teknis di log |

---

## 16. Rencana Pengujian

### 16.1 Pengujian fungsional

- Registrasi pembeli dan vendor.
- Validasi usia 17+.
- Login, logout, dan lupa password.
- Pencarian produk/vendor dan filter.
- Simpan/hapus favorit.
- Tambah, ubah jumlah, dan hapus keranjang.
- Pengelompokan item berdasarkan vendor.
- Pengajuan pembelian.
- Vendor menerima/menolak pengajuan.
- Vendor mengonfirmasi rincian biaya pada pengajuan.
- Pembeli memeriksa rincian biaya dan melanjutkan pembayaran.
- Pembayaran melalui QRIS dengan Gateway.
- Update status dan resi.
- Notifikasi.
- Chat.
- FAQ/JusTalk.

### 16.2 Pengujian keamanan

- Akses halaman vendor oleh pembeli.
- Akses pesanan pengguna lain.
- SQL injection pada pencarian dan form.
- CSRF pada form perubahan data.
- Penyimpanan password.
- Validasi callback/webhook pembayaran.
- Manipulasi harga dan jumlah dari browser.

### 16.3 Pengujian antarmuka

- Desktop.
- Tablet.
- Mobile.
- Form dengan data tidak valid.
- Tampilan daftar kosong.
- Tampilan loading dan error.
- Kontras warna dan navigasi keyboard.

### 16.4 Pengujian integrasi

- Flask dengan SQLite.
- Flask dengan QRIS dengan Gateway.
- Perubahan status pesanan dengan notifikasi.
- Pembuatan pengajuan dari keranjang multi-vendor.

---

## 17. Prioritas Pengembangan (Roadmap MVP)

| Tahap | Fitur | Hasil yang diharapkan |
|---|---|---|
| 1. Fondasi | Setup Flask, konfigurasi, SQLite, model data, struktur Blueprint | Aplikasi dapat berjalan dan terhubung ke database |
| 2. Akun | Registrasi, login, role, validasi usia, profil | Pembeli dan vendor dapat memiliki akun |
| 3. Marketplace | Beranda, katalog, negara, kategori, pencarian, detail produk | Pembeli dapat menemukan barang dan vendor |
| 4. Transaksi | Keranjang, pengajuan, penerimaan/penolakan, rincian biaya | Proses konfirmasi pengajuan dan pembayaran berjalan |
| 5. Pembayaran | QRIS dengan Gateway, verifikasi transaksi | Pembayaran dapat diuji secara end-to-end |
| 6. Pemenuhan | Dasbor vendor, status pesanan, resi, pelacakan | Vendor dapat memproses pesanan |
| 7. Komunikasi | Chat dan notifikasi | Pembeli dan vendor mendapat informasi |
| 8. Bantuan dan penyempurnaan | FAQ, JusTalk versi awal, pengujian, keamanan, responsivitas | MVP siap diuji pengguna |

**Saran prioritas:** pastikan alur inti dari registrasi → katalog → pengajuan → rincian biaya → pembayaran → status pesanan berjalan sebelum mengembangkan chatbot AI atau fitur tambahan.

## 18. Risiko dan Ketergantungan

| Risiko/ketergantungan | Dampak | Mitigasi |
|---|---|---|
| Kredensial dan persetujuan QRIS belum tersedia | Pembayaran produksi tertunda | Gunakan Gateway dan siapkan proses verifikasi |
| Biaya impor berbeda menurut barang/negara | Estimasi biaya tidak akurat | Vendor mengonfirmasi biaya sebelum pembeli membayar |
| Vendor tidak merespons pengajuan | Pengalaman pembeli menurun | Notifikasi, indikator aktivitas, dan aturan kedaluwarsa pengajuan |
| Data stok tidak diperbarui | Pengajuan barang kosong | Validasi stok sebelum rincian biaya dan checkout |
| SQLite mengalami keterbatasan saat banyak penulisan bersamaan | Kinerja/locking database | Batasi beban tulis, gunakan transaksi, evaluasi PostgreSQL saat skala meningkat |
| Sengketa barang/pengiriman | Kepercayaan pengguna menurun | Tetapkan kebijakan pembatalan, bukti transaksi, dan eskalasi bantuan |
| Chatbot memberi jawaban keliru | Informasi menyesatkan | Batasi ke FAQ terverifikasi dan sediakan eskalasi ke layanan pelanggan |

## 19. Hal yang Perlu Diputuskan Sebelum Implementasi Produksi

**Dari rancangan awal:**

1. Apakah vendor perlu mengunggah dokumen untuk verifikasi status WNI dan lokasi? *(Mockup pendaftaran vendor tidak memiliki langkah unggah dokumen, `13_daftar_vendor_langkah1_data_pemilik.png` s.d. `16_daftar_vendor_langkah4_tinjau_dan_aktifkan.png`.)*
2. Apakah pembayaran QRIS diterima oleh platform atau langsung oleh vendor? *(Mockup menunjukkan dana ditahan oleh platform, `42_detail_pesanan_dibayar_dana_ditahan.png`.)*
3. Siapa yang menetapkan dan menanggung biaya impor/pajak? *(Mockup: vendor mengisi kolom Biaya impor, `04_pengajuan_isi_ongkir_dan_biaya_impor.png`.)*
4. Apakah ongkir merupakan estimasi atau nilai final dari vendor/kurir? *(Mockup memakai label "Estimasi ongkir" di keranjang dan "Ongkir" di pembayaran.)*
5. ~~Kapan pesanan otomatis dianggap selesai?~~ **Terjawab oleh mockup:** 7 hari setelah barang dikirim (`49_detail_pesanan_dana_ditahan_cair_otomatis_7_hari.png`). Perlu pengesahan bisnis, termasuk kondisi pengecualian dan proses sengketa.
6. Bagaimana prosedur jika rincian biaya perlu diubah sebelum atau setelah pembayaran?
7. Apakah ada biaya layanan platform di luar biaya jasa vendor? *(Tidak ada baris biaya layanan di rincian biaya, `40_pembayaran_penawaran_vendor_ongkir_dan_impor.png`.)*
8. Apa kebijakan moderasi produk terlarang dan pelaporan vendor?
9. Apakah admin akan memiliki dashboard khusus pada MVP? *(Tidak ada layar admin di mockup.)*
10. ~~Apakah kategori produk final menggunakan istilah Inggris atau Bahasa Indonesia?~~ **Terjawab oleh mockup:** Bahasa Indonesia (`10_kategori_produk.png`).

**Baru dari penyelarasan mockup:**

11. Istilah **"penawaran"** muncul di UI ("Penawaran dikonfirmasi", "Terima & kirim penawaran", FAQ "bayar penawaran" di `07_pusat_bantuan_faq_publik.png`) padahal tidak ada fitur penawaran terpisah. Apakah label diganti menjadi "Rincian biaya"?
12. Apakah satu akun dapat berganti antara mode pembeli dan vendor (`04_profil_pembeli.png`, `33_profil_vendor.png`), atau vendor harus mendaftar akun terpisah (`13_daftar_vendor_langkah1_data_pemilik.png`)?
13. Bagaimana pembeli meminta barang di luar katalog? Mockup tidak punya formulir permintaan titipan dan tombol Ajukan Titipan (`09_chat_vendor_daftar_percakapan.png`, `14_profil_vendor_tab_barang.png`).
14. Siapa yang menahan dana: "JusTips" (`42_detail_pesanan_dibayar_dana_ditahan.png`) atau "gateway pembayaran" (`36_layanan_pelanggan_asisten_ai_vendor.png`)?
15. Mekanisme verifikasi lupa password: pencocokan nomor telepon saja (`10_lupa_password_langkah2_nomor_telepon.png`) atau OTP/tautan email? Pesan error login saat ini membedakan akun tidak ditemukan (`04_masuk_error_akun_tidak_ditemukan.png`).
16. Nama chatbot: **JusTalk** (PRD) atau **Asisten AI JusTips** (mockup)? Apakah jawabannya berbasis aturan atau model AI?
17. Stok: cukup penanda tersedia/habis seperti mockup (`25_katalog_barang.png`) atau jumlah stok numerik?
18. Varian produk: apakah hanya warna seperti di mockup, atau juga ukuran dan lainnya?
19. Apakah mockup tablet dan mobile akan dibuat? Saat ini hanya ada desktop 1280 px.
20. Font dan ukuran pada 6.1 perlu dicocokkan dengan CSS prototipe HTML sebelum dijadikan standar.
21. Bagaimana status "Dilaporkan bermasalah" dan "Selesai otomatis" dicatat, karena belum memiliki label status sendiri di mockup (`45_detail_pesanan_laporan_masalah_dana_ditahan.png`, `51_detail_pesanan_selesai_otomatis_belum_dirating.png`)?

## 20. Pemetaan Sumber Rancangan

Dokumen ini menggunakan sumber rancangan dan mockup yang diberikan:

- **Rencana Produk Layanan Informasi Digital (PDF, 4 halaman):** dasar tujuan JusTips, target pengguna, informasi produk, interaksi pembeli-vendor, arsitektur informasi, navigasi, pencarian, kebutuhan fungsional, dan ide JusTalk. Alur pengajuan, rincian biaya, QRIS dengan Gateway, dan pelacakan dijelaskan terutama pada halaman 1–2; struktur navigasi dan fitur pada halaman 2–4.
- **Mockup JusTips Screenshots Desktop (ZIP, 120 screenshot: 17 publik, 63 pembeli, 40 vendor):** acuan visual untuk alur publik, pembeli, dan vendor. Mockup mencakup landing page, login/registrasi, pendaftaran vendor bertahap, katalog, pencarian/filter, profil vendor, favorit, keranjang, pengajuan, konfirmasi rincian biaya, pembayaran QRIS, status dana ditahan, pelaporan masalah, pengemasan bertahap, resi, penyelesaian otomatis 7 hari, rating/ulasan, notifikasi, chat, bantuan, dan asisten AI. Nama file screenshot digunakan untuk mengelompokkan alur; detail perilaku yang belum jelas tetap ditandai sebagai keputusan yang perlu dikonfirmasi.
- **JusTips HTML / wireframe terdahulu (bila menjadi bagian dari bahan rancangan):** dapat digunakan sebagai referensi tambahan struktur dan tampilan. PRD ini memprioritaskan alur yang terlihat pada paket screenshot mockup terbaru. Penggunaan Flask dan SQLite merupakan rancangan backend/database yang akan diintegrasikan, bukan klaim bahwa integrasi tersebut sudah tersedia pada prototipe frontend.



## 20.1 Pemetaan PRD terhadap Mockup Desktop

Pemetaan berikut menunjukkan kelompok mockup yang menjadi referensi kebutuhan pada PRD ini.

| Kelompok mockup | Rujukan layar | Bagian PRD terkait |
|---|---|---|
| Halaman publik dan akun | `01_landing_page.png` s.d. `12_masuk_setelah_reset_password.png` | 5, 7.1, 15 |
| Pendaftaran vendor | `13_daftar_vendor_langkah1_data_pemilik.png` s.d. `17_daftar_vendor_berhasil_toko_aktif.png` | 4.2, 5.1, 7.16 |
| Marketplace pembeli | `01_beranda.png`, `02_beranda_semua_barang.png`, `07_jelajah_negara.png` s.d. `13_daftar_vendor_filter_jepang.png` | 6, 7.2–7.4 |
| Produk dan vendor | `14_profil_vendor_tab_barang.png` s.d. `17_detail_produk_jumlah_2_warna_hitam.png`, `54_detail_produk_dengan_ulasan_pembeli.png`, `55_profil_vendor_ulasan_setelah_rating.png` | 7.5–7.6 |
| Favorit dan keranjang | `05_barang_tersimpan.png`, `06_barang_tersimpan_filter_negara_jepang.png`, `22_keranjang_kosong.png`, `27_keranjang_banyak_vendor.png` | 7.7–7.8, 8.2 |
| Pengajuan dan rincian biaya | `24_pesanan_saya_pengajuan_menunggu_vendor.png`, `35_notifikasi_penawaran_dari_vendor.png`, `37_pesanan_saya_semua_ada_belum_bayar_dan_ditolak.png` s.d. `40_pembayaran_penawaran_vendor_ongkir_dan_impor.png`, `01_dasbor_vendor_pengajuan_masuk.png`, `03_pengajuan_masuk_daftar.png` s.d. `05_pengajuan_masuk_setelah_diterima_dan_ditolak.png` | 7.9–7.10, 8.1 |
| Pembayaran | `28_pembayaran_checkout_barang_vendor_langsung.png` s.d. `31_qris_kode_kedaluwarsa.png`, `40_pembayaran_penawaran_vendor_ongkir_dan_impor.png`, `41_qris_bayar_pesanan_vendor.png` | 7.12, 15, 16 |
| Pesanan pembeli | `32_detail_pesanan_setelah_bayar_dikemas.png` s.d. `34_pesanan_saya_tab_dikemas.png`, `38_pesanan_saya_tab_belum_bayar.png`, `39_detail_pesanan_belum_bayar.png`, `42_detail_pesanan_dibayar_dana_ditahan.png` s.d. `44_detail_pesanan_dikirim_lacak_resi.png`, `52_pesanan_saya_tab_selesai.png`, `53_pesanan_saya_semua_status_lengkap.png` | 7.13 |
| Pemenuhan vendor | `06_pesanan_toko_semua.png` s.d. `08_detail_pesanan_menunggu_pembayaran.png`, `11_dasbor_vendor_pesanan_perlu_dikemas.png` s.d. `19_pesanan_toko_tab_dikirim.png`, `23_detail_pesanan_dikirim_menunggu_konfirmasi_pembeli.png`, `24_detail_pesanan_dikemas_2_dari_4.png`, `37_pencarian_pesanan_toko.png` | 7.13, 7.16 |
| Dana ditahan dan penyelesaian | `42_detail_pesanan_dibayar_dana_ditahan.png`, `45_detail_pesanan_laporan_masalah_dana_ditahan.png`, `49_detail_pesanan_dana_ditahan_cair_otomatis_7_hari.png`, `51_detail_pesanan_selesai_otomatis_belum_dirating.png`, `20_dasbor_vendor_dana_cair_dan_ditahan.png`, `21_pesanan_toko_tab_selesai_dana_cair.png` | 7.12–7.13, 13 |
| Rating dan ulasan | `46_modal_rating_barang.png` s.d. `48_detail_pesanan_selesai_dengan_rating.png`, `50_modal_rating_setelah_pencairan_otomatis.png`, `54_detail_produk_dengan_ulasan_pembeli.png`, `55_profil_vendor_ulasan_setelah_rating.png`, `22_detail_pesanan_selesai_ulasan_pembeli.png` | 7.6, 7.13, 12 |
| Katalog dan profil toko vendor | `25_katalog_barang.png` s.d. `30_edit_profil_toko.png`, `33_profil_vendor.png`, `34_pengaturan_akun_vendor.png`, `38_dasbor_vendor_toko_baru.png` s.d. `40_profil_vendor_toko_baru_beralih_mode.png` | 7.15, 7.16 |
| Komunikasi dan bantuan | `21_chat_belum_ada_percakapan.png`, `23_notifikasi_awal_akun_baru.png`, `25_chat_percakapan_baru_dengan_vendor.png`, `26_chat_pesan_terkirim.png`, `56_chat_pembeli_dengan_balasan_vendor.png` s.d. `60_notifikasi_pembeli_lengkap.png`, `02_notifikasi_vendor_awal.png`, `09_chat_vendor_daftar_percakapan.png`, `10_chat_vendor_balas_pembeli.png`, `31_notifikasi_vendor_lengkap.png`, `32_chat_vendor_setelah_pesanan.png`, `35_pusat_bantuan_vendor.png`, `36_layanan_pelanggan_asisten_ai_vendor.png` | 7.11, 7.14, 7.17 |
| Akun dan profil | `03_pengaturan_akun.png`, `04_profil_pembeli.png`, `61_profil_pembeli_akhir.png` | 7.15 |

### Perbedaan penting yang diselaraskan

1. **Tidak ada fitur penawaran harga terpisah.** Vendor mengonfirmasi pengajuan dan mengisi rincian biaya yang diperlukan. Pembeli kemudian melihat rincian tersebut pada halaman pembayaran (`04_pengajuan_isi_ongkir_dan_biaya_impor.png`, `40_pembayaran_penawaran_vendor_ongkir_dan_impor.png`). Catatan: label UI masih memakai kata "penawaran" (lihat bagian 19, butir 11).
2. **Pembayaran terjadi setelah konfirmasi vendor.** Pengajuan yang belum diterima/dikonfirmasi tidak dapat dibayar.
3. **Pengemasan memiliki tahapan.** Vendor memperbarui checklist pengemasan sebelum memasukkan nomor resi dan mengubah status menjadi Dikirim.
4. **Dana ditahan dan dapat dilaporkan bermasalah.** Mockup menunjukkan pembeli dapat melaporkan masalah saat dana masih ditahan.
5. **Penyelesaian otomatis 7 hari.** Mockup menyatakan pesanan selesai otomatis dan dana cair 7 hari setelah barang dikirim jika tidak ada laporan masalah (`49_detail_pesanan_dana_ditahan_cair_otomatis_7_hari.png`). Kondisi pengecualian dan proses sengketa masih perlu disepakati.
6. **Pendaftaran vendor bertahap.** Aktivasi toko melibatkan data pemilik, profil toko, barang pertama, dan halaman tinjau/aktivasi.
7. **Rating setelah pesanan selesai.** Mockup menampilkan modal rating setelah penyelesaian dan tampilan ulasan pada profil vendor.

Catatan: screenshot merupakan representasi antarmuka dan contoh alur. Screenshot tidak dengan sendirinya membuktikan integrasi backend, validasi keamanan, keberhasilan transaksi gateway, atau ketentuan hukum. Hal-hal tersebut tetap menjadi kebutuhan implementasi dan keputusan operasional.


## 21. Kesimpulan

JusTips dirancang sebagai marketplace jastip lintas negara yang menghubungkan pembeli Indonesia berusia minimal 17 tahun dengan vendor WNI di Jepang, Korea, Tiongkok, Thailand, dan Singapura. Nilai utama produk adalah katalog yang terhubung dengan vendor, komunikasi langsung, transparansi rincian biaya sebelum pembayaran, serta pemantauan status pesanan.

Dengan Python dan Flask sebagai backend serta SQLite sebagai database tahap awal, pengembangan dapat dilakukan secara modular. Prioritas implementasi adalah autentikasi dan role, katalog, pengajuan per vendor, rincian biaya, pembayaran yang terverifikasi, dan pelacakan pesanan. Fitur pendukung seperti chat, notifikasi, FAQ, dan JusTalk melengkapi pengalaman setelah alur transaksi inti berjalan stabil.

---

## Lampiran A. Daftar Screenshot Mockup

Semua berkas berada di ZIP `JusTips_Screenshots_desktop`, di dalam folder yang disebut pada judul tiap tabel.

### Publik (17) — folder `01_publik`

| No. | Nama berkas |
|---|---|
| 01 | `01_landing_page.png` |
| 02 | `02_masuk_tab_pembeli.png` |
| 03 | `03_masuk_tab_vendor_dengan_akun_demo.png` |
| 04 | `04_masuk_error_akun_tidak_ditemukan.png` |
| 05 | `05_daftar_akun_pembeli.png` |
| 06 | `06_daftar_error_usia_kurang_17.png` |
| 07 | `07_pusat_bantuan_faq_publik.png` |
| 08 | `08_daftar_akun_pembeli_terisi.png` |
| 09 | `09_lupa_password_langkah1_email.png` |
| 10 | `10_lupa_password_langkah2_nomor_telepon.png` |
| 11 | `11_lupa_password_langkah3_password_baru.png` |
| 12 | `12_masuk_setelah_reset_password.png` |
| 13 | `13_daftar_vendor_langkah1_data_pemilik.png` |
| 14 | `14_daftar_vendor_langkah2_profil_toko_dengan_pratinjau.png` |
| 15 | `15_daftar_vendor_langkah3_barang_pertama.png` |
| 16 | `16_daftar_vendor_langkah4_tinjau_dan_aktifkan.png` |
| 17 | `17_daftar_vendor_berhasil_toko_aktif.png` |

### Pembeli (63) — folder `02_pembeli`

| No. | Nama berkas |
|---|---|
| 01 | `01_beranda.png` |
| 02 | `02_beranda_semua_barang.png` |
| 03 | `03_pengaturan_akun.png` |
| 04 | `04_profil_pembeli.png` |
| 05 | `05_barang_tersimpan.png` |
| 06 | `06_barang_tersimpan_filter_negara_jepang.png` |
| 07 | `07_jelajah_negara.png` |
| 08 | `08_negara_jepang_daftar_produk.png` |
| 09 | `09_negara_korea_daftar_produk.png` |
| 10 | `10_kategori_produk.png` |
| 11 | `11_kategori_skincare_daftar_produk.png` |
| 12 | `12_daftar_vendor.png` |
| 13 | `13_daftar_vendor_filter_jepang.png` |
| 14 | `14_profil_vendor_tab_barang.png` |
| 15 | `15_profil_vendor_tab_ulasan.png` |
| 16 | `16_detail_produk.png` |
| 17 | `17_detail_produk_jumlah_2_warna_hitam.png` |
| 18 | `18_hasil_pencarian_tas.png` |
| 19 | `19_pencarian_filter_negara_jepang_harga_terendah.png` |
| 20 | `20_pencarian_dengan_vendor_cocok.png` |
| 21 | `21_chat_belum_ada_percakapan.png` |
| 22 | `22_keranjang_kosong.png` |
| 23 | `23_notifikasi_awal_akun_baru.png` |
| 24 | `24_pesanan_saya_pengajuan_menunggu_vendor.png` |
| 25 | `25_chat_percakapan_baru_dengan_vendor.png` |
| 26 | `26_chat_pesan_terkirim.png` |
| 27 | `27_keranjang_banyak_vendor.png` |
| 28 | `28_pembayaran_checkout_barang_vendor_langsung.png` |
| 29 | `29_pembayaran_ubah_alamat.png` |
| 30 | `30_qris_kode_qr_dinamis.png` |
| 31 | `31_qris_kode_kedaluwarsa.png` |
| 32 | `32_detail_pesanan_setelah_bayar_dikemas.png` |
| 33 | `33_pesanan_saya_semua_pengajuan_dan_dikemas.png` |
| 34 | `34_pesanan_saya_tab_dikemas.png` |
| 35 | `35_notifikasi_penawaran_dari_vendor.png` |
| 36 | `36_notifikasi_tab_belum_dibaca.png` |
| 37 | `37_pesanan_saya_semua_ada_belum_bayar_dan_ditolak.png` |
| 38 | `38_pesanan_saya_tab_belum_bayar.png` |
| 39 | `39_detail_pesanan_belum_bayar.png` |
| 40 | `40_pembayaran_penawaran_vendor_ongkir_dan_impor.png` |
| 41 | `41_qris_bayar_pesanan_vendor.png` |
| 42 | `42_detail_pesanan_dibayar_dana_ditahan.png` |
| 43 | `43_pesanan_saya_tab_dikirim.png` |
| 44 | `44_detail_pesanan_dikirim_lacak_resi.png` |
| 45 | `45_detail_pesanan_laporan_masalah_dana_ditahan.png` |
| 46 | `46_modal_rating_barang.png` |
| 47 | `47_modal_rating_terisi_5_bintang.png` |
| 48 | `48_detail_pesanan_selesai_dengan_rating.png` |
| 49 | `49_detail_pesanan_dana_ditahan_cair_otomatis_7_hari.png` |
| 50 | `50_modal_rating_setelah_pencairan_otomatis.png` |
| 51 | `51_detail_pesanan_selesai_otomatis_belum_dirating.png` |
| 52 | `52_pesanan_saya_tab_selesai.png` |
| 53 | `53_pesanan_saya_semua_status_lengkap.png` |
| 54 | `54_detail_produk_dengan_ulasan_pembeli.png` |
| 55 | `55_profil_vendor_ulasan_setelah_rating.png` |
| 56 | `56_chat_pembeli_dengan_balasan_vendor.png` |
| 57 | `57_pusat_bantuan_pembeli_login.png` |
| 58 | `58_layanan_pelanggan_asisten_ai_awal.png` |
| 59 | `59_layanan_pelanggan_asisten_ai_percakapan.png` |
| 60 | `60_notifikasi_pembeli_lengkap.png` |
| 61 | `61_profil_pembeli_akhir.png` |
| 62 | `62_beranda_setelah_toko_baru_bergabung.png` |
| 63 | `63_daftar_vendor_dengan_toko_baru.png` |

### Vendor (40) — folder `03_vendor`

| No. | Nama berkas |
|---|---|
| 01 | `01_dasbor_vendor_pengajuan_masuk.png` |
| 02 | `02_notifikasi_vendor_awal.png` |
| 03 | `03_pengajuan_masuk_daftar.png` |
| 04 | `04_pengajuan_isi_ongkir_dan_biaya_impor.png` |
| 05 | `05_pengajuan_masuk_setelah_diterima_dan_ditolak.png` |
| 06 | `06_pesanan_toko_semua.png` |
| 07 | `07_pesanan_toko_tab_belum_bayar.png` |
| 08 | `08_detail_pesanan_menunggu_pembayaran.png` |
| 09 | `09_chat_vendor_daftar_percakapan.png` |
| 10 | `10_chat_vendor_balas_pembeli.png` |
| 11 | `11_dasbor_vendor_pesanan_perlu_dikemas.png` |
| 12 | `12_pesanan_toko_tab_perlu_dikemas.png` |
| 13 | `13_detail_pesanan_perlu_dikemas_dana_ditahan.png` |
| 14 | `14_pengemasan_mulai_0_dari_4.png` |
| 15 | `15_pengemasan_2_dari_4.png` |
| 16 | `16_pengemasan_selesai_isi_resi.png` |
| 17 | `17_detail_pesanan_dikirim_resi_terisi.png` |
| 18 | `18_pesanan_toko_tab_dikemas.png` |
| 19 | `19_pesanan_toko_tab_dikirim.png` |
| 20 | `20_dasbor_vendor_dana_cair_dan_ditahan.png` |
| 21 | `21_pesanan_toko_tab_selesai_dana_cair.png` |
| 22 | `22_detail_pesanan_selesai_ulasan_pembeli.png` |
| 23 | `23_detail_pesanan_dikirim_menunggu_konfirmasi_pembeli.png` |
| 24 | `24_detail_pesanan_dikemas_2_dari_4.png` |
| 25 | `25_katalog_barang.png` |
| 26 | `26_katalog_tambah_barang_form_terisi_dan_stok_habis.png` |
| 27 | `27_katalog_barang_baru_ditambahkan.png` |
| 28 | `28_katalog_ubah_barang.png` |
| 29 | `29_profil_toko_tampilan_publik_milik_sendiri.png` |
| 30 | `30_edit_profil_toko.png` |
| 31 | `31_notifikasi_vendor_lengkap.png` |
| 32 | `32_chat_vendor_setelah_pesanan.png` |
| 33 | `33_profil_vendor.png` |
| 34 | `34_pengaturan_akun_vendor.png` |
| 35 | `35_pusat_bantuan_vendor.png` |
| 36 | `36_layanan_pelanggan_asisten_ai_vendor.png` |
| 37 | `37_pencarian_pesanan_toko.png` |
| 38 | `38_dasbor_vendor_toko_baru.png` |
| 39 | `39_katalog_toko_baru_barang_dari_pendaftaran.png` |
| 40 | `40_profil_vendor_toko_baru_beralih_mode.png` |

---

**Akhir dokumen PRD JusTips — Versi 1.3 (penyelarasan mockup desktop dan spesifikasi UI)**
