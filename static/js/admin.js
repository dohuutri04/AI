// ═════════════════════════════════════════════════════════════════════════════
// EDUCONNECT ADMIN JS
// -----------------------------------------------------------------------------
// File này chứa hành vi dùng chung cho toàn bộ trang quản trị:
// - Mở/đóng sidebar mobile
// - Mở/đóng modal và phím tắt ESC
// - Hiển thị toast thông báo thao tác
// - Highlight menu theo route hiện tại
// - Animate các thành phần dashboard (stat number + bar chart)
// ═════════════════════════════════════════════════════════════════════════════

// ---- Sidebar toggle (mobile navigation) -------------------------------------
function toggleSidebar() {
  const sidebar = document.getElementById('admin-sidebar');
  const overlay = document.getElementById('sidebar-overlay');
  if (!sidebar) return;
  sidebar.classList.toggle('open');
  overlay.classList.toggle('open');
  document.body.style.overflow = sidebar.classList.contains('open') ? 'hidden' : '';
}

// ---- Modal helpers (dùng chung cho admin templates) -------------------------
function openModal(id) {
  const el = document.getElementById(id);
  if (el) {
    el.classList.add('open');
    document.body.style.overflow = 'hidden';
  }
}

function closeModal(id) {
  const el = document.getElementById(id);
  if (el) {
    el.classList.remove('open');
    document.body.style.overflow = '';
  }
}

function closeAdminModal(e, id) {
  if (e.target === e.currentTarget) closeModal(id);
}

// Đóng modal bằng phím Escape để thao tác nhanh.
document.addEventListener('keydown', e => {
  if (e.key === 'Escape') {
    document.querySelectorAll('.admin-modal-overlay.open').forEach(m => {
      m.classList.remove('open');
    });
    document.body.style.overflow = '';
  }
});

// ---- Toast system -------------------------------------------------------------
function showAdminToast(msg, type = 'success') {
  const toast = document.getElementById('admin-toast');
  if (!toast) return;
  toast.textContent = msg;
  toast.className = `admin-toast ${type}`;
  requestAnimationFrame(() => {
    requestAnimationFrame(() => toast.classList.add('show'));
  });
  setTimeout(() => toast.classList.remove('show'), 3200);
}

// ---- Dashboard bootstrapping on DOM ready ------------------------------------
document.addEventListener('DOMContentLoaded', () => {
  // Highlight active nav based on current path
  const path = window.location.pathname;
  document.querySelectorAll('.sidebar-link').forEach(link => {
    if (link.getAttribute('href') === path) {
      link.classList.add('active');
    }
  });

  // Animate stat numbers
  document.querySelectorAll('.dsc-num[data-count]').forEach(el => {
    const target = parseInt(el.dataset.count);
    const suffix = el.dataset.suffix || '';
    let current = 0;
    const step = target / 50;
    const timer = setInterval(() => {
      current = Math.min(current + step, target);
      el.textContent = Math.floor(current).toLocaleString('vi-VN') + suffix;
      if (current >= target) clearInterval(timer);
    }, 20);
  });

  // Bar chart animation on load
  document.querySelectorAll('.bar-fill').forEach((bar, i) => {
    const targetH = bar.style.height;
    bar.style.height = '0%';
    bar.style.transition = `height 0.6s ease ${i * 0.08}s`;
    setTimeout(() => { bar.style.height = targetH; }, 100);
  });
});

// ---- AI Engine Switcher (Internal <-> Google Gemini) ------------------------
function syncAdminAiSwitchUI(cfg) {
  if (!cfg) return;
  const isGemini = cfg.active_mode === 'gemini';

  const topBtn = document.getElementById('topbar-ai-toggle-btn');
  if (topBtn) {
    topBtn.dataset.mode = cfg.active_mode;
    topBtn.textContent = isGemini ? '✨ AI: Gemini' : '🤖 AI: Nội bộ';
    topBtn.style.background = isGemini ? '#dcfce7' : '#f1f5f9';
    topBtn.style.color = isGemini ? '#166534' : '#334155';
    topBtn.style.borderColor = isGemini ? '#86efac' : '#cbd5e1';
  }

  const toggleInput = document.getElementById('admin-ai-toggle-input');
  if (toggleInput) toggleInput.checked = isGemini;

  const modeBadge = document.getElementById('admin-ai-mode-badge');
  if (modeBadge) {
    modeBadge.textContent = isGemini
      ? `✨ Đang chạy: AI Gemini (${cfg.gemini_model || 'gemini-3.5-flash-lite'})`
      : '🤖 Đang chạy: AI Nội bộ (Rule-Based)';
    modeBadge.style.background = isGemini ? '#dcfce7' : '#e2e8f0';
    modeBadge.style.color = isGemini ? '#166534' : '#1e293b';
  }

  const keyBadge = document.getElementById('admin-ai-key-badge');
  if (keyBadge) {
    keyBadge.textContent = cfg.has_gemini_key
      ? `🔑 Key Gemini: ${cfg.gemini_key_masked}`
      : '⚠️ Chưa có GEMINI_API_KEY';
    keyBadge.style.background = cfg.has_gemini_key ? '#eff6ff' : '#fef2f2';
    keyBadge.style.color = cfg.has_gemini_key ? '#1d4ed8' : '#b91c1c';
  }

  const modelSel = document.getElementById('admin-gemini-model-select');
  if (modelSel && cfg.gemini_model) {
    modelSel.value = cfg.gemini_model;
  }
}

async function applyAdminAiEngineUpdate(payload) {
  try {
    const res = await fetch('/admin/ai-engine/toggle', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok || !data.success) {
      showAdminToast(data.message || 'Không thể cập nhật chế độ AI.', 'error');
      return null;
    }
    syncAdminAiSwitchUI(data.data);
    showAdminToast(data.message, 'success');
    return data.data;
  } catch {
    showAdminToast('Lỗi kết nối khi đổi chế độ AI.', 'error');
    return null;
  }
}

async function toggleAdminAiEngine(enableGemini) {
  await applyAdminAiEngineUpdate({ ai_mode: enableGemini ? 'gemini' : 'internal' });
}

async function quickToggleAdminAiFromTopbar() {
  const topBtn = document.getElementById('topbar-ai-toggle-btn');
  const current = topBtn?.dataset?.mode || 'internal';
  const next = current === 'gemini' ? 'internal' : 'gemini';
  await applyAdminAiEngineUpdate({ ai_mode: next });
}

async function saveAdminGeminiConfig(e) {
  e.preventDefault();
  const keyEl = document.getElementById('admin-gemini-key-input');
  const modelEl = document.getElementById('admin-gemini-model-select');
  const payload = {
    ai_mode: 'gemini',
    gemini_model: modelEl ? modelEl.value : 'gemini-3.5-flash-lite',
  };
  if (keyEl && keyEl.value.trim()) {
    payload.gemini_api_key = keyEl.value.trim();
  }
  const updated = await applyAdminAiEngineUpdate(payload);
  if (updated && keyEl) {
    keyEl.value = '';
    if (updated.has_gemini_key) {
      keyEl.placeholder = `Đổi GEMINI_API_KEY mới (đã lưu ${updated.gemini_key_masked})`;
    }
  }
}
