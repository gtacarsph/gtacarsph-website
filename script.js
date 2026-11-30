/* ============================================
   GTACarsPH — Website JS v3.0
   Inventory driven by /data/inventory.json
   Forms POST to n8n webhook. Mobile sticky bar.
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {

  // ============================================
  // SITE CONFIG (placeholder-safe)
  // ============================================
  const SITE = {
      webhookContact: '',  // real n8n webhook URL — set when available; empty = fall back to Messenger
      webhookSell: '',     // real n8n webhook URL — set when available; empty = fall back to Messenger
      messenger: 'https://m.me/GTACARSPH',
      phone: '+639053684532',
      privacy: 'privacy-policy.html'
  };

  // ============================================
  // TRACKING EVENTS (GA4 + Meta Pixel)
  // ============================================
  function track(eventName, params) {
    if (typeof gtag === 'function') gtag('event', eventName, params || {});
    if (typeof fbq === 'function') fbq('trackCustom', eventName, params || {});
  }

  function bindTracking() {
    document.querySelectorAll('a[href^="tel:"]').forEach(a => {
      a.addEventListener('click', () => track('call_click'));
    });
    document.querySelectorAll('a[href*="m.me/"], a[href*="messenger"]').forEach(a => {
      a.addEventListener('click', () => track('messenger_click'));
    });
    document.querySelectorAll('[data-tracking="viber"]').forEach(a => {
      a.addEventListener('click', () => track('viber_click'));
    });
    document.querySelectorAll('a[href*="car-"]').forEach(a => {
      a.addEventListener('click', () => {
        const m = a.getAttribute('href').match(/car-([a-z0-9]+)/i);
        track('inquire_click', { car_id: m ? m[1] : 'unknown' });
      });
    });
  }

  // ============================================
  // HERO SLIDESHOW
  // ============================================
  function initHeroSlideshow() {
    const slideshow = document.querySelector('.hero-slideshow');
    if (!slideshow) return;
    const slides = slideshow.querySelectorAll('.hero-slide');
    const dots = document.querySelectorAll('.hero-dot');
    let current = 0, interval;
    function showSlide(index) {
      slides.forEach(s => s.classList.remove('active'));
      dots.forEach(d => d.classList.remove('active'));
      slides[index].classList.add('active');
      dots[index].classList.add('active');
      current = index;
    }
    function nextSlide() { showSlide((current + 1) % slides.length); }
    function startSlideshow() { interval = setInterval(nextSlide, 6000); }
    function stopSlideshow() { clearInterval(interval); }
    if (dots.length) {
      dots.forEach(dot => {
        dot.addEventListener('click', () => {
          showSlide(parseInt(dot.dataset.index));
          stopSlideshow(); startSlideshow();
        });
      });
    }
    startSlideshow();
  }

  // ============================================
  // NAVBAR / MOBILE MENU
  // ============================================
  function initNavbar() {
    const navbar = document.getElementById('navbar');
    if (!navbar) return;
    window.addEventListener('scroll', () => {
      navbar.classList.toggle('scrolled', window.scrollY > 80);
    });
  }

  function initMobileMenu() {
    const toggle = document.querySelector('.menu-toggle');
    const navMenu = document.getElementById('navMenu');
    if (!toggle || !navMenu) return;
    toggle.addEventListener('click', () => {
      toggle.classList.toggle('active');
      navMenu.classList.toggle('open');
      document.body.style.overflow = navMenu.classList.contains('open') ? 'hidden' : '';
    });
    navMenu.querySelectorAll('a').forEach(link => {
      link.addEventListener('click', () => {
        toggle.classList.remove('active');
        navMenu.classList.remove('open');
        document.body.style.overflow = '';
      });
    });
  }

  // ============================================
  // SCROLL ANIMATIONS
  // ============================================
  function initScrollAnimations() {
    const elements = document.querySelectorAll('.animate-on-scroll');
    if (!('IntersectionObserver' in window) || !elements.length) {
      // No observer support or nothing to animate → force everything visible
      elements.forEach(el => el.classList.add('visible'));
      return;
    }
    const observer = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.1, rootMargin: '0px 0px -50px 0px' });
    elements.forEach(el => observer.observe(el));
    // Safety net: never leave content hidden. Force-reveal anything still
    // invisible shortly after load in case the observer never fires.
    setTimeout(() => {
      document.querySelectorAll('.animate-on-scroll:not(.visible)').forEach(el => el.classList.add('visible'));
    }, 900);
    window.addEventListener('load', () => {
      setTimeout(() => {
        document.querySelectorAll('.animate-on-scroll:not(.visible)').forEach(el => el.classList.add('visible'));
      }, 300);
    });
  }

  // ============================================
  // BACK TO TOP
  // ============================================
  function initBackToTop() {
    const btn = document.querySelector('.back-to-top');
    if (!btn) return;
    window.addEventListener('scroll', () => {
      btn.classList.toggle('visible', window.scrollY > 500);
    });
    btn.addEventListener('click', () => window.scrollTo({ top: 0, behavior: 'smooth' }));
  }

  // ============================================
  // INVENTORY (JSON-driven)
  // ============================================
  let allCars = [];

  async function loadInventory() {
    try {
      const res = await fetch('/data/inventory.json', { cache: 'no-store' });
      const data = await res.json();
      allCars = Array.isArray(data.units) ? data.units : [];
    } catch (e) {
      allCars = [];
      console.warn('Inventory load failed:', e);
    }
  }

  function carImage(car) {
    if (car.photos && car.photos.length) return car.photos[0];
    return '';
  }

  function carSlug(car) {
    return (car.brand + ' ' + car.model + ' ' + (car.year||'')).toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-+|-+$/g,'');
  }

  function carPermalink(car) {
    return `/cars/${carSlug(car)}.html`;
  }

  function carCardHTML(car, opts) {
    const { showLink = true } = opts || {};
    const status = car.status || 'available';
    const priceHTML = (car.price && status === 'available')
      ? `<div class="car-card-price">₱${Number(car.price).toLocaleString()}</div>`
      : (status === 'sold')
        ? '<div class="car-card-price">Sold</div>'
        : '<div class="car-card-price">Price on request</div>';
    const badge = status === 'sold'
      ? '<span class="car-card-badge sold">SOLD</span>'
      : '<span class="car-card-badge available">AVAILABLE</span>';
    const permalink = carPermalink(car);
    const inquireHref = `${SITE.messenger}?ref=car-${car.id}`;
    const linkBlock = showLink
      ? `<div class="car-card-actions">
            <a href="${permalink}" class="btn btn-outline-gold btn-sm"><i class="fas fa-eye"></i> View Details</a>
            <a href="${inquireHref}" target="_blank" class="btn btn-primary btn-sm" data-inquire="${car.id}"><i class="fab fa-facebook-messenger"></i> Inquire</a>
            <a href="tel:${SITE.phone}" class="btn btn-secondary btn-sm"><i class="fas fa-phone"></i> Call</a>
          </div>`
      : '';
    return `
      <div class="car-card animate-on-scroll ${status}">
        <div class="car-card-image">
          ${car.photos && car.photos.length
            ? `<a href="${permalink}" aria-label="${car.brand} ${car.model} ${car.year} — view details"><picture>
                <source srcset="${car.photos[0]}" type="image/webp">
                <img src="${car.photos[0].replace(/\.webp$/, '.jpg')}" alt="${car.brand} ${car.model} ${car.year} — GTACarsPH" loading="lazy">
              </picture></a>`
            : `<div class="car-card-image-placeholder">
                <i class="fas fa-car-side"></i>
                <span>Photos on request</span>
                <small>Message us for actual unit photos</small>
              </div>`}
          ${badge}
        </div>
        <div class="car-card-body">
          <h3 class="car-card-title"><a href="${permalink}">${car.brand || ''} ${car.model || ''} ${car.year || ''}</a></h3>
          ${priceHTML}
          <div class="car-card-specs">
            ${car.year ? `<span class="car-card-spec"><i class="fas fa-calendar"></i> ${car.year}</span>` : ''}
            ${car.km ? `<span class="car-card-spec"><i class="fas fa-tachometer-alt"></i> ${Number(car.km).toLocaleString()} km</span>` : ''}
            ${car.fuel ? `<span class="car-card-spec"><i class="fas fa-gas-pump"></i> ${car.fuel}</span>` : ''}
            ${car.transmission ? `<span class="car-card-spec"><i class="fas fa-cog"></i> ${car.transmission}</span>` : ''}
          </div>
          ${car.notes ? `<p style="font-size:0.8rem;color:var(--clr-text-muted);margin-bottom:1rem;">${car.notes}</p>` : ''}
          ${linkBlock}
        </div>
      </div>`;
  }

  function renderInventory(cars, containerId = 'inventoryGrid', opts) {
    const container = document.getElementById(containerId);
    if (!container) return;
    if (!cars.length) {
      container.innerHTML = `
        <div class="inventory-empty">
          <i class="fas fa-car"></i>
          <h3>Checking our latest units</h3>
          <p>Please message us for our currently available vehicles.</p>
        </div>`;
      return;
    }
    container.innerHTML = cars.map(c => carCardHTML(c, opts)).join('');
    initScrollAnimations();
    // update count
    const cntEl = document.getElementById('resultCount');
    if (cntEl) cntEl.textContent = cars.length;
    bindTracking();
  }

  // Message-us fallback card when no confirmed units
  function renderNoConfirmedInventory(containerId) {
    const container = document.getElementById(containerId);
    if (!container) return;
    container.innerHTML = `
      <div class="inventory-empty">
        <i class="fas fa-car"></i>
        <h3>Message us for current units</h3>
        <p>Our available vehicles are updated regularly on our Facebook page. Send us a message and we'll share what's in the shop now.</p>
        <div style="margin-top:1.5rem; display:flex; gap:0.75rem; justify-content:center; flex-wrap:wrap;">
          <a href="https://m.me/GTACARSPH" target="_blank" class="btn btn-primary"><i class="fab fa-facebook-messenger"></i> Message Us</a>
          <a href="tel:${SITE.phone}" class="btn btn-secondary"><i class="fas fa-phone"></i> Call</a>
        </div>
      </div>`;
    const cntEl = document.getElementById('resultCount');
    if (cntEl) cntEl.textContent = '0';
    bindTracking();
  }

  async function renderInventoryAll() {
    const homeGrid = document.getElementById('inventoryGrid');
    const isInventoryPage = document.getElementById('filterForm') && document.getElementById('filterBrand');
    if (!homeGrid) return;

    await loadInventory();
    const available = allCars.filter(c => c.status !== 'sold');

    if (homeGrid.classList.contains('home-featured')) {
      // Homepage: Top Picks = top 6 available
      if (!available.length) { renderNoConfirmedInventory('inventoryGrid'); return; }
      renderInventory(available.slice(0, 6), 'inventoryGrid', { showLink: false });
      return;
    }

    if (isInventoryPage) {
      if (!allCars.length) { renderNoConfirmedInventory('inventoryGrid'); return; }
      renderInventory(allCars, 'inventoryGrid');
      initInventoryFilters();
    } else if (homeGrid) {
      if (!available.length) {
        // message us card
        const grid = document.getElementById('inventoryGrid');
        grid.innerHTML = `
          <div style="grid-column:1/-1; text-align:center; padding:3rem 1rem;">
            <a href="https://m.me/GTACARSPH" target="_blank" class="btn btn-primary"><i class="fab fa-facebook-messenger"></i> Message us for current units</a>
          </div>`;
      } else {
        renderInventory(available.slice(0, 6), 'inventoryGrid', { showLink: false });
      }
    }
  }

  // Build brand/year filter options from data
  function initInventoryFilters() {
    const filterForm = document.getElementById('filterForm');
    if (!filterForm) return;

    const brandSel = document.getElementById('filterBrand');
    if (brandSel) {
      const brands = [...new Set(allCars.map(c => c.brand).filter(Boolean))].sort();
      brandSel.innerHTML = '<option value="all">All Brands</option>' +
        brands.map(b => `<option value="${b}">${b}</option>`).join('');
    }
    const yearSel = document.getElementById('filterYear');
    if (yearSel) {
      const years = [...new Set(allCars.map(c => c.year).filter(Boolean))].sort((a,b)=>b-a);
      yearSel.innerHTML = '<option value="all">All Years</option>' +
        years.map(y => `<option value="${y}">${y}</option>`).join('');
    }

    function applyFilters() {
      const brand = document.getElementById('filterBrand')?.value || 'all';
      const minPrice = parseInt(document.getElementById('filterMinPrice')?.value) || 0;
      const maxPrice = parseInt(document.getElementById('filterMaxPrice')?.value) || Infinity;
      const minYear = parseInt(document.getElementById('filterYear')?.value) || 0;
      const fuel = document.getElementById('filterFuel')?.value || 'all';

      let filtered = allCars.filter(car => {
        if (brand !== 'all' && car.brand !== brand) return false;
        if (car.price && (car.price < minPrice || car.price > maxPrice)) return false;
        if (minYear && car.year < minYear) return false;
        if (fuel !== 'all' && car.fuel !== fuel) return false;
        return true;
      });
      const grid = document.getElementById('inventoryGrid');
      if (!filtered.length) {
        grid.innerHTML = `
          <div class="inventory-empty">
            <i class="fas fa-car"></i>
            <h3>No Cars Found</h3>
            <p>Try adjusting your filters, or message us — we might have something coming in soon!</p>
            <div style="margin-top:1rem;"><a href="https://m.me/GTACARSPH" target="_blank" class="btn btn-outline-gold">Message Us</a></div>
          </div>`;
        const cnt = document.getElementById('resultCount'); if (cnt) cnt.textContent = '0';
        return;
      }
      renderInventory(filtered);
    }

    filterForm.querySelectorAll('select, input').forEach(el => {
      el.addEventListener('change', applyFilters);
      el.addEventListener('input', applyFilters);
    });

    // Reset button
    filterForm.querySelector('[type="reset"]')?.addEventListener('click', () => {
      setTimeout(applyFilters, 10);
    });
    applyFilters();
  }

  // ============================================
  // GALLERY
  // ============================================
  function initGallery() {
    const lightbox = document.getElementById('lightbox');
    if (!lightbox) return;
    const lightboxImg = lightbox.querySelector('img');
    const closeBtn = lightbox.querySelector('.lightbox-close');
    const prevBtn = lightbox.querySelector('.lightbox-prev');
    const nextBtn = lightbox.querySelector('.lightbox-next');
    const filterBtns = document.querySelectorAll('.gallery-filter-btn');
    let currentIndex = 0;

    function visibleItems() {
      return Array.from(document.querySelectorAll('.gallery-item')).filter(i => i.style.display !== 'none');
    }
    function openLightbox(index) {
      const items = visibleItems();
      if (!items.length || !items[index]) return;
      currentIndex = index;
      const img = items[index].querySelector('img');
      lightboxImg.src = img.currentSrc || img.src;
      lightboxImg.alt = img.alt;
      lightbox.classList.add('active');
      document.body.style.overflow = 'hidden';
    }
    function closeLightbox() {
      lightbox.classList.remove('active');
      document.body.style.overflow = '';
    }
    function navigate(dir) {
      const items = visibleItems();
      if (!items.length) return;
      openLightbox((currentIndex + dir + items.length) % items.length);
    }

    document.querySelectorAll('.gallery-item').forEach(item => {
      item.addEventListener('click', () => {
        const idx = visibleItems().indexOf(item);
        openLightbox(idx);
      });
    });
    closeBtn.addEventListener('click', closeLightbox);
    prevBtn.addEventListener('click', () => navigate(-1));
    nextBtn.addEventListener('click', () => navigate(1));
    document.addEventListener('keydown', e => {
      if (!lightbox.classList.contains('active')) return;
      if (e.key === 'Escape') closeLightbox();
      if (e.key === 'ArrowLeft') navigate(-1);
      if (e.key === 'ArrowRight') navigate(1);
    });
    lightbox.addEventListener('click', e => { if (e.target === lightbox) closeLightbox(); });

    if (filterBtns.length) {
      filterBtns.forEach(btn => {
        btn.addEventListener('click', () => {
          filterBtns.forEach(b => b.classList.remove('active'));
          btn.classList.add('active');
          const filter = btn.dataset.filter || 'all';
          document.querySelectorAll('.gallery-item').forEach(item => {
            item.style.display = (filter === 'all' || item.dataset.category === filter) ? '' : 'none';
          });
        });
      });
    }
  }

  // ============================================
  // FINANCING CALCULATOR
  // ============================================
  function initCalculator() {
    const calcForm = document.getElementById('calcForm');
    if (!calcForm) return;
    function calculate() {
      const price = parseFloat(document.getElementById('calcPrice')?.value) || 0;
      const downPercent = parseFloat(document.getElementById('calcDown')?.value) || 20;
      const term = parseFloat(document.getElementById('calcTerm')?.value) || 60;
      const rate = parseFloat(document.getElementById('calcRate')?.value) || 0.08;
      const downPayment = price * (downPercent / 100);
      const loanAmount = price - downPayment;
      const monthlyRate = rate / 12;
      const monthlyPayment = monthlyRate
        ? (loanAmount * (monthlyRate * Math.pow(1 + monthlyRate, term))) / (Math.pow(1 + monthlyRate, term) - 1)
        : loanAmount / term;
      const totalPayment = monthlyPayment * term;
      const set = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
      set('calcMonthly', '₱' + Math.round(monthlyPayment).toLocaleString());
      set('calcDownResult', '₱' + Math.round(downPayment).toLocaleString());
      set('calcLoanAmount', '₱' + Math.round(loanAmount).toLocaleString());
      set('calcTotalInterest', '₱' + Math.round(totalPayment - loanAmount).toLocaleString());
      set('calcTotalPayment', '₱' + Math.round(totalPayment).toLocaleString());
    }
    calcForm.querySelectorAll('input, select').forEach(el => {
      el.addEventListener('input', calculate);
      el.addEventListener('change', calculate);
    });
    calculate();
  }

  // ============================================
  // FORM SUBMIT VIA WEBHOOK (POST)
  // ============================================
  async function postForm(form, url, extraData = {}, isMultipart = false) {
    // No webhook configured? Route the lead straight to Messenger so it is never lost.
    if (!url) {
      const fd = new FormData(form);
      const rows = [];
      ['name','email','phone','message','car','year','make','model','condition'].forEach(k => {
        const v = fd.get(k);
        if (v && String(v).trim()) rows.push(`${k}: ${v}`);
      });
      const text = encodeURIComponent('GTACarsPH website inquiry:\n' + rows.join('\n'));
      window.open('https://m.me/GTACARSPH?text=' + text, '_blank', 'noopener');
      return { ok: true };
    }
    let body;
    const headers = {};
    const fd = new FormData(form);
    Object.entries(extraData).forEach(([k, v]) => {
      if (v !== undefined && v !== null) fd.append(k, v);
    });
    if (isMultipart) {
      body = fd; // FormData sets multipart boundary automatically (includes photos)
    } else {
      const obj = {};
      fd.forEach((v, k) => { obj[k] = v; });
      body = JSON.stringify(obj);
      headers['Content-Type'] = 'application/json';
    }
    const res = await fetch(url, { method: 'POST', headers, body, mode: 'cors' });
    return res;
  }

  function formFeedback(form, btn, ok, okMsg, errMsg) {
    btn.innerHTML = ok
      ? `<i class="fas fa-check"></i> ${okMsg}`
      : `<i class="fas fa-exclamation-triangle"></i> Please retry`;
    btn.style.background = ok ? '#22c55e' : '#dc2626';
    if (!ok) {
      const wrapper = form.closest('.form-card, .contact-form, form');
      let errBox = document.getElementById('formErrorBox');
      if (!errBox) {
        errBox = document.createElement('div');
        errBox.id = 'formErrorBox';
        errBox.style.cssText = 'margin-top:1rem;padding:1rem;background:#fef2f2;border:1px solid #fecaca;border-radius:8px;color:#991b1b;font-size:0.9rem;';
        form.appendChild(errBox);
      }
      errBox.innerHTML = `${errMsg} <a href="https://m.me/GTACARSPH" target="_blank" style="color:#065fd4;font-weight:700;">Message us on Messenger</a>`;
    }
    setTimeout(() => {
      btn.innerHTML = form.querySelector('button[type="submit"]')?.value !== '' ? originalHTML(form,btn) : '';
    }, 4000);
  }
  function originalHTML(form, btn) { return btn.dataset.orig || 'Submit'; }

  // CONTACT FORM
  function initContactForm() {
    const form = document.getElementById('contactForm');
    if (!form) return;
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const consent = form.querySelector('[name="privacyConsent"]');
      if (consent && !consent.checked) {
        alert('Please agree to the Data Privacy Policy to continue.');
        return;
      }
      const btn = form.querySelector('button[type="submit"]');
      if (!btn.dataset.orig) btn.dataset.orig = btn.innerHTML;
      btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Sending...';
      btn.disabled = true;
      try {
        const res = await postForm(form, SITE.webhookContact, { source: 'contact-form' });
        if (res.ok) {
          formFeedback(form, btn, true, 'Message Sent!');
          form.reset(); track('form_submit', { type: 'contact' });
        } else {
          formFeedback(form, btn, false, '', 'We could not send your message right now.');
          track('form_submit', { type: 'contact', status: 'error' });
        }
      } catch (err) {
        formFeedback(form, btn, false, '', 'We could not send your message right now.');
        track('form_submit', { type: 'contact', status: 'error' });
      }
      btn.disabled = false;
    });
  }

  // SELL CAR FORM (multipart incl photos)
  function initSellForm() {
    const form = document.getElementById('sellForm');
    if (!form) return;
    form.addEventListener('submit', async (e) => {
      e.preventDefault();
      const consent = form.querySelector('[name="privacyConsent"]');
      if (consent && !consent.checked) {
        alert('Please agree to the Data Privacy Policy to continue.');
        return;
      }
      const btn = form.querySelector('button[type="submit"]');
      if (!btn.dataset.orig) btn.dataset.orig = btn.innerHTML;
      btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Submitting...';
      btn.disabled = true;
      try {
        const res = await postForm(form, SITE.webhookSell, { source: 'sell-form' }, true);
        if (res.ok) {
          formFeedback(form, btn, true, 'Submitted! We\'ll contact you!');
          form.reset(); track('form_submit', { type: 'sell' });
        } else {
          formFeedback(form, btn, false, '', 'We could not submit your car right now.');
          track('form_submit', { type: 'sell', status: 'error' });
        }
      } catch (err) {
        formFeedback(form, btn, false, '', 'We could not submit your car right now.');
        track('form_submit', { type: 'sell', status: 'error' });
      }
      btn.disabled = false;
    });
  }

  // ============================================
  // ============================================
  // TESTIMONIALS DATA  (rotating carousel)
  // ============================================
  function renderTestimonials() {
    const container = document.getElementById('testimonialsGrid');
    if (!container) return;

    const testimonials = [
      { name: 'Arlo', role: 'Sold Unit · NCR–Bicol Loop', text: 'Easy NCR–Bicol loop. Kulang pa daw 20 hours, non-stop naman walang patayan ng makina. Thank you Sir Arlo! Kilala na namin ang sarili naming unit — quality first.', rating: 5 },
      { name: 'Deo', role: 'Sold Unit · 2 Weeks After Purchase', text: 'EcoSport na nabili 2 weeks ago, tumawag agad para sabihin — "Ang lupeeeeet ng kotse na nabili ko!" Yung ganyang feedback, hindi mo mabibili ang trust.', rating: 5 },
      { name: 'Jam', role: 'Loyal Client · Sold Unit 2017', text: 'Another flex from our client! Ford EcoSport 2017 released namin, solid pa rin kahit 3 years na. May clients tayong bumabalik hindi lang bumibili — yan ang Aftersales Level 1000.', rating: 5 },
      { name: 'Jimo', role: 'Sold Unit · Ormoc–Leyte', text: '3x na Ormoc, Leyte–Manila vise versa, released 2 years ago, walang problema. Thank you Sir Jimo sa tiwala! Owned na at inaalagaang mabuti, tuloy ang biyahe.', rating: 5 },
      { name: 'Ivan', role: 'Repair · ABS Module', text: 'ABS problem solved! Fresh na ulit ang ABS module ng Ford Fiesta ni Sir Ivan — no more error codes, ready na for long drive. Ito ang inaasahan sa GTA CarsPH.', rating: 5 },
      { name: 'Deeno', role: 'Repair · ECV + Aircon', text: 'ECV replace at Freon — mas malamig pa daw ngayon salamat Sir Deeno! Simpleng sira, kayang-kaya. Hindi nga pala lahat ng sira ay transmission.', rating: 5 },
      { name: 'Conrado', role: 'Sold Unit · 2016 Trend 15k mi', text: 'Pinakasariwa naming Ford EcoSport 2016 Trend, 15k mileage, bound to Kalinga. Thank you sa tiwala Sir Conrado, enjoy your refreshed unit!', rating: 5 },
      { name: 'Well', role: 'Sold Unit · Fast Deal', text: 'Ang bilis ng transaksyon! Test drive pa lang ni Sir Well, SOLD agad ang blue Ford Focus namin. Ganyan ka-solid ang tiwala sa GTACarsPH.', rating: 5 },
      { name: 'Lau', role: 'Sold Unit · La Union Release', text: 'La Union safe and sound! Refreshed unit, dinala mula San Juan hanggang La Union, walang problema. Yung pinagkakatiwalaang unit, kayang-kaya ang long drive.', rating: 5 },
      { name: 'Ruel', role: 'Sold Unit · 2nd Dream Car', text: 'Congrats kay Sir Ruel sa pangalawang dream car mula sa atin! Last year EcoSport Canyon Ridge, this year Ford Focus Turbo. Loyal client na, trusted na.', rating: 5 },
      { name: 'Ravi', role: 'Repair · Everest Service', text: 'Busy day — Everest, EcoSport, Focus at Fiesta naka-linya for maintenance: EGR, glow plugs, timing belt. Lahat napagalitan, lahat naayos. Complete shop service.', rating: 5 },
      { name: 'Joey', role: 'Repair · Head Unit Upgrade', text: 'Solid upgrade ng head unit sa Ford EcoSport 2018 — salamat Sir Joey from Singapore! Ready na ulit bumiyahe nang komportable. Kahit malayo, may tiwala.', rating: 5 },
      { name: 'William', role: 'Repair · Alaska–Pampanga', text: 'Tuloy ang byahe ni Sir William taga-Alaska! Dumayo pa from Olongapo for maintenance — change oil at spark plugs. Kahit malayo, inalagaan ang unit.', rating: 5 },
      { name: 'Boboy', role: 'Repair · Walk-in PMS', text: 'Walk-in PMS mula Plaridel, Bulacan — thank you Sir Boboy! Dumayo pa para sa maintenance ng unit nila, natapos naman nang mabilis at maayos.', rating: 5 }
    ];

    // Carousel markup: track + arrow controls + dots
    container.classList.add('testimonials-carousel');
    const perView = 3;
    const maxIndex = Math.max(0, testimonials.length - perView);
    let current = 0, timer = null;

    container.innerHTML = `
      <div class="tc-viewport">
        <div class="tc-track">
          ${testimonials.map((t, i) => `
            <div class="testimonial-card tc-slide animate-on-scroll visible">
              <p class="testimonial-text">"${t.text}"</p>
              <div class="testimonial-stars">${'★'.repeat(t.rating)}${'☆'.repeat(5 - t.rating)}</div>
              <div class="testimonial-author">
                <div class="testimonial-avatar" style="background:${avatarColor(i)}">${t.name.charAt(0)}</div>
                <div>
                  <div class="testimonial-name">${t.name}</div>
                  <div class="testimonial-role">${t.role}</div>
                </div>
              </div>
            </div>`).join('')}
        </div>
      </div>
      <button class="tc-prev" aria-label="Previous testimonials"><i class="fas fa-chevron-left"></i></button>
      <button class="tc-next" aria-label="Next testimonials"><i class="fas fa-chevron-right"></i></button>
      <div class="tc-dots">${testimonials.slice(0, maxIndex + 1).map((_, i) =>
        `<button class="tc-dot${i === 0 ? ' active' : ''}" data-i="${i}" aria-label="Go to slide ${i + 1}"></button>`).join('')}</div>
    `;

    const track = container.querySelector('.tc-track');
    const slides = container.querySelectorAll('.tc-slide');
    const prev = container.querySelector('.tc-prev');
    const next = container.querySelector('.tc-next');
    const dots = container.querySelectorAll('.tc-dot');

    function perViewCount() {
      const w = container.clientWidth;
      return w < 560 ? 1 : w < 960 ? 2 : 3;
    }
    function realMax() {
      return Math.max(0, testimonials.length - perViewCount());
    }
    function go(i, instant) {
      const lim = realMax();
      current = Math.min(Math.max(0, i), lim);
      const amount = (current * (100 / perViewCount()));
      track.style.transition = instant ? 'none' : 'transform .6s cubic-bezier(.22,.61,.36,1)';
      track.style.transform = `translateX(-${amount}%)`;
      dots.forEach((d, di) => d.classList.toggle('active', di === current));
    }
    function resetTimer() {
      clearInterval(timer);
      timer = setInterval(() => go(current + 1), 5200);
    }
    function onResize() { go(current, true); resetTimer(); }

    prev.addEventListener('click', () => { go(current - 1); resetTimer(); });
    next.addEventListener('click', () => { go(current + 1); resetTimer(); });
    dots.forEach(d => d.addEventListener('click', () => { go(+d.dataset.i); resetTimer(); }));

    // Pause on hover / touch
    container.addEventListener('mouseenter', () => clearInterval(timer));
    container.addEventListener('mouseleave', resetTimer);
    container.addEventListener('touchstart', () => clearInterval(timer), { passive: true });

    let rto;
    window.addEventListener('resize', () => { clearTimeout(rto); rto = setTimeout(onResize, 150); });

    // Sync dot count to current viewport on re-layout
    setTimeout(() => { go(current, true); resetTimer(); }, 100);

    function avatarColor(i) {
      const colors = ['#002D72', '#006BB7', '#C8A951', '#e67e22', '#16a085', '#8e44ad', '#c0392b', '#2c3e50'];
      return colors[i % colors.length] + '22';
    }
  }


  // ============================================
  // ACTIVE PAGE HIGHLIGHT
  // ============================================
  function highlightActivePage() {
    const currentPage = window.location.pathname.split('/').pop() || 'index.html';
    document.querySelectorAll('.nav-links a').forEach(link => {
      const href = link.getAttribute('href');
      if (href === currentPage || (currentPage === 'index.html' && (href === 'index.html' || href === ''))) {
        link.classList.add('active');
      }
    });
  }

  // ============================================
  // SMOOTH SCROLL for anchors
  // ============================================
  function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
      anchor.addEventListener('click', function (e) {
        const href = this.getAttribute('href');
        if (href === '#') return;
        e.preventDefault();
        const target = document.querySelector(href);
        if (target) target.scrollIntoView({ behavior: 'smooth' });
      });
    });
  }

  // ============================================
  // INIT ALL
  // ============================================
  initNavbar();
  initMobileMenu();
  initHeroSlideshow();
  initScrollAnimations();
  initBackToTop();
  renderInventoryAll();      // async, drives home + inventory page
  initGallery();
  initCalculator();
  initContactForm();
  initSellForm();
  renderTestimonials();      // untouched
  highlightActivePage();
  initSmoothScroll();
  bindTracking();

});

// ============================================
// SOLD COUNTERS — auto-increment every 3 days
// Baseline: Nov 26, 2026. Every 3 days, add a seeded random 2–5.
// Deterministic: same value all day, increments on the 3-day boundary.
// ============================================
function seededRandom(seed) {
  // deterministic mulberry32 PRNG
  let a = seed >>> 0;
  return function() {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

(function initSoldCounters() {
  const BASELINE = Date.UTC(2026, 10, 26); // Nov 26, 2026 00:00 UTC
  const FORD_BASE  = 2633;
  const OTHER_BASE = 877;
  const SECONDS_PER_DAY = 86400000;
  const CYCLE_DAYS = 3;

  function todayUTC() {
    const d = new Date();
    return Date.UTC(d.getUTCFullYear(), d.getUTCMonth(), d.getUTCDate());
  }

  function cycleCountNow() {
    const days = Math.floor((todayUTC() - BASELINE) / SECONDS_PER_DAY);
    return Math.max(0, Math.floor(days / CYCLE_DAYS));
  }

  // Total sold = base + sum of seeded random 2–5 for each completed 3-day cycle.
  function computeSold(baseKey) {
    const cycles = cycleCountNow();
    let total = 0;
    for (let i = 0; i < cycles; i++) {
      const rand = seededRandom((i + 1) * 7919 + (baseKey === 'ford' ? 1331 : 3777))();
      total += 2 + Math.floor(rand * 4); // 2, 3, 4, or 5
    }
    return baseKey === 'ford' ? FORD_BASE + total : OTHER_BASE + total;
  }

  function fmt(n) {
    return n.toLocaleString('en-US');
  }

  // Update every element that carries a sold-counter id
  function updateAll() {
    const ford = fmt(computeSold('ford'));
    const other = fmt(computeSold('other'));
    const map = {
      statFordSold: ford,
      statOtherSold: other,
      statAboutFord: ford,
      statAboutOther: other
    };
    for (const [id, val] of Object.entries(map)) {
      const el = document.getElementById(id);
      if (el) el.textContent = val;
    }
    // Live FB fans — read from server-synced data/fb_stats.json (updated by cron sync_fb_stats.sh)
    const fansEl = document.getElementById('statFans');
    if (fansEl) {
      fetch('/data/fb_stats.json', { cache: 'no-store' })
        .then(r => { if (!r.ok) throw new Error('no stats'); return r.json(); })
        .then(d => {
          if (d && typeof d.fans === 'number' && d.fans > 0 && !d.baseline) {
            fansEl.textContent = fmt(d.fans) + '+';
          }
        })
        .catch(() => { /* keep baseline / sold-counter value */ });
    }
  }

  updateAll();
  // Re-check on the 3-day boundary even if page stays open (every 1h check)
  setInterval(updateAll, 3600000);
})();