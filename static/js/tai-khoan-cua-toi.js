// ═════════════════════════════════════════════════════════════════════════════
// TAI-KHOAN-CUA-TOI.JS
// -----------------------------------------------------------------------------
// File này điều khiển toàn bộ tương tác ở trang "Tài khoản của tôi":
// - Điều hướng tab
// - Refresh AI coach (manual + auto)
// - Quản lý ví (nạp/rút), hiển thị giao dịch
// - Cập nhật hồ sơ/ngân hàng, gửi yêu cầu xóa tài khoản
// ═════════════════════════════════════════════════════════════════════════════

// ---- TAB NAVIGATION + AI TAB HOOK -------------------------------------------
let aiCoachIntervalId = null;
let aiCoachFetchInFlight = false;

function stopAICoachAutoRefresh() {
  if (aiCoachIntervalId) {
    clearInterval(aiCoachIntervalId);
    aiCoachIntervalId = null;
  }
}

function startAICoachAutoRefresh() {
  stopAICoachAutoRefresh();
  aiCoachIntervalId = setInterval(() => {
    if (document.visibilityState !== 'visible') return;
    const panel = document.getElementById('tab-ai-coach');
    if (!panel?.classList.contains('active')) return;
    refreshAICoach({ silent: true });
  }, 60000);
}

function onAiCoachTabActivated() {
  startAICoachAutoRefresh();
  refreshAICoach({ silent: true });
}

function switchTab(tabName) {
  document.querySelectorAll('.pnav-link[data-tab]').forEach(l => l.classList.remove('active'));
  document.querySelectorAll('.tab-panel').forEach(p => p.classList.remove('active'));
  const link = document.querySelector(`.pnav-link[data-tab="${tabName}"]`);
  const panel = document.getElementById(`tab-${tabName}`);
  if (link) link.classList.add('active');
  if (panel) panel.classList.add('active');
  history.replaceState(null, '', `#${tabName}`);
  // Cập nhật label trigger và đóng dropdown mobile
  const trigger = document.getElementById('pnav-trigger');
  const label   = document.getElementById('pnav-trigger-label');
  if (label && link) label.textContent = link.textContent.trim();
  if (trigger) {
    trigger.classList.remove('open');
    document.getElementById('profile-nav')?.classList.remove('open');
  }

  if (tabName === 'ai-coach') {
    onAiCoachTabActivated();
  } else {
    stopAICoachAutoRefresh();
  }
}

document.querySelectorAll('.pnav-link[data-tab]').forEach(link => {
  link.addEventListener('click', e => {
    e.preventDefault();
    switchTab(link.dataset.tab);
  });
});

// Open tab from URL hash
const hash = location.hash.replace('#', '');
const validTabs = ['courses', 'roadmap', 'rank-eval', 'home-study', 'my-courses', 'ai-coach', 'wallet', 'profile', 'security'];
if (hash && validTabs.includes(hash)) {
  switchTab(hash);
}

