/* Tafani site: small, dependency-free helpers. Works from file:// as well as from a server. */
(function () {
  'use strict';
  var doc = document, body = doc.body;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---- mobile menu ---- */
  var btn = doc.querySelector('.menu-btn');
  var nav = doc.getElementById('nav');
  function setMenu(open) {
    body.classList.toggle('menu-open', open);
    if (btn) btn.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  if (btn && nav) {
    btn.addEventListener('click', function () { setMenu(!body.classList.contains('menu-open')); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
    doc.addEventListener('keydown', function (e) { if (e.key === 'Escape') setMenu(false); });
    doc.addEventListener('click', function (e) {
      if (body.classList.contains('menu-open') && !e.target.closest('.bar')) setMenu(false);
    });
  }

  /* ---- hero gradient (WebGL): calm for reduced motion, paused when off screen ---- */
  var hero = doc.querySelector('.hero-bg');
  if (window.gradient && hero) {
    if (reduce) {
      setTimeout(function () { try { window.gradient.pause(); } catch (e) {} }, 900);
    } else if ('IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          try { en.isIntersecting ? window.gradient.play() : window.gradient.pause(); } catch (e) {}
        });
      }).observe(hero);
    }
  }

  /* ---- count-up numbers ---- */
  var nums = doc.querySelectorAll('[data-count]');
  function fmt(n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
  function run(el) {
    var target = parseFloat(el.getAttribute('data-count')), suffix = el.getAttribute('data-suffix') || '';
    if (reduce || !window.requestAnimationFrame) { el.textContent = fmt(target) + suffix; return; }
    var t0 = null, dur = 1300;
    function step(ts) {
      if (t0 === null) t0 = ts;
      var p = Math.min((ts - t0) / dur, 1), e = 1 - Math.pow(1 - p, 3);
      el.textContent = fmt(target * e) + (p === 1 ? suffix : '');
      if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
  }
  if (nums.length && 'IntersectionObserver' in window && !reduce) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { run(en.target); io.unobserve(en.target); } });
    }, { threshold: 0.6 });
    nums.forEach(function (n) { io.observe(n); });
  }

  /* ---- news filter ---- */
  var chips = doc.querySelectorAll('.chip[data-filter]');
  if (chips.length) {
    chips.forEach(function (chip) {
      chip.addEventListener('click', function () {
        var f = chip.getAttribute('data-filter');
        chips.forEach(function (c) { c.setAttribute('aria-pressed', c === chip ? 'true' : 'false'); });
        doc.querySelectorAll('.news-card[data-cat]').forEach(function (card) {
          card.hidden = !(f === 'all' || card.getAttribute('data-cat') === f);
        });
      });
    });
  }

  /* ---- forms: validate, then open the visitor's email app (no server needed) ---- */
  doc.querySelectorAll('form[data-mailto]').forEach(function (form) {
    var status = form.querySelector('.form-status');
    form.setAttribute('novalidate', '');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var ok = true, lines = [];
      form.querySelectorAll('.field').forEach(function (f) {
        var input = f.querySelector('input, select, textarea');
        if (!input) return;
        var v = (input.value || '').trim(), bad = false;
        if (input.required && !v) bad = true;
        if (input.type === 'email' && v && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v)) bad = true;
        f.classList.toggle('invalid', bad);
        input.setAttribute('aria-invalid', bad ? 'true' : 'false');
        if (bad) ok = false;
        var label = f.querySelector('label');
        if (v && label) lines.push(label.textContent.replace('*', '').trim() + ': ' + v);
      });
      if (!ok) {
        var first = form.querySelector('.invalid input, .invalid select, .invalid textarea');
        if (first) first.focus();
        return;
      }
      var subject = form.getAttribute('data-subject') || '';
      var roleSel = form.querySelector('select[name="role"]');
      if (roleSel && roleSel.value) subject += ' - ' + roleSel.value;
      var href = 'mailto:' + form.getAttribute('data-mailto') + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(lines.join('\n'));
      form.setAttribute('data-last-mailto', href);
      if (status) { status.hidden = false; status.textContent = form.getAttribute('data-ok') || ''; }
      window.location.href = href;
    });
    form.addEventListener('input', function (e) {
      var f = e.target.closest('.field');
      if (f) f.classList.remove('invalid');
    });
  });

  /* ---- careers: "Apply" buttons pick the role in the form ---- */
  doc.querySelectorAll('[data-role]').forEach(function (a) {
    a.addEventListener('click', function () {
      var sel = doc.querySelector('select[name="role"]');
      if (sel) sel.value = a.getAttribute('data-role');
    });
  });

  /* ---- distributor finder ---- */
  var finder = doc.getElementById('finder');
  if (finder) {
    var areas = {};
    try { areas = JSON.parse(finder.getAttribute('data-areas') || '{}'); } catch (e) {}
    var city = doc.getElementById('f-city'), area = doc.getElementById('f-area'), out = doc.getElementById('f-out');
    var allLabel = finder.getAttribute('data-all') || 'All areas';
    var tpl = finder.getAttribute('data-msg') || '';
    var mail = finder.getAttribute('data-mail') || '';
    function update() {
      var c = city.value;
      area.innerHTML = '';
      var o = doc.createElement('option'); o.value = ''; o.textContent = allLabel; area.appendChild(o);
      (areas[c] || []).forEach(function (a) { var x = doc.createElement('option'); x.value = a; x.textContent = a; area.appendChild(x); });
      area.disabled = !(areas[c] && areas[c].length);
      if (!c) { out.hidden = true; return; }
      var where = city.options[city.selectedIndex].text + (area.value ? ' - ' + area.value : '');
      out.hidden = false;
      out.innerHTML = '';
      var p = doc.createElement('span'); p.textContent = tpl.replace('{where}', where) + ' ';
      var a = doc.createElement('a');
      a.href = 'mailto:' + mail + '?subject=' + encodeURIComponent(where);
      a.textContent = mail;
      out.appendChild(p); out.appendChild(a);
    }
    city.addEventListener('change', update);
    area.addEventListener('change', function () {
      var where = city.options[city.selectedIndex].text + (area.value ? ' - ' + area.value : '');
      var link = out.querySelector('a'), txt = out.querySelector('span');
      if (link) link.href = 'mailto:' + mail + '?subject=' + encodeURIComponent(where);
      if (txt) txt.textContent = tpl.replace('{where}', where) + ' ';
    });
    update();
  }
})();
