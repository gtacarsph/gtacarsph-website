/* ============================================================
   GTACarsPH — PREMIUM CONTENT INTERACTIVE (v1)
   Dark-mode toggle · 3D card tilt · scroll-reveal
   Idempotent. Load after premium-content.css.
   ============================================================ */
(function () {
  'use strict';
  var STORE = 'gtacars-theme';

  function ready(fn) {
    if (document.readyState !== 'loading') { fn(); }
    else { document.addEventListener('DOMContentLoaded', fn); }
  }

  /* ---------- Theme ---------- */
  function currentTheme() {
    try {
      var s = localStorage.getItem(STORE);
      if (s === 'dark' || s === 'light') return s;
    } catch (e) {}
    if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) return 'dark';
    return 'light';
  }
  function applyTheme(t) {
    document.documentElement.setAttribute('data-theme', t);
    try { localStorage.setItem(STORE, t); } catch (e) {}
  }
  function buildToggle() {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'pm-theme-btn';
    b.setAttribute('aria-label', 'Toggle dark mode');
    b.innerHTML = '<i class="fas fa-moon"></i><i class="fas fa-sun"></i>';
    b.addEventListener('click', function () {
      var next = document.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      applyTheme(next);
      // swap dusk glow
      b.style.background = next === 'dark' ? 'rgba(20,32,54,.7)' : 'rgba(255,255,255,.6)';
    });
    return b;
  }
  function installThemeToggle() {
    // Desktop: place before Inquire CTA (inside nav inner right cluster)
    var navInners = document.querySelectorAll('.gt-nav-inner');
    navInners.forEach(function (inner) {
      var inquire = inner.querySelector('.gt-inquire');
      if (!inquire || inquire.parentNode.querySelector('.pm-theme-btn')) return;
      var b = buildToggle();
      inquire.parentNode.insertBefore(b, inquire);
    });
    // Mobile: place inside the mobilebar near the toggle menu button
    var mob = document.querySelector('.gt-mobilebar');
    if (mob && !mob.querySelector('.pm-theme-btn')) {
      var mb = buildToggle();
      var menuBtn = mob.querySelector('[data-drawer-open]');
      if (menuBtn) { mob.insertBefore(mb, menuBtn); }
      else { mob.appendChild(mb); }
    }
    // Fallback: if no premium nav present but a legacy navbar exists, add to it
    if (!document.querySelector('.pm-theme-btn')) {
      var legacy = document.querySelector('.navbar .container, header .container, .topbar .container');
      if (legacy && !legacy.querySelector('.pm-theme-btn')) legacy.appendChild(buildToggle());
    }
  }

  /* ---------- 3D tilt ---------- */
  function initTilt() {
    if (window.matchMedia && window.matchMedia('(hover:none)').matches) return;
    if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    var cards = document.querySelectorAll('.car-card:not(.pm-tilt), .feature-card:not(.pm-tilt), .service-card:not(.pm-tilt)');
    cards.forEach(function (c) {
      c.classList.add('pm-tilt');
      var rx = 0, ry = 0;
      c.addEventListener('mousemove', function (e) {
        var r = c.getBoundingClientRect();
        ry = ((e.clientX - r.left) / r.width - 0.5) * 6;   // rotateY ±3deg
        rx = -(0 - ((e.clientY - r.top) / r.height - 0.5)) * 6; // rotateX
        c.style.transform = 'translateY(-6px) rotateX(' + rx.toFixed(1) + 'deg) rotateY(' + ry.toFixed(1) + 'deg)';
      });
      c.addEventListener('mouseleave', function () {
        c.style.transform = '';
        c.style.transition = 'transform .4s var(--pm-ease, cubic-bezier(.22,1,.36,1))';
        setTimeout(function () { c.style.transition = ''; }, 450);
      });
    });
  }

  /* ---------- Scroll reveal (safe net: force-show after 900ms) ---------- */
  function initReveal() {
    var els = document.querySelectorAll('.pm-reveal:not(.pm-in)');
    if (!els.length) return;
    if (!('IntersectionObserver' in window)) {
      els.forEach(function (el) { el.classList.add('pm-in'); });
      return;
    }
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('pm-in'); obs.unobserve(en.target); }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    els.forEach(function (el) { obs.observe(el); });
    setTimeout(function () {
      document.querySelectorAll('.pm-reveal:not(.pm-in)').forEach(function (el) { el.classList.add('pm-in'); });
    }, 900);
  }

  ready(function () {
    applyTheme(currentTheme());
    installThemeToggle();
    if (!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches)) {
      initTilt();
      initReveal();
    }
  });
})();