function escapeHtml(s) {
  return String(s || '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

function renderCoachMessage(text) {
  return escapeHtml(text).replaceAll('\n', '<br>');
}

function getCoachModeLabel(source) {
  if (source === 'claude') return 'Claude Mode';
  if (source === 'gemini') return 'Gemini Mode';
  return 'Internal/Free Mode';
}

function getCoachSourceLabel(source) {
  if (source === 'claude') return 'Claude';
  if (source === 'gemini') return 'Gemini';
  return 'AI nội bộ';
}

async function refreshAICoach(options = {}) {
  // Luồng:
  // 1) Gọi /api/ai/personalization
  // 2) Cập nhật khối coach message/source/status
  // 3) Chống gọi trùng bằng cờ aiCoachFetchInFlight
  const silent = options.silent === true;
  const btn = document.getElementById('ai-refresh-btn');
  const titleEl = document.getElementById('ai-coach-title');
  const textEl = document.getElementById('ai-coach-text');
  const sourceEl = document.getElementById('ai-coach-source');
  const statusEl = document.getElementById('ai-coach-status');
  const reminderTitleEl = document.getElementById('ai-reminder-title');
  const reminderMsgEl = document.getElementById('ai-reminder-message');
  const planProgressTextEl = document.getElementById('ai-plan-progress-text');
  const planProgressFillEl = document.getElementById('ai-plan-progress-fill');
  const planLessonLinkEl = document.getElementById('ai-plan-lesson-link');
  if (!textEl || !sourceEl || !statusEl) return;
  if (aiCoachFetchInFlight) return;

  aiCoachFetchInFlight = true;
  const orig = btn ? btn.textContent : '';

  if (!silent && btn) {
    btn.textContent = '⏳ Đang làm mới...';
    btn.disabled = true;
  }
  if (!silent) {
    statusEl.className = 'ai-coach-status';
    statusEl.textContent = '';
  }

  try {
    const res = await fetch('/api/ai/personalization');
    const payload = await res.json();
    if (!payload.success || !payload.data) throw new Error('No data');

    const profile = payload.data;
    if (titleEl) {
      titleEl.textContent = `✨ AI Coach (${getCoachModeLabel(profile.coach_source)})`;
    }
    textEl.innerHTML = renderCoachMessage(profile.coach_message || 'Chưa có phản hồi mới.');
    const modelPart = profile.coach_model ? ` • Model: ${profile.coach_model}` : '';
    const latPart = profile.coach_latency_ms !== undefined ? ` • Thời gian: ${profile.coach_latency_ms} ms` : '';
    sourceEl.textContent = `Nguồn phản hồi: ${getCoachSourceLabel(profile.coach_source)}${modelPart}${latPart}`;
    // Nhắc học chủ động từ AI (dựa trên mức độ inactivity/risk).
    if (profile.reminder && reminderTitleEl && reminderMsgEl) {
      reminderTitleEl.textContent = profile.reminder.title || '🔔 Nhắc học từ AI';
      reminderMsgEl.textContent = profile.reminder.message || '';
    }
    // Đồng bộ nhanh tiến độ kế hoạch 3 ngày gần nhất trên tab AI.
    if (planProgressTextEl && planProgressFillEl) {
      const p = profile.latest_study_plan || {};
      const total = Number(p.total_days || 0);
      const done = Number(p.completed_days || 0);
      const pct = Number(p.progress_pct || 0);
      const lessonId = Number(p.lesson_id || 0);
      if (total > 0) {
        planProgressTextEl.textContent = `${done}/${total} ngày (${pct}%) • Điểm lần tạo: ${Number(p.score_pct || 0)}%`;
        planProgressFillEl.style.width = `${Math.max(0, Math.min(100, pct))}%`;
        if (planLessonLinkEl && lessonId > 0) {
          planLessonLinkEl.href = `/xem-bai-hoc/${lessonId}?from=ai-plan`;
          planLessonLinkEl.style.opacity = '1';
          planLessonLinkEl.style.pointerEvents = 'auto';
        }
      } else {
        planProgressTextEl.textContent = 'Chưa có kế hoạch 3 ngày nào. Hãy làm quiz trong bài học để AI tạo kế hoạch đầu tiên.';
        planProgressFillEl.style.width = '0%';
        if (planLessonLinkEl) {
          planLessonLinkEl.href = '#';
          planLessonLinkEl.style.opacity = '.55';
          planLessonLinkEl.style.pointerEvents = 'none';
        }
      }
    }
    if (silent) {
      statusEl.className = 'ai-coach-status success';
      const t = new Date();
      const timeStr = t.toLocaleTimeString('vi-VN', { hour: '2-digit', minute: '2-digit' });
      statusEl.textContent = `Đã đồng bộ tự động lúc ${timeStr}.`;
    } else {
      statusEl.className = 'ai-coach-status success';
      statusEl.textContent = 'Đã cập nhật phản hồi mới.';
    }
  } catch {
    if (silent) {
      statusEl.className = 'ai-coach-status';
      statusEl.textContent = '';
    } else {
      statusEl.className = 'ai-coach-status error';
      statusEl.textContent = 'Không thể làm mới phản hồi lúc này. Vui lòng thử lại.';
    }
  } finally {
    aiCoachFetchInFlight = false;
    if (btn) {
      btn.textContent = orig;
      btn.disabled = false;
    }
  }
}

document.addEventListener('visibilitychange', () => {
  if (document.visibilityState !== 'visible') return;
  const panel = document.getElementById('tab-ai-coach');
  if (!panel?.classList.contains('active')) return;
  refreshAICoach({ silent: true });
});

// ---- MOBILE SIDEBAR DROPDOWN ------------------------------------------------
function togglePnavMobile() {
  const trigger = document.getElementById('pnav-trigger');
  const nav     = document.getElementById('profile-nav');
  if (!trigger || !nav) return;
  const isOpen = nav.classList.contains('open');
  trigger.classList.toggle('open', !isOpen);
  nav.classList.toggle('open', !isOpen);
}

// Đóng dropdown khi click bên ngoài
document.addEventListener('click', e => {
  const sidebar = document.querySelector('.profile-sidebar');
  if (sidebar && !sidebar.contains(e.target)) {
    document.getElementById('pnav-trigger')?.classList.remove('open');
    document.getElementById('profile-nav')?.classList.remove('open');
  }
});

// ---- UI HELPERS: progress animation -----------------------------------------
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.progress-fill').forEach(bar => {
    const w = bar.style.width;
    bar.style.width = '0%';
    setTimeout(() => { bar.style.width = w; }, 300);
  });
});

