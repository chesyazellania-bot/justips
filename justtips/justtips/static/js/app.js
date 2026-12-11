/**
 * JusTips — JavaScript Interaktif (Vanilla JS tanpa bundler)
 * Mudah dimodifikasi secara manual. Seluruh perhitungan dan validasi final
 * tetap dilakukan di backend Flask.
 */

function getCsrfToken() {
  const meta = document.querySelector('meta[name="csrf-token"]');
  return meta ? meta.getAttribute('content') : '';
}

function formatRupiah(num) {
  const val = Math.round(Number(num) || 0);
  return 'Rp' + val.toLocaleString('id-ID');
}

document.addEventListener('DOMContentLoaded', () => {
  initFavoriteButtons();
  initProductDetailCalculator();
  initCartSelectAll();
  initQrisModal();
  initRatingModal();
  initChatPanel();
  initJusTalk();
  initVendorPreview();
});

/* --------------------------------------------------------------------------
   1. Tombol Hati (Simpan / Hapus Barang Tersimpan via AJAX)
   -------------------------------------------------------------------------- */
function initFavoriteButtons() {
  document.querySelectorAll('.js-fav-btn').forEach((btn) => {
    btn.addEventListener('click', async (e) => {
      e.preventDefault();
      const url = btn.dataset.url;
      if (!url) return;
      try {
        const res = await fetch(url, {
          method: 'POST',
          headers: {
            'X-CSRFToken': getCsrfToken(),
            'X-Requested-With': 'XMLHttpRequest',
          },
        });
        if (!res.ok) return;
        const data = await res.json();
        btn.classList.toggle('saved', !!data.saved);
        btn.setAttribute('aria-pressed', data.saved ? 'true' : 'false');
      } catch (_err) {
        // Abaikan jika gagal jaringan
      }
    });
  });
}

/* --------------------------------------------------------------------------
   2. Detail Produk: Stepper Jumlah & Pembaruan Estimasi Total Langsung
   -------------------------------------------------------------------------- */
function initProductDetailCalculator() {
  const box = document.querySelector('[data-product-calc]');
  if (!box) return;

  const price = Number(box.dataset.price || 0);
  const fee = Number(box.dataset.fee || 0);
  const shipping = Number(box.dataset.shipping || 0);

  const qtyDisplay = document.getElementById('detail-qty-display');
  const qtyInputs = document.querySelectorAll('.js-detail-qty-input');
  const variantSelect = document.getElementById('detail-variant-select');
  const variantInputs = document.querySelectorAll('.js-detail-variant-input');

  const outGoods = document.getElementById('calc-goods');
  const outFee = document.getElementById('calc-fee');
  const outSub = document.getElementById('calc-subtotal');
  const outTotal = document.getElementById('calc-total');

  let qty = 1;

  function render() {
    if (qtyDisplay) qtyDisplay.textContent = String(qty);
    qtyInputs.forEach((inp) => (inp.value = String(qty)));
    const goodsTotal = price * qty;
    const feeTotal = fee * qty;
    const sub = goodsTotal + feeTotal;
    const estTotal = sub + shipping;
    if (outGoods) outGoods.textContent = formatRupiah(goodsTotal);
    if (outFee) outFee.textContent = formatRupiah(feeTotal);
    if (outSub) outSub.textContent = formatRupiah(sub);
    if (outTotal) outTotal.textContent = formatRupiah(estTotal);
  }

  document.getElementById('detail-qty-dec')?.addEventListener('click', () => {
    if (qty > 1) {
      qty -= 1;
      render();
    }
  });
  document.getElementById('detail-qty-inc')?.addEventListener('click', () => {
    if (qty < 99) {
      qty += 1;
      render();
    }
  });

  if (variantSelect) {
    variantSelect.addEventListener('change', () => {
      variantInputs.forEach((inp) => (inp.value = variantSelect.value));
    });
  }
}

/* --------------------------------------------------------------------------
   3. Keranjang: Pilih Semua & Hitung Ringkasan Terpilih
   -------------------------------------------------------------------------- */
