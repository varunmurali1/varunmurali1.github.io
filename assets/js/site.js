(function () {
  'use strict';
  var root = document.documentElement;
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };

  /* ---------- header: shadow on scroll, mobile menu ---------- */
  var header = $('.site-header');
  var onScroll = function () { header && header.classList.toggle('scrolled', window.scrollY > 4); };
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  var navBtn = $('#nav-toggle'), nav = $('#site-nav');
  if (navBtn && nav) {
    navBtn.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      navBtn.setAttribute('aria-expanded', open);
    });
    document.addEventListener('click', function (e) {
      if (nav.classList.contains('open') && !nav.contains(e.target) && !navBtn.contains(e.target)) {
        nav.classList.remove('open'); navBtn.setAttribute('aria-expanded', 'false');
      }
    });
  }

  /* ---------- theme toggle ---------- */
  var themeBtn = $('#theme-toggle');
  if (themeBtn) themeBtn.addEventListener('click', function () {
    var dark = root.dataset.theme ? root.dataset.theme === 'dark'
      : window.matchMedia('(prefers-color-scheme: dark)').matches;
    root.dataset.theme = dark ? 'light' : 'dark';
    try { localStorage.setItem('theme', root.dataset.theme); } catch (e) {}
  });

  /* ---------- scroll reveal ---------- */
  var reveals = $$('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en, i) {
        if (en.isIntersecting) {
          en.target.style.transitionDelay = (i * 60) + 'ms';
          en.target.classList.add('in'); io.unobserve(en.target);
        }
      });
    }, { rootMargin: '0px 0px -40px 0px' });
    reveals.forEach(function (el) { io.observe(el); });
  } else { reveals.forEach(function (el) { el.classList.add('in'); }); }

  /* ---------- copy citation ---------- */
  document.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-cite]');
    if (!btn) return;
    var label = btn.querySelector('span'), orig = label ? label.textContent : '';
    var done = function () {
      btn.classList.add('copied'); if (label) label.textContent = 'Copied';
      setTimeout(function () { btn.classList.remove('copied'); if (label) label.textContent = orig; }, 1600);
    };
    var text = btn.getAttribute('data-cite');
    if (navigator.clipboard) navigator.clipboard.writeText(text).then(done, function () {});
    else {
      var ta = document.createElement('textarea'); ta.value = text; document.body.appendChild(ta);
      ta.select(); try { document.execCommand('copy'); done(); } catch (err) {} ta.remove();
    }
  });

  /* ---------- figure lightbox ---------- */
  var lb = $('#lightbox');
  if (lb && lb.showModal) {
    var lbImg = $('img', lb), lbCap = $('.lb-cap', lb);
    document.addEventListener('click', function (e) {
      var z = e.target.closest('[data-zoom]');
      if (!z) return;
      var img = z.querySelector('img'), fig = z.closest('figure'), cap = fig && fig.querySelector('figcaption');
      lbImg.src = z.getAttribute('data-zoom');
      lbImg.className = img && img.classList.contains('px') ? 'px' : '';
      lbCap.textContent = cap ? cap.textContent : (img ? img.alt : '');
      lb.showModal();
    });
    lb.addEventListener('click', function (e) { if (e.target === lb) lb.close(); });
  }

  /* ---------- thrust page: highlight current section ---------- */
  var sideLinks = $$('.side-nav a');
  if (sideLinks.length && 'IntersectionObserver' in window) {
    var so = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        sideLinks.forEach(function (a) { a.classList.toggle('is-active', a.getAttribute('href') === '#' + en.target.id); });
      });
    }, { rootMargin: '-30% 0px -60% 0px' });
    $$('.project').forEach(function (p) { so.observe(p); });
  }

  /* ---------- publications filter ---------- */
  var search = $('#pub-search');
  if (!search) return;
  var pubs = $$('.year-group .pub'), groups = $$('.year-group'), chips = $$('[data-filter]'), bars = $$('.bar');
  var count = $('#pub-count'), empty = $('#pub-empty');
  var state = { q: '', types: null, year: null };

  var barsEl = $('.bars');
  if (barsEl && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) barsEl.classList.add('anim');

  function apply() {
    var terms = state.q.toLowerCase().split(/\s+/).filter(Boolean), shown = 0;
    pubs.forEach(function (p) {
      var hay = p.getAttribute('data-search');
      var ok = (!state.types || state.types.indexOf(p.dataset.type) > -1) &&
               (!state.year || p.dataset.year === state.year) &&
               terms.every(function (t) { return hay.indexOf(t) > -1; });
      p.hidden = !ok; if (ok) shown++;
    });
    groups.forEach(function (g) { g.hidden = !g.querySelector('.pub:not([hidden])'); });
    var filtered = state.q || state.types || state.year;
    count.textContent = filtered ? 'Showing ' + shown + ' of ' + pubs.length +
      (state.year ? ' · ' + state.year : '') : '';
    empty.hidden = shown > 0;
    bars.forEach(function (b) { b.classList.toggle('is-on', b.dataset.year === state.year); });
  }

  var timer;
  search.addEventListener('input', function () {
    clearTimeout(timer); timer = setTimeout(function () { state.q = search.value.trim(); apply(); }, 80);
  });
  chips.forEach(function (c) {
    c.addEventListener('click', function () {
      chips.forEach(function (x) { x.classList.toggle('is-on', x === c); });
      state.types = c.dataset.filter === 'all' ? null : c.dataset.filter.split(' ');
      apply();
    });
  });
  bars.forEach(function (b) {
    b.addEventListener('click', function () {
      state.year = state.year === b.dataset.year ? null : b.dataset.year;
      apply();
    });
  });
  $('#pub-reset').addEventListener('click', function () {
    state = { q: '', types: null, year: null }; search.value = '';
    chips.forEach(function (x) { x.classList.toggle('is-on', x.dataset.filter === 'all'); });
    apply();
  });
})();