// ---- PROFILE UPDATE ----------------------------------------------------------
document.getElementById('profile-form')?.addEventListener('submit', async e => {
  e.preventDefault();
  const btn = e.target.querySelector('button[type=submit]');
  const orig = btn.textContent;
  btn.textContent = '⏳ Đang lưu...'; btn.disabled = true;
  try {
    const res = await fetch('/update-profile', { method: 'POST', body: new FormData(e.target) });
    const data = await res.json();
    showFormMsg('profile-msg', data.message, data.success ? 'success' : 'error');
    if (data.success) {
      showToast(data.message || 'Cập nhật thành công!', 'success');
      if (data.data) {
        const heroName = document.querySelector('.profile-hero-info h1');
        const heroEmail = document.querySelector('.profile-hero-info p');
        const heroAvatar = document.querySelector('.profile-avatar-big');
        if (heroName && data.data.name) heroName.textContent = data.data.name;
        if (heroEmail && data.data.email) heroEmail.textContent = data.data.email;
        if (heroAvatar && data.data.name) heroAvatar.textContent = data.data.name.trim().charAt(0).toUpperCase();
        const secEmail = document.querySelector('#tab-security .security-item:nth-child(2) p');
        if (secEmail && data.data.email) secEmail.textContent = data.data.email;
      }
    }
  } catch { showFormMsg('profile-msg', 'Có lỗi xảy ra.', 'error'); }
  btn.textContent = orig; btn.disabled = false;
});

// ══════════════════════════════════════════
// WALLET FUNCTIONS
// ══════════════════════════════════════════

// ══════════════════════════════════════════
// DEPOSIT — QR FLOW
// ══════════════════════════════════════════

// Số TK nhận tiền (Admin)
const BANK_ID   = 'VCB';       // mã ngân hàng VietQR (Vietcombank = VCB)
const BANK_ACCT = '1025271630';
const BANK_NAME = 'DO HUU TRI';
const BANK_TEMPLATE = 'compact2';

function openDepositModal(preAmount) {
  document.getElementById('deposit-step-1').style.display = '';
  document.getElementById('deposit-step-2').style.display = 'none';
  document.getElementById('deposit-amount').value = preAmount || '';
  document.getElementById('deposit-step1-msg').innerHTML = '';
  openModal('deposit-modal');
}

function setDepositAmount(v) {
  document.getElementById('deposit-amount').value = v;
}

