/* ============================================================
   NexShop — Main JavaScript
   Features: navbar scroll, alerts, scroll animations,
   qty controls, image preview, toast notifications,
   cart badge live update, mobile sidebar, back-to-top
   ============================================================ */

'use strict';

// ── Toast notification system ─────────────────────────────
window.NexToast = (function () {
  let container;

  function init() {
    container = document.getElementById('toast-container');
    if (!container) {
      container = document.createElement('div');
      container.id = 'toast-container';
      container.style.cssText =
        'position:fixed;top:84px;right:20px;z-index:10000;display:flex;flex-direction:column;gap:10px;max-width:340px;';
      document.body.appendChild(container);
    }
  }

  function show(message, type = 'success', duration = 3800) {
    init();
    const colours = {
      success : { bg: 'rgba(0,229,160,0.12)', border: 'rgba(0,229,160,0.35)', text: '#00e5a0', icon: '✓' },
      danger  : { bg: 'rgba(255,79,106,0.12)', border: 'rgba(255,79,106,0.35)', text: '#ff4f6a', icon: '✕' },
      warning : { bg: 'rgba(255,180,67,0.12)', border: 'rgba(255,180,67,0.35)', text: '#ffb443', icon: '!' },
      info    : { bg: 'rgba(77,184,255,0.12)',  border: 'rgba(77,184,255,0.35)',  text: '#4db8ff', icon: 'i' },
    };
    const c = colours[type] || colours.info;

    const toast = document.createElement('div');
    toast.style.cssText = `
      display:flex;align-items:center;gap:12px;
      padding:12px 16px;border-radius:12px;
      background:${c.bg};border:1px solid ${c.border};
      backdrop-filter:blur(12px);
      font-size:.85rem;font-family:'DM Sans',sans-serif;
      color:var(--text-primary,#f0f2f7);
      box-shadow:0 4px 20px rgba(0,0,0,.35);
      animation:slideInRight .3s ease;
      transition:opacity .3s ease,transform .3s ease;
    `;
    toast.innerHTML = `
      <span style="width:22px;height:22px;border-radius:50%;background:${c.bg};
        border:1px solid ${c.border};color:${c.text};display:flex;
        align-items:center;justify-content:center;font-weight:700;
        font-size:.7rem;flex-shrink:0;">${c.icon}</span>
      <span style="flex:1;">${message}</span>
      <button onclick="this.parentElement.remove()"
        style="background:none;border:none;color:var(--text-secondary,#8b92a8);
        cursor:pointer;font-size:1rem;line-height:1;padding:0;">×</button>
    `;
    container.appendChild(toast);

    setTimeout(() => {
      toast.style.opacity = '0';
      toast.style.transform = 'translateX(20px)';
      setTimeout(() => toast.remove(), 320);
    }, duration);
  }

  return { show };
})();

// ── keyframe injection ────────────────────────────────────
(function injectKeyframes() {
  if (document.getElementById('nexshop-keyframes')) return;
  const style = document.createElement('style');
  style.id = 'nexshop-keyframes';
  style.textContent = `
    @keyframes slideInRight {
      from { opacity:0; transform:translateX(30px); }
      to   { opacity:1; transform:translateX(0); }
    }
    @keyframes fadeInUp {
      from { opacity:0; transform:translateY(20px); }
      to   { opacity:1; transform:translateY(0); }
    }
  `;
  document.head.appendChild(style);
})();