function initCartSelectAll() {
  const selectAll = document.getElementById('cart-select-all');
  const checkboxes = Array.from(document.querySelectorAll('.js-cart-item-check'));
  if (!selectAll || checkboxes.length === 0) return;

  function recalc() {
    let goods = 0;
    let service = 0;
    let count = 0;
    const vendors = new Map();

    checkboxes.forEach((cb) => {
      if (!cb.checked) return;
      count += 1;
      goods += Number(cb.dataset.goods || 0);
      service += Number(cb.dataset.service || 0);
      vendors.set(cb.dataset.vendorId, Number(cb.dataset.shipping || 0));
    });

    let ship = 0;
    vendors.forEach((v) => (ship += v));
    const sub = goods + service;
    const total = sub + ship;

    const setEl = (id, text) => {
      const el = document.getElementById(id);
      if (el) el.textContent = text;
    };
    setEl('cart-sum-goods', formatRupiah(goods));
    setEl('cart-sum-service', formatRupiah(service));
    setEl('cart-sum-sub', formatRupiah(sub));
    setEl('cart-sum-shipping', formatRupiah(ship));
    setEl('cart-sum-total', formatRupiah(total));
    setEl('cart-submit-count', String(count));
    selectAll.checked = count === checkboxes.length;
  }

  selectAll.addEventListener('change', () => {
    checkboxes.forEach((cb) => (cb.checked = selectAll.checked));
    recalc();
  });
  checkboxes.forEach((cb) => cb.addEventListener('change', recalc));
}

/* --------------------------------------------------------------------------
   4. Modal QRIS Dinamis + Hitung Mundur 10 Menit + Simulasi Webhook Gateway
   -------------------------------------------------------------------------- */