function showDepositQR() {
  const raw = document.getElementById('deposit-amount').value;
  const amount = parseInt(raw, 10);
  if (!amount || amount < 10000) {
    showFormMsg('deposit-step1-msg', 'Vui lòng nhập số tiền tối thiểu 10.000₫.', 'error');
    return;
  }
  if (amount > 50000000) {
    showFormMsg('deposit-step1-msg', 'Số tiền tối đa là 50.000.000₫.', 'error');
    return;
  }
  // Tạo mã nội dung chuyển khoản duy nhất
  const ref = `EDU${Date.now().toString().slice(-8)}`;
  const fmtAmt = new Intl.NumberFormat('vi-VN').format(amount);

  // VietQR URL
  const qrUrl = `https://img.vietqr.io/image/${BANK_ID}-${BANK_ACCT}-${BANK_TEMPLATE}.png?amount=${amount}&addInfo=${encodeURIComponent(ref)}&accountName=${encodeURIComponent(BANK_NAME)}`;

  document.getElementById('deposit-qr-img').src = qrUrl;
  document.getElementById('deposit-qr-amount').textContent = fmtAmt + '₫';
  document.getElementById('deposit-qr-ref').textContent = ref;
  document.getElementById('deposit-bank-name').textContent = 'Vietcombank';
  document.getElementById('deposit-bank-acct').textContent = BANK_ACCT;
  document.getElementById('deposit-bank-owner').textContent = BANK_NAME;

  document.getElementById('deposit-step-1').style.display = 'none';
  document.getElementById('deposit-step-2').style.display = '';

  // Lưu lại để dùng khi confirm
  document.getElementById('deposit-step-2').dataset.amount = amount;
  document.getElementById('deposit-step-2').dataset.ref = ref;
}

function backToDepositStep1() {
  document.getElementById('deposit-step-1').style.display = '';
  document.getElementById('deposit-step-2').style.display = 'none';
}

function copyDepositRef() {
  const ref = document.getElementById('deposit-qr-ref').textContent;
  navigator.clipboard?.writeText(ref).then(() => showToast('Đã copy nội dung chuyển khoản!', 'success'));
}

async function confirmDepositDone() {
  const step2 = document.getElementById('deposit-step-2');
  const amount = parseFloat(step2.dataset.amount);
  const ref    = step2.dataset.ref;

  const btn = document.querySelector('#deposit-modal .btn-primary[onclick="confirmDepositDone()"]');
  const orig = btn.textContent;
  btn.textContent = '⏳ Đang gửi...'; btn.disabled = true;

  try {
    const fd = new FormData();
    fd.append('amount', amount);
    fd.append('transfer_content', ref);
    fd.append('bank_name', 'Vietcombank');
    const res  = await fetch('/wallet/deposit-request', { method: 'POST', body: fd });
    const data = await res.json();

    if (data.success) {
      showToast('Yêu cầu nạp tiền đã gửi! Admin sẽ xác nhận trong vòng 24h.', 'success');
      setTimeout(() => closeModal('deposit-modal'), 1600);
    } else {
      showToast(data.message || 'Có lỗi xảy ra.', 'error');
    }
  } catch {
    showToast('Không thể kết nối server.', 'error');
  }
  btn.textContent = orig; btn.disabled = false;
}

// ══════════════════════════════════════════
// WITHDRAW — FEE 10%
// ══════════════════════════════════════════

function openWithdrawModal() {
  // Lấy số dư hiện tại từ DOM
  const balEl = document.querySelector('.wallet-balance-amount');
  const balText = balEl ? balEl.textContent.replace(/[₫,.]/g, '') : '0';
  document.getElementById('withdraw-balance-display').textContent = balEl ? balEl.textContent : '--';
  document.getElementById('withdraw-amount').value = '';
  document.getElementById('withdraw-fee-box').style.display = 'none';
  document.getElementById('withdraw-msg').innerHTML = '';
  openModal('withdraw-modal');
}

function calcWithdrawFee() {
  const raw    = document.getElementById('withdraw-amount').value;
  const amount = parseFloat(raw);
  const box    = document.getElementById('withdraw-fee-box');
  if (!amount || amount <= 0) { box.style.display = 'none'; return; }

  const fee     = Math.round(amount * 0.10);
  const receive = amount - fee;
  const fmt     = v => new Intl.NumberFormat('vi-VN').format(v) + '₫';

  document.getElementById('fee-requested').textContent = fmt(amount);
  document.getElementById('fee-charge').textContent    = '−' + fmt(fee);
  document.getElementById('fee-receive').textContent   = fmt(receive);
  box.style.display = '';
}