document.addEventListener('DOMContentLoaded', function () {

  // ── Navbar scroll effect ──────────────────────────────────
  const nav = document.getElementById('mainNav');
  if (nav) {
    const onScroll = () => nav.classList.toggle('scrolled', window.scrollY > 40);
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  // ── Convert server flash alerts → toasts ─────────────────
  document.querySelectorAll('.flash-container .alert').forEach(alert => {
    const type = alert.classList.contains('alert-success')  ? 'success'
               : alert.classList.contains('alert-danger')   ? 'danger'
               : alert.classList.contains('alert-warning')  ? 'warning'
               : 'info';
    const msg  = alert.innerText.replace('×', '').trim();
    NexToast.show(msg, type);
    alert.remove();
  });

  // ── Scroll-reveal animations ──────────────────────────────
  const animEls = document.querySelectorAll('.fade-in-up');
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(e => {
        if (e.isIntersecting) {
          e.target.style.animationPlayState = 'running';
          observer.unobserve(e.target);
        }
      });
    }, { threshold: 0.08, rootMargin: '0px 0px -40px 0px' });
    animEls.forEach(el => {
      el.style.animationPlayState = 'paused';
      observer.observe(el);
    });
  } else {
    animEls.forEach(el => el.style.opacity = '1');
  }

  // ── Quantity +/− buttons ──────────────────────────────────
  document.querySelectorAll('.qty-btn').forEach(btn => {
    btn.addEventListener('click', function () {
      const input = document.getElementById(this.dataset.target || 'qty');
      if (!input) return;
      const min = parseInt(input.min) || 1;
      const max = parseInt(input.max) || 999;
      let val = parseInt(input.value) || min;
      val += this.dataset.dir === 'up' ? 1 : -1;
      input.value = Math.max(min, Math.min(max, val));
    });
  });

  // Clamp on direct type
  document.querySelectorAll('input[type="number"][min]').forEach(input => {
    input.addEventListener('change', function () {
      const min = parseInt(this.min) || 0;
      const max = parseInt(this.max) || Infinity;
      this.value = Math.max(min, Math.min(max, parseInt(this.value) || min));
    });
  });

  // ── Image preview for file inputs ────────────────────────
  document.querySelectorAll('input[type="file"][accept*="image"]').forEach(input => {
    input.addEventListener('change', function () {
      const file = this.files[0];
      if (!file) return;
      let wrap   = this.closest('.upload-preview-wrap') || this.parentElement;
      let preview = wrap.querySelector('.img-preview');
      if (!preview) {
        preview = document.createElement('img');
        preview.className = 'img-preview mt-2';
        preview.style.cssText =
          'max-height:130px;border-radius:10px;border:1px solid var(--border);display:block;';
        wrap.appendChild(preview);
      }
      preview.src = URL.createObjectURL(file);
    });
  });

  // ── Cart quantity auto-submit (cart page) ─────────────────
  document.querySelectorAll('.cart-qty-input').forEach(input => {
    let timer;
    input.addEventListener('input', function () {
      clearTimeout(timer);
      timer = setTimeout(() => this.closest('form').submit(), 600);
    });
  });

  // ── Delete confirmations ──────────────────────────────────
  document.querySelectorAll('[data-confirm]').forEach(el => {
    el.addEventListener('click', function (e) {
      if (!confirm(this.dataset.confirm || 'Are you sure?')) e.preventDefault();
    });
  });

  // ── Mobile admin sidebar toggle ───────────────────────────
  const sidebarToggle = document.getElementById('sidebarToggle');
  const sidebar       = document.getElementById('adminSidebar');
  if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener('click', () => {
      sidebar.classList.toggle('sidebar-open');
    });
    document.addEventListener('click', e => {
      if (!sidebar.contains(e.target) && !sidebarToggle.contains(e.target)) {
        sidebar.classList.remove('sidebar-open');
      }
    });
  }

  // ── Back to top button ────────────────────────────────────
  const btt = document.createElement('button');
  btt.id = 'backToTop';
  btt.innerHTML = '<i class="bi bi-arrow-up"></i>';
  btt.style.cssText = `
    position:fixed;bottom:28px;right:28px;z-index:999;
    width:42px;height:42px;border-radius:50%;
    background:var(--accent,#00e5a0);color:#0d0f14;
    border:none;font-size:1rem;cursor:pointer;
    display:none;align-items:center;justify-content:center;
    box-shadow:0 4px 16px rgba(0,229,160,.35);
    transition:all .25s ease;
  `;
  document.body.appendChild(btt);
  window.addEventListener('scroll', () => {
    btt.style.display = window.scrollY > 400 ? 'flex' : 'none';
  }, { passive: true });
  btt.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));

  // ── Live search debounce (search bar) ────────────────────
  const searchInput = document.querySelector('.search-input');
  if (searchInput) {
    let searchTimer;
    searchInput.addEventListener('input', function () {
      clearTimeout(searchTimer);
      const q = this.value.trim();
      if (q.length < 2) return;
      searchTimer = setTimeout(() => {
        // Visual feedback only — full submit on Enter/button
        this.style.borderColor = 'var(--border-accent)';
      }, 350);
    });
  }

  // ── Smooth anchor scrolling ───────────────────────────────
  document.querySelectorAll('a[href^="#"]').forEach(a => {
    a.addEventListener('click', function (e) {
      const target = document.querySelector(this.getAttribute('href'));
      if (!target) return;
      e.preventDefault();
      const offset = 80; // navbar height
      window.scrollTo({ top: target.getBoundingClientRect().top + window.scrollY - offset, behavior: 'smooth' });
    });
  });

  // ── Table row clickable (admin) ───────────────────────────
  document.querySelectorAll('tr[data-href]').forEach(row => {
    row.style.cursor = 'pointer';
    row.addEventListener('click', function (e) {
      if (e.target.closest('a,button,form,input,select')) return;
      window.location.href = this.dataset.href;
    });
  });

  // ── Copy-to-clipboard helper ──────────────────────────────
  document.querySelectorAll('[data-copy]').forEach(btn => {
    btn.addEventListener('click', function () {
      navigator.clipboard.writeText(this.dataset.copy).then(() => {
        NexToast.show('Copied to clipboard!', 'success', 2000);
      });
    });
  });

  // ── Stat counter animation (admin dashboard) ──────────────
  document.querySelectorAll('.stat-value[data-count]').forEach(el => {
    const target  = parseFloat(el.dataset.count);
    const prefix  = el.dataset.prefix || '';
    const suffix  = el.dataset.suffix || '';
    const isFloat = el.dataset.float === 'true';
    const duration = 1200;
    const start   = performance.now();

    function tick(now) {
      const elapsed  = now - start;
      const progress = Math.min(elapsed / duration, 1);
      const eased    = 1 - Math.pow(1 - progress, 3);
      const current  = target * eased;
      el.textContent = prefix + (isFloat ? current.toFixed(2) : Math.round(current)) + suffix;
      if (progress < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
  });

});
