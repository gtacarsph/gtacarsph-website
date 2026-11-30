/* ============================================================
   GTACarsPH — PREMIUM NAVIGATION SYSTEM
   Animated indicator · mega menus · mobile drawer · inquire dialog
   Keyboard + focus + reduced-motion + touch aware.
   Load AFTER the nav markup is present. Idempotent (safe re-init).
   ============================================================ */
(function () {
  'use strict';

  var root = 'data-gt-nav';   // attribute on the nav/root element

  function ready(fn) {
    if (document.readyState !== 'loading') { fn(); }
    else { document.addEventListener('DOMContentLoaded', fn); }
  }

  /* ---- Animated active/hover indicator ---- */
  function initIndicator(nav) {
    var row = nav.querySelector('.gt-links');
    var ua = function () {
      var u = document.createElement('span');
      u.className = 'gt-indicator';
      u.setAttribute('aria-hidden', 'true');
      return u;
    };
    var ink = ua();
    row.appendChild(ink);
    // met: '.active' is set by the build generator per-page.
    var active = row.querySelector('.gt-link.active');
    var apply = function (el) {
      if (!el) { ink.style.visibility = 'hidden'; return; }
      var r = el.getBoundingClientRect();
      var or = row.getBoundingClientRect();
      ink.style.visibility = 'visible';
      ink.style.width = r.width + 'px';
      ink.style.transform = 'translateX(' + (r.left - or.left) + 'px)';
    };
    // Hover: move indicator to hovered link; leave: back to active
    row.querySelectorAll('.gt-link').forEach(function (l) {
      l.addEventListener('mouseenter', function () { apply(l); });
    });
    nav.addEventListener('mouseleave', function () { if (!active) { ink.style.visibility = 'hidden'; } else { apply(active); } });
    if (active) apply(active);
    if (!active) { ink.style.visibility = 'hidden'; }
    window.addEventListener('resize', function () { apply(active); });
    return { setActive: apply };
  }

  /* ---- Open/close helpers ---- */
  function closeAllMenus(nav) {
    nav.querySelectorAll('.gt-item.open').forEach(function (i) { i.classList.remove('open'); });
    var bp = document.getElementById('gtBackdrop');
    if (bp) { bp.classList.remove('open'); bp.classList.remove('inquire-blur'); }
    var ip = document.getElementById('gtInquirePanel');
    if (ip) { ip.classList.remove('open'); }
    var dl = document.querySelector('.gt-drawer.open');
    if (dl) { dl.classList.remove('open'); document.body.classList.remove('gt-noscroll'); var t = document.querySelector('.gt-toggle, .gt-drawer, [data-drawer-close]'); }
  }

  function openMenu(item, nav) {
    closeAllMenus(nav);
    item.classList.add('open');
    var bp = document.getElementById('gtBackdrop');
    if (bp) { bp.classList.add('open'); }
  }

  function initMegaMenus(nav) {
    nav.querySelectorAll('.gt-item').forEach(function (item) {
      var link = item.querySelector('.gt-link');
      if (!link || link.getAttribute('data-no-menu') === 'true') return;
      var hasPanel = item.querySelector('.gt-panel');
      // Only hijack the click for items that actually have a mega panel.
      // Links WITHOUT a panel (e.g. "Home") must navigate normally — calling
      // preventDefault() on them froze the Home button.
      if (!hasPanel) return;   // <-- fix: let plain links navigate
      if (hasPanel) { link.setAttribute('aria-haspopup', 'true'); }
      link.setAttribute('aria-expanded', 'false');
      item.querySelectorAll('a').forEach(function (a) {
        a.addEventListener('keydown', function (e) {
          if (e.key === 'Escape') { closeAllMenus(nav); link.focus(); }
        });
      });
    });

    /* ---- Delegated hover (robust) ----
       Instead of per-item mouseenter/mouseleave (which breaks when an open
       mega panel overlaps a neighbouring item), resolve which .gt-item the
       cursor is truly over via closest('.gt-item') on a bubbling mouseover.
       This way moving straight from Buy a Car to Sell a Car opens Sell with
       NO re-hover, even when the wide Buy panel is still open. */
    var hoveredItem = null;
    var openTimer = null, closeTimer = null;
    function clearTimers() {
      if (openTimer) { clearTimeout(openTimer); openTimer = null; }
      if (closeTimer) { clearTimeout(closeTimer); closeTimer = null; }
    }
    function resolveItem(e) {
      var t = e.target;
      if (!t || !t.closest) return null;
      var item = t.closest('.gt-item');
      if (!item) return null;
      if (!item.querySelector('.gt-panel')) return null; // no menu → skip
      return item;
    }
    nav.addEventListener('mouseover', function (e) {
      var item = resolveItem(e);
      if (item) {
        clearTimers();
        if (item !== hoveredItem) {
          hoveredItem = item;
          openTimer = setTimeout(function () { openMenu(item, nav); }, 90);
        }
      }
    });
    nav.addEventListener('mouseleave', function (e) {
      // If the inquire panel is open, the nav must NOT auto-close anything:
      // the panel lives OUTSIDE <nav> and manages its own hover open/close,
      // and leaving the nav toward it crosses a small gap. Closing here would
      // shut the panel while the cursor is still moving into it.
      var ip = document.getElementById('gtInquirePanel');
      if (ip && ip.classList.contains('open')) return;
      closeTimer = setTimeout(function () {
        hoveredItem = null;
        closeAllMenus(nav);
      }, 200);
    });
  }

  /* ---- Inquire dialog ---- */
  function initInquire(nav) {
    var btn = nav.querySelector('.gt-inquire');
    var ip = document.getElementById('gtInquirePanel');
    if (!btn || !ip) return;
    // Anchor the panel directly under the button (aligned to its right edge).
    function positionInquire() {
      var r = btn.getBoundingClientRect();
      ip.style.top = (r.bottom + 6) + 'px';
      ip.style.right = (window.innerWidth - r.right) + 'px';
      ip.style.left = 'auto';
    }
    function openInquire() {
      closeAllMenus(nav);
      positionInquire();
      ip.classList.add('open');
      var bp = document.getElementById('gtBackdrop');
      if (bp) { bp.classList.add('open'); bp.classList.add('inquire-blur'); }
      btn.setAttribute('aria-expanded', 'true');
    }
    function closeInquire() {
      closeAllMenus(nav);
      btn.setAttribute('aria-expanded', 'false');
    }
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      if (ip.classList.contains('open')) { closeInquire(); }
      else { openInquire(); }
    });
    // Hover (desktop): auto-open under the button; keep open while inside the
    // panel; close when the user leaves both. Longer grace so the cursor has
    // time to cross from button to panel (no re-hover needed).
    var qOpenTimer = null, qCloseTimer = null;
    function qOpenSoon() {
      if (qCloseTimer) { clearTimeout(qCloseTimer); qCloseTimer = null; }
      qOpenTimer = setTimeout(function () {
        if (!ip.classList.contains('open')) { openInquire(); }
      }, 120);
    }
    function qCloseSoon() {
      if (qOpenTimer) { clearTimeout(qOpenTimer); qOpenTimer = null; }
      qCloseTimer = setTimeout(function () {
        closeInquire();
      }, 280);
    }
    btn.addEventListener('mouseenter', qOpenSoon);
    btn.addEventListener('mouseleave', qCloseSoon);
    ip.addEventListener('mouseenter', qOpenSoon);
    ip.addEventListener('mouseleave', qCloseSoon);
    // Re-anchor on resize (panel stays glued to the button).
    window.addEventListener('resize', function () {
      if (ip.classList.contains('open')) { positionInquire(); }
    });
    // Escape closes
    [btn, ...ip.querySelectorAll('a')].forEach(function (el) {
      el.addEventListener('keydown', function (e) { if (e.key === 'Escape') { closeInquire(); btn.focus(); } });
    });
  }

  /* ---- Mobile drawer ---- */
  function initMobile(nav) {
    var toggles = document.querySelectorAll('[data-drawer-open]');
    var closeBtns = document.querySelectorAll('[data-drawer-close]');
    var body = document.body;
    toggles.forEach(function (t) {
      t.setAttribute('aria-expanded', 'false');
      t.setAttribute('aria-controls', 'gtDrawer');
      t.addEventListener('click', function () {
        var dl = document.getElementById('gtDrawer');
        if (!dl) return;
        var opening = !dl.classList.contains('open');
        closeAllMenus(nav);
        if (opening) { dl.classList.add('open'); body.classList.add('gt-noscroll'); t.setAttribute('aria-expanded','true'); }
        else { dl.classList.remove('open'); body.classList.remove('gt-noscroll'); t.setAttribute('aria-expanded','false'); }
      });
    });
    closeBtns.forEach(function (b) {
      b.addEventListener('click', function () {
        var dl = document.getElementById('gtDrawer');
        if (dl) { dl.classList.remove('open'); body.classList.remove('gt-noscroll'); }
        var t = document.querySelector('[data-drawer-open]'); if (t) { t.setAttribute('aria-expanded','false'); t.focus(); }
      });
    });
    // Accordion categories in drawer
    document.querySelectorAll('.gt-drawer-cat').forEach(function (cat) {
      var btn = cat.querySelector('.gt-drawer-cat-btn');
      if (!btn) return;
      btn.addEventListener('click', function () {
        var was = cat.classList.contains('open');
        // close others
        document.querySelectorAll('.gt-drawer-cat.open').forEach(function (o) { if (o !== cat) { o.classList.remove('open'); } });
        if (was) { cat.classList.remove('open'); } else { cat.classList.add('open'); }
      });
      btn.setAttribute('aria-expanded', 'false');
    });
    // Escape / focus management
    document.getElementById('gtDrawer').addEventListener('keydown', function (e) {
      if (e.key === 'Escape') {
        var dl = document.getElementById('gtDrawer');
        dl.classList.remove('open'); body.classList.remove('gt-noscroll');
        var t = document.querySelector('[data-drawer-open]'); if (t) { t.setAttribute('aria-expanded','false'); t.focus(); }
      }
    });
  }

  /* ---- Backdrop click = close everything ---- */
  function initBackdrop(nav) {
    var bp = document.getElementById('gtBackdrop');
    if (!bp) return;
    bp.addEventListener('click', function () { closeAllMenus(nav); });
  }

  /* ---- Scroll-aware compact _style_ (capsule stays; we just update class + body padding fallback) ---- */
  function initScroll(nav) {
    var onScroll = function () {
      var y = window.scrollY || document.documentElement.scrollTop;
      if (y > 24) { nav.classList.add('scrolled'); } else { nav.classList.remove('scrolled'); }
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  /* ---- Outside click closes mega/inquire (clicking elsewhere) ---- */
  function initOutside(nav) {
    document.addEventListener('click', function (e) {
      // Ignore clicks that belong to the premium chrome itself:
      // desktop nav, mobile bar, drawer, inquire panel, toggle, drawer toggles.
      if (e.target.closest('.gt-nav, .gt-mobilebar, #gtDrawer, #gtInquirePanel, #gtBackdrop, [data-drawer-open], [data-drawer-close]')) {
        return;
      }
      closeAllMenus(nav);
    });
  }

  ready(function () {
    // Handle multiple nav instances (desktop + mobilebar share ids via data attr)
    var navs = document.querySelectorAll('.gt-nav');
    navs.forEach(function (nav) {
      initScroll(nav);          // scroll class
      if (nav.querySelector('.gt-links')) {
        initIndicator(nav);     // animated indicator (desktop)
        initMegaMenus(nav);     // mega dropdowns
      }
      initInquire(nav);
      initBackdrop(nav);
    });
    initMobile(document.querySelector('.gt-nav') || document);
    initOutside(document.querySelector('.gt-nav') || document);
    // Global Escape anywhere closes everything
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { closeAllMenus(document.querySelector('.gt-nav') || document); }
    });
    // ---- Latest Stories strip in the footer (sitewide, data-driven) ----
    var f = document.querySelector('footer');
    if (f && !f.querySelector('[data-latest-stories]') && !document.body.classList.contains('gt-vlog-page')) {
      fetch('/vlogs/vlogs-index.json', { cache: 'no-store' })
        .then(function (r) { return r.json(); })
        .then(function (items) {
          if (!items || !items.length || !f.querySelector('footer')) { return; }
          var top = items.slice(0, 3);
          var links = top.map(function (v) {
            var t = (v.title || '').replace(/[<>&"]/g, function (c) { return { '<': '&lt;', '>': '&gt;', '&': '&amp;', '"': '&quot;' }[c]; });
            return '<a href="/vlogs/' + encodeURIComponent(v.slug) + '/" class="gt-latest-link">' + t + '</a>';
          }).join('');
          var block = document.createElement('div');
          block.setAttribute('data-latest-stories', '1');
          block.className = 'gt-latest-stories';
          block.innerHTML = '<strong>Latest Stories</strong> ' + links;
          // insert before the first child of the last footer section
          var wrap = f.querySelector('.footer-bottom') || f;
          wrap.insertBefore(block, wrap.firstChild);
        })
        .catch(function () { /* silent — footer strip is progressive enhancement */ });
    }
  });
})();