async function submitWithdraw() {
  const amount = parseFloat(document.getElementById('withdraw-amount').value);
  if (!amount || amount < 100000) {
    showFormMsg('withdraw-msg', 'Số tiền rút tối thiểu là 100.000₫.', 'error');
    return;
  }

  const btn  = document.getElementById('withdraw-submit-btn');
  const orig = btn.textContent;
  btn.textContent = '⏳ Đang xử lý...'; btn.disabled = true;

  try {
    const fd = new FormData();
    fd.append('amount', amount);
    const res  = await fetch('/wallet/withdraw-request', { method: 'POST', body: fd });
    const data = await res.json();

    if (data.success) {
      showFormMsg('withdraw-msg', data.message, 'success');
      showToast(data.message, 'success');
      updateBalanceDisplay(data.new_balance);
      const fee     = Math.round(amount * 0.10);
      const receive = amount - fee;
      addTxnToList('withdraw', amount, `Rút tiền (thực nhận ${new Intl.NumberFormat('vi-VN').format(receive)}₫)`);
      setTimeout(() => closeModal('withdraw-modal'), 1800);
    } else {
      showFormMsg('withdraw-msg', data.message, 'error');
    }
  } catch {
    showFormMsg('withdraw-msg', 'Có lỗi xảy ra. Vui lòng thử lại.', 'error');
  }
  btn.textContent = orig; btn.disabled = false;
}

// ── Helper: cập nhật số dư trên UI ──
function updateBalanceDisplay(newBalance) {
  if (newBalance === undefined) return;
  const fmt = new Intl.NumberFormat('vi-VN').format(newBalance) + '₫';
  document.querySelectorAll('.wallet-balance-amount, #wallet-balance-display, .wallet-hero-amount').forEach(el => {
    el.textContent = fmt;
  });
}

function addTxnToList(type, amount, desc) {
  const list = document.querySelector('.txn-list');
  if (!list) return;
  const icons  = { deposit: '⬇️', withdraw: '⬆️' };
  const cls    = type === 'deposit' ? 'txn-in' : 'txn-out';
  const sign   = type === 'deposit' ? '+' : '-';
  const amtCls = type === 'deposit' ? 'txn-amount-in' : 'txn-amount-out';
  const now    = new Date().toISOString().slice(0,16).replace('T',' ');
  const fmt    = new Intl.NumberFormat('vi-VN').format(amount);
  const el     = document.createElement('div');
  el.className = 'txn-item';
  el.innerHTML = `
    <div class="txn-icon ${cls}">${icons[type] || '↔️'}</div>
    <div class="txn-body">
      <div class="txn-desc">${desc || ''}</div>
      <div class="txn-date">${now}</div>
    </div>
    <div class="txn-amount ${amtCls}">${sign}${fmt}₫</div>`;
  list.prepend(el);
}

// ══════════════════════════════════════════
// CREATE COURSE
// ══════════════════════════════════════════

function openCreateModal() {
  document.getElementById('create-course-form')?.reset();
  document.getElementById('create-course-msg').innerHTML = '';
  openModal('create-course-modal');
}

document.getElementById('create-course-form')?.addEventListener('submit', async e => {
  e.preventDefault();
  const btn  = e.target.querySelector('button[type=submit]');
  const orig = btn.textContent;
  btn.textContent = '⏳ Đang tạo...'; btn.disabled = true;

  try {
    const res  = await fetch('/tao-khoa-hoc', { method: 'POST', body: new FormData(e.target) });
    const data = await res.json();
    showFormMsg('create-course-msg', data.message, data.success ? 'success' : 'error');
    if (data.success) {
      showToast(data.message, 'success');
      setTimeout(() => {
        closeModal('create-course-modal');
        location.reload();
      }, 1200);
    }
  } catch {
    showFormMsg('create-course-msg', 'Có lỗi xảy ra.', 'error');
  }
  btn.textContent = orig; btn.disabled = false;
});

// ══════════════════════════════════════════
// DELETE CREATED COURSE
// ══════════════════════════════════════════