function initQrisModal() {
  const openBtn = document.getElementById('btn-open-qris');
  const modal = document.getElementById('qris-modal');
  if (!openBtn || !modal) return;

  const createUrl = openBtn.dataset.createUrl;
  const webhookUrl = openBtn.dataset.webhookUrl;

  const qrBox = document.getElementById('qris-svg-container');
  const amountEl = document.getElementById('qris-amount');
  const orderEl = document.getElementById('qris-order-number');
  const timerEl = document.getElementById('qris-timer');
  const activeArea = document.getElementById('qris-active-area');
  const expiredArea = document.getElementById('qris-expired-area');
  const paidBtn = document.getElementById('btn-qris-paid');
  const regenBtn = document.getElementById('btn-qris-regenerate');
  const testExpireBtn = document.getElementById('btn-qris-test-expire');

  let currentRef = null;
  let countdownInterval = null;
  let secondsLeft = 600;

  function stopTimer() {
    if (countdownInterval) {
      clearInterval(countdownInterval);
      countdownInterval = null;
    }
  }

  function showExpired() {
    stopTimer();
    if (activeArea) activeArea.style.display = 'none';
    if (expiredArea) expiredArea.style.display = 'block';
  }

  function updateTimerDisplay() {
    const mins = Math.floor(secondsLeft / 60);
    const secs = secondsLeft % 60;
    if (timerEl) {
      timerEl.textContent = `Berlaku ${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
    }
  }

  async function generateQr() {
    stopTimer();
    if (activeArea) activeArea.style.display = 'block';
    if (expiredArea) expiredArea.style.display = 'none';
    if (qrBox) qrBox.innerHTML = '<p class="text-muted text-sm">Membuat kode QRIS...</p>';

    const res = await fetch(createUrl, {
      method: 'POST',
      headers: { 'X-CSRFToken': getCsrfToken() },
    });
    const data = await res.json();
    if (!res.ok || !data.ok) {
      alert(data.error || 'Gagal membuat kode QRIS.');
      return;
    }

    currentRef = data.reference_code;
    if (amountEl) amountEl.textContent = data.amount_formatted;
    if (orderEl) orderEl.textContent = `Pesanan ${data.order_number}`;
    if (qrBox) qrBox.innerHTML = data.qr_svg;

    secondsLeft = Number(data.expires_in_seconds || 600);
    updateTimerDisplay();
    countdownInterval = setInterval(() => {
      secondsLeft -= 1;
      if (secondsLeft <= 0) {
        showExpired();
      } else {
        updateTimerDisplay();
      }
    }, 1000);
  }

  openBtn.addEventListener('click', () => {
    modal.classList.add('open');
    generateQr();
  });

  modal.querySelectorAll('.js-close-modal').forEach((btn) => {
    btn.addEventListener('click', () => {
      stopTimer();
      modal.classList.remove('open');
    });
  });

  regenBtn?.addEventListener('click', () => generateQr());
  testExpireBtn?.addEventListener('click', () => showExpired());

  paidBtn?.addEventListener('click', async () => {
    if (!currentRef) return;
    paidBtn.disabled = true;
    paidBtn.textContent = 'Memverifikasi pembayaran...';
    try {
      const res = await fetch(webhookUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': getCsrfToken(),
        },
        body: JSON.stringify({ reference_code: currentRef }),
      });
      const data = await res.json();
      if (data.ok && data.redirect_url) {
        window.location.href = data.redirect_url;
      } else if (data.expired) {
        showExpired();
      } else {
        alert(data.error || 'Pembayaran gagal diverifikasi.');
      }
    } finally {
      paidBtn.disabled = false;
      paidBtn.textContent = 'Saya sudah membayar';
    }
  });
}

/* --------------------------------------------------------------------------
   5. Modal Rating & Ulasan Bintang 1-5
   -------------------------------------------------------------------------- */
function initRatingModal() {
  const modal = document.getElementById('rating-modal');
  if (!modal) return;

  const openBtns = document.querySelectorAll('.js-open-rating');
  const stars = Array.from(modal.querySelectorAll('.js-star-btn'));
  const ratingInput = document.getElementById('rating-value-input');

  function setRating(val) {
    if (ratingInput) ratingInput.value = String(val);
    stars.forEach((s) => {
      const sv = Number(s.dataset.star || 0);
      s.classList.toggle('active', sv <= val);
    });
  }

  stars.forEach((s) => {
    s.addEventListener('click', () => setRating(Number(s.dataset.star || 5)));
  });
  setRating(5);

  openBtns.forEach((btn) => {
    btn.addEventListener('click', () => modal.classList.add('open'));
  });
  modal.querySelectorAll('.js-close-modal').forEach((btn) => {
    btn.addEventListener('click', () => modal.classList.remove('open'));
  });
}

/* --------------------------------------------------------------------------
   6. Chat Pembeli-Vendor: A-/A+ Ukuran Font, Kirim Pesan, HTTP Polling
   -------------------------------------------------------------------------- */
function initChatPanel() {
  const chatBox = document.getElementById('chat-messages-box');
  if (!chatBox) return;

  let fontSize = 14.5;
  document.getElementById('chat-font-dec')?.addEventListener('click', () => {
    fontSize = Math.max(12, fontSize - 1.5);
    chatBox.style.setProperty('--chat-font-size', fontSize + 'px');
  });
  document.getElementById('chat-font-inc')?.addEventListener('click', () => {
    fontSize = Math.min(20, fontSize + 1.5);
    chatBox.style.setProperty('--chat-font-size', fontSize + 'px');
  });

  chatBox.scrollTop = chatBox.scrollHeight;

  const pollUrl = chatBox.dataset.pollUrl;
  let lastId = Number(chatBox.dataset.lastId || 0);

  function appendBubble(m) {
    const div = document.createElement('div');
    div.className = 'chat-bubble ' + (m.is_me ? 'me' : 'other');
    const meta = document.createElement('div');
    meta.className = 'chat-meta';
    meta.textContent = `${m.sender_name} · ${m.time}`;
    const body = document.createElement('div');
    body.textContent = m.body;
    div.appendChild(meta);
    div.appendChild(body);
    chatBox.appendChild(div);
    chatBox.scrollTop = chatBox.scrollHeight;
  }

  const form = document.getElementById('chat-send-form');
  const input = document.getElementById('chat-message-input');
  if (form && input) {
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const text = input.value.trim();
      if (!text) return;
      input.value = '';
      const res = await fetch(form.action, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-CSRFToken': getCsrfToken(),
        },
        body: JSON.stringify({ body: text }),
      });
      if (res.ok) {
        const data = await res.json();
        if (data.ok && data.message) {
          lastId = Math.max(lastId, data.message.id);
          appendBubble(data.message);
        }
      }
    });
  }

  if (pollUrl) {
    setInterval(async () => {
      try {
        const res = await fetch(`${pollUrl}?after=${lastId}`);
        if (!res.ok) return;
        const data = await res.json();
        (data.messages || []).forEach((m) => {
          if (m.id > lastId) {
            lastId = m.id;
            appendBubble(m);
          }
        });
      } catch (_err) {
        // Abaikan gangguan sementara
      }
    }, 5000);
  }
}

/* --------------------------------------------------------------------------
   7. JusTalk (Asisten AI Layanan Pelanggan)
   -------------------------------------------------------------------------- */
function initJusTalk() {
  const form = document.getElementById('justalk-form');
  const box = document.getElementById('justalk-box');
  const input = document.getElementById('justalk-input');
  if (!form || !box || !input) return;

  function appendMsg(text, isMe) {
    const div = document.createElement('div');
    div.className = 'chat-bubble ' + (isMe ? 'me' : 'other');
    const meta = document.createElement('div');
    meta.className = 'chat-meta';
    const now = new Date();
    const hm = `${String(now.getHours()).padStart(2, '0')}.${String(now.getMinutes()).padStart(2, '0')}`;
    meta.textContent = `${isMe ? 'Anda' : 'Asisten AI JusTips'} · ${hm}`;
    const body = document.createElement('div');
    body.textContent = text;
    div.appendChild(meta);
    div.appendChild(body);
    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
  }

  async function sendText(text) {
    if (!text.trim()) return;
    appendMsg(text, true);
    input.value = '';
    const res = await fetch(form.action, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-CSRFToken': getCsrfToken(),
      },
      body: JSON.stringify({ message: text }),
    });
    if (res.ok) {
      const data = await res.json();
      appendMsg(data.reply || 'Maaf, saya belum memahami pertanyaan tersebut.', false);
    }
  }

  form.addEventListener('submit', (e) => {
    e.preventDefault();
    sendText(input.value);
  });

  document.querySelectorAll('.js-quick-prompt').forEach((btn) => {
    btn.addEventListener('click', () => sendText(btn.textContent || ''));
  });
}

/* --------------------------------------------------------------------------
   8. Pratinjau Kartu Toko Real-time (Wizard Daftar Vendor Langkah 2)
   -------------------------------------------------------------------------- */
function initVendorPreview() {
  const nameIn = document.getElementById('vw-store-name');
  if (!nameIn) return;

  const countryIn = document.getElementById('vw-country');
  const cityIn = document.getElementById('vw-city');
  const descIn = document.getElementById('vw-desc');
  const estIn = document.getElementById('vw-estimate');

  const prevName = document.getElementById('prev-store-name');
  const prevLoc = document.getElementById('prev-store-loc');
  const prevDesc = document.getElementById('prev-store-desc');
  const prevEst = document.getElementById('prev-store-est');
  const prevAvatar = document.getElementById('prev-store-avatar');

  function update() {
    const nm = nameIn.value.trim() || 'Nama Toko Anda';
    if (prevName) prevName.textContent = nm;
    if (prevLoc) prevLoc.textContent = `${cityIn?.value.trim() || 'Kota'}, ${countryIn?.value || 'Jepang'} · WNI`;
    if (prevDesc) prevDesc.textContent = descIn?.value.trim() || 'Deskripsi singkat toko Anda.';
    if (prevEst) prevEst.textContent = `Estimasi kirim ${estIn?.value || '7–14 hari'}`;
    if (prevAvatar) {
      const parts = nm.split(/\s+/).filter(Boolean);
      const init = parts.length >= 2 ? (parts[0][0] + parts[1][0]).toUpperCase() : nm.slice(0, 2).toUpperCase();
      prevAvatar.textContent = init;
      const checkedColor = document.querySelector('input[name="logo_color"]:checked');
      if (checkedColor) prevAvatar.style.backgroundColor = checkedColor.value;
    }
  }

  [nameIn, countryIn, cityIn, descIn, estIn].forEach((el) => {
    el?.addEventListener('input', update);
    el?.addEventListener('change', update);
  });
  document.querySelectorAll('input[name="logo_color"]').forEach((r) => r.addEventListener('change', update));
  update();
}