async function deleteCreatedCourse(id, title) {
  if (!confirm(`Bạn có chắc muốn xóa khóa học "${title}"?\nHành động này không thể hoàn tác!`)) return;
  try {
    const res  = await fetch(`/xoa-khoa-hoc/${id}`, { method: 'POST' });
    const data = await res.json();
    if (data.success) {
      showToast(data.message, 'success');
      setTimeout(() => location.reload(), 800);
    } else {
      showToast(data.message, 'error');
    }
  } catch {
    showToast('Có lỗi xảy ra.', 'error');
  }
}

// ══════════════════════════════════════════
// BANK INFO — AJAX submit (tránh redirect)
// ══════════════════════════════════════════
document.getElementById('bank-form')?.addEventListener('submit', async e => {
  e.preventDefault();
  const btn  = e.target.querySelector('button[type=submit]');
  const orig = btn.textContent;
  btn.textContent = '⏳ Đang lưu...'; btn.disabled = true;
  try {
    const res  = await fetch('/update-bank-info', { method: 'POST', body: new FormData(e.target) });
    const data = await res.json();
    showFormMsg('bank-msg', data.message, data.success ? 'success' : 'error');
    if (data.success) showToast('Cập nhật thông tin ngân hàng thành công!', 'success');
  } catch {
    showFormMsg('bank-msg', 'Có lỗi xảy ra. Vui lòng thử lại.', 'error');
  }
  btn.textContent = orig; btn.disabled = false;
});

// ══════════════════════════════════════════
// CLEAR TRANSACTION HISTORY
// ══════════════════════════════════════════
async function clearTxnHistory() {
  if (!confirm('Bạn có chắc muốn xóa toàn bộ lịch sử giao dịch? Hành động này không thể hoàn tác!')) return;
  const btn = document.getElementById('clear-txn-btn');
  if (btn) { btn.textContent = '⏳ Đang xóa...'; btn.disabled = true; }
  try {
    const res  = await fetch('/wallet/clear-history', { method: 'POST' });
    const data = await res.json();
    if (data.success) {
      showToast('Đã xóa toàn bộ lịch sử giao dịch!', 'success');
      const txnList = document.querySelector('.txn-list');
      if (txnList) {
        txnList.outerHTML = `<div class="empty-courses" style="padding:40px 0;">
          <div class="empty-icon">💸</div>
          <h3>Chưa có giao dịch nào</h3>
          <p>Nạp tiền để bắt đầu mua khóa học!</p>
        </div>`;
      }
      if (btn) btn.remove();
    } else {
      showToast(data.message || 'Có lỗi xảy ra.', 'error');
      if (btn) { btn.textContent = '🗑 Xóa lịch sử'; btn.disabled = false; }
    }
  } catch {
    showToast('Không thể kết nối server.', 'error');
    if (btn) { btn.textContent = '🗑 Xóa lịch sử'; btn.disabled = false; }
  }
}

// ══════════════════════════════════════════
// DELETE ACCOUNT REQUEST
// ══════════════════════════════════════════
function openDeleteAccountModal() {
  document.getElementById('delete-reason').value = '';
  document.getElementById('delete-account-msg').innerHTML = '';
  document.getElementById('delete-account-msg').className = 'form-message';
  openModal('delete-account-modal');
}

async function submitDeleteAccount() {
  const reason = document.getElementById('delete-reason').value.trim();
  if (!reason) {
    showFormMsg('delete-account-msg', 'Vui lòng nhập lý do xóa tài khoản.', 'error');
    return;
  }
  const btn  = document.getElementById('delete-account-btn');
  const orig = btn.textContent;
  btn.textContent = '⏳ Đang gửi...'; btn.disabled = true;
  try {
    const fd = new FormData();
    fd.append('reason', reason);
    const res  = await fetch('/request-delete-account', { method: 'POST', body: fd });
    const data = await res.json();
    showFormMsg('delete-account-msg', data.message, data.success ? 'success' : 'error');
    if (data.success) {
      showToast('Yêu cầu xóa tài khoản đã được gửi!', 'success');
      btn.textContent = '✓ Đã gửi yêu cầu';
      // Disable button sau khi gửi thành công
      document.getElementById('delete-account-btn').disabled = true;
    } else {
      btn.textContent = orig; btn.disabled = false;
    }
  } catch {
    showFormMsg('delete-account-msg', 'Có lỗi xảy ra. Vui lòng thử lại.', 'error');
    btn.textContent = orig; btn.disabled = false;
  }
}

// ══════════════════════════════════════════
// RANK UPGRADE, PROGRAMS & HOME STUDY MODE
// ══════════════════════════════════════════
async function upgradeStudentRank() {
  const btn = document.getElementById('btn-upgrade-rank');
  const msgEl = document.getElementById('rank-upgrade-msg');
  if (btn) btn.disabled = true;
  try {
    const res = await fetch('/api/student/upgrade-rank', { method: 'POST' });
    const data = await res.json();
    if (msgEl) {
      msgEl.textContent = data.message || '';
      msgEl.style.color = data.success ? '#15803d' : '#b45309';
    }
    showToast(data.message || 'Đã kiểm tra nâng hạng.', data.success ? 'success' : 'error');
    if (data.success) setTimeout(() => location.reload(), 900);
  } catch {
    showToast('Không thể nâng hạng lúc này.', 'error');
  } finally {
    if (btn) btn.disabled = false;
  }
}

async function selectTrainingProgram(programId) {
  try {
    const res = await fetch(`/api/programs/select/${programId}`, { method: 'POST' });
    const data = await res.json();
    showToast(data.message || 'Đã chuyển chương trình đào tạo.', data.success ? 'success' : 'error');
    if (data.success) setTimeout(() => location.reload(), 800);
  } catch {
    showToast('Không thể chuyển chương trình đào tạo.', 'error');
  }
}

async function markNotificationsRead() {
  try {
    await fetch('/api/notifications/read', { method: 'POST' });
    showToast('Đã đánh dấu tất cả thông báo đã đọc.', 'success');
  } catch {}
}

async function submitMakeupStudy() {
  try {
    const res = await fetch('/api/ai/makeup-study', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title: 'Học bù cải thiện cảnh báo AI', study_minutes: 20 })
    });
    const data = await res.json();
    showToast(data.message || 'Đã ghi nhận học bù!', data.success ? 'success' : 'error');
    if (data.success) setTimeout(() => location.reload(), 700);
  } catch {
    showToast('Không thể ghi nhận phiên học bù.', 'error');
  }
}

document.getElementById('home-settings-form')?.addEventListener('submit', async (e) => {
  e.preventDefault();
  const goal = document.getElementById('home-goal-minutes')?.value || 45;
  const prefTime = document.getElementById('home-pref-time')?.value || '20:00';
  const enabled = document.getElementById('home-reminder-enabled')?.checked ? 1 : 0;
  try {
    const res = await fetch('/api/home-study/settings', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        daily_goal_minutes: Number(goal),
        preferred_study_time: prefTime,
        home_reminder_enabled: enabled
      })
    });
    const data = await res.json();
    showToast(data.message || 'Đã lưu lịch học ở nhà!', data.success ? 'success' : 'error');
  } catch {
    showToast('Không thể lưu cài đặt học ở nhà.', 'error');
  }
});

async function addHomeTask() {
  const input = document.getElementById('new-home-task-title');
  const title = (input?.value || '').trim();
  if (!title) {
    showToast('Vui lòng nhập tên việc cần làm khi về nhà.', 'error');
    return;
  }
  try {
    const res = await fetch('/api/home-study/task', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title })
    });
    const data = await res.json();
    showToast(data.message || 'Đã thêm nhiệm vụ.', data.success ? 'success' : 'error');
    if (data.success) setTimeout(() => location.reload(), 700);
  } catch {
    showToast('Lỗi kết nối.', 'error');
  }
}

async function completeHomeSession(taskId, title, minutes) {
  try {
    const res = await fetch('/api/home-study/session', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ task_id: taskId, title, study_minutes: minutes })
    });
    const data = await res.json();
    showToast(data.message || 'Đã ghi nhận phiên học ở nhà!', data.success ? 'success' : 'error');
    if (data.success) setTimeout(() => location.reload(), 800);
  } catch {
    showToast('Không thể ghi nhận phiên học ở nhà.', 'error');
  }
}