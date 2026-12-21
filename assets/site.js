/* VA Division A Science Olympiad — shared scripts (2026–2027 season) */
(function () {
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  };

  /* Theme (class is applied early by the inline head script) */
  function paintThemeBtn() {
    var light = document.documentElement.classList.contains('light');
    document.querySelectorAll('[data-theme-toggle]').forEach(function (b) {
      b.textContent = light ? '🌙' : '☀️';
      b.setAttribute('aria-label', light ? 'Switch to dark mode' : 'Switch to light mode');
    });
  }
  document.addEventListener('click', function (e) {
    var t = e.target.closest('[data-theme-toggle]');
    if (!t) return;
    var light = document.documentElement.classList.toggle('light');
    document.body.classList.toggle('light-mode', light);
    store.set('va-theme', light ? 'light' : 'dark');
    paintThemeBtn();
  });

  /* Nav dropdowns + burger */
  document.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-drop]');
    var open = document.querySelectorAll('.gnav-item.open');
    if (btn) {
      var item = btn.closest('.gnav-item');
      var was = item.classList.contains('open');
      open.forEach(function (el) { el.classList.remove('open'); el.querySelector('[data-drop]').setAttribute('aria-expanded', 'false'); });
      if (!was) { item.classList.add('open'); btn.setAttribute('aria-expanded', 'true'); }
      return;
    }
    if (!e.target.closest('.gnav-drop')) open.forEach(function (el) { el.classList.remove('open'); el.querySelector('[data-drop]').setAttribute('aria-expanded', 'false'); });
    var bg = e.target.closest('[data-burger]');
    if (bg) {
      var m = document.getElementById('gnav-mobile');
      var o = m.classList.toggle('open');
      bg.setAttribute('aria-expanded', o ? 'true' : 'false');
    }
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') document.querySelectorAll('.gnav-item.open').forEach(function (el) { el.classList.remove('open'); });
  });

  /* Tabs with hash support */
  var tabBtns = document.querySelectorAll('.tab-btn');
  function showTab(id, scroll) {
    var panel = document.getElementById('tab-' + id);
    if (!panel) return;
    document.querySelectorAll('.tab-panel').forEach(function (p) { p.classList.remove('active'); });
    tabBtns.forEach(function (b) { b.setAttribute('aria-selected', b.dataset.tab === id ? 'true' : 'false'); b.tabIndex = b.dataset.tab === id ? 0 : -1; });
    panel.classList.add('active');
    if (history.replaceState) history.replaceState(null, '', '#' + id);
    if (scroll) {
      var nav = document.querySelector('.tab-nav');
      var y = nav.getBoundingClientRect().top + window.scrollY - 60;
      if (window.scrollY > y) window.scrollTo({ top: y, behavior: 'smooth' });
    }
  }
  tabBtns.forEach(function (b, i) {
    b.addEventListener('click', function () { showTab(b.dataset.tab, true); });
    b.addEventListener('keydown', function (e) {
      var d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
      if (!d) return;
      var n = tabBtns[(i + d + tabBtns.length) % tabBtns.length];
      n.focus(); showTab(n.dataset.tab, false);
    });
  });
  document.addEventListener('click', function (e) {
    var a = e.target.closest('[data-goto]');
    if (a) { e.preventDefault(); showTab(a.dataset.goto, true); }
  });
  if (tabBtns.length) {
    var h = location.hash.replace('#', '');
    if (h && document.getElementById('tab-' + h)) showTab(h, false);
  }

  /* Persistent checkboxes (checklist + shopping list) */
  var pageKey = 'va27:' + location.pathname.split('/').pop();
  var saved = {};
  try { saved = JSON.parse(store.get(pageKey) || '{}'); } catch (e) { saved = {}; }
  function refreshShop() {
    var rows = document.querySelectorAll('.shop tr[data-price]');
    if (!rows.length) return;
    var n = 0, sum = 0;
    rows.forEach(function (r) { if (r.classList.contains('done')) { n++; sum += parseFloat(r.dataset.price) || 0; } });
    var fill = document.getElementById('shop-fill'), lbl = document.getElementById('shop-lbl'), tot = document.getElementById('shop-tot');
    if (fill) fill.style.width = Math.round(n / rows.length * 100) + '%';
    if (lbl) lbl.textContent = n + ' of ' + rows.length + ' items checked';
    if (tot) tot.textContent = '~$' + Math.round(sum) + ' checked';
  }
  function refreshChk() {
    var all = document.querySelectorAll('.chk');
    if (!all.length) return;
    var n = document.querySelectorAll('.chk[aria-checked=true]').length;
    var f = document.getElementById('chk-fill'), l = document.getElementById('chk-lbl');
    if (f) f.style.width = Math.round(n / all.length * 100) + '%';
    if (l) l.textContent = n + ' of ' + all.length + ' ready';
  }
  function setState(el, on) {
    el.setAttribute('aria-checked', on ? 'true' : 'false');
    var row = el.closest('tr');
    if (row) row.classList.toggle('done', on);
  }
  document.querySelectorAll('[data-key]').forEach(function (el) { if (saved[el.dataset.key]) setState(el, true); });
  refreshShop(); refreshChk();
  document.addEventListener('click', function (e) {
    var el = e.target.closest('[data-key]');
    if (!el) return;
    var on = el.getAttribute('aria-checked') !== 'true';
    setState(el, on);
    saved[el.dataset.key] = on; store.set(pageKey, JSON.stringify(saved));
    refreshShop(); refreshChk();
  });
  document.addEventListener('keydown', function (e) {
    var el = e.target.closest && e.target.closest('span[data-key]');
    if (el && (e.key === ' ' || e.key === 'Enter')) { e.preventDefault(); el.click(); }
  });
  var reset = document.querySelectorAll('[data-reset]');
  reset.forEach(function (b) {
    b.addEventListener('click', function () {
      var scope = document.querySelector(b.dataset.reset);
      scope.querySelectorAll('[data-key]').forEach(function (el) { setState(el, false); delete saved[el.dataset.key]; });
      store.set(pageKey, JSON.stringify(saved)); refreshShop(); refreshChk();
    });
  });

  /* Flashcards + vocab filter */
  document.addEventListener('click', function (e) {
    var f = e.target.closest('.flash');
    if (f) f.classList.toggle('flip');
  });
  document.addEventListener('keydown', function (e) {
    var f = e.target.closest && e.target.closest('.flash');
    if (f && (e.key === 'Enter' || e.key === ' ')) { e.preventDefault(); f.classList.toggle('flip'); }
  });
  var vf = document.getElementById('vocab-filter');
  if (vf) vf.addEventListener('input', function () {
    var q = vf.value.trim().toLowerCase();
    document.querySelectorAll('[data-term]').forEach(function (el) {
      el.style.display = !q || el.dataset.term.indexOf(q) > -1 ? '' : 'none';
    });
  });
  var flipAll = document.getElementById('flip-all');
  if (flipAll) flipAll.addEventListener('click', function () {
    var cards = document.querySelectorAll('.flash');
    var any = Array.prototype.some.call(cards, function (c) { return !c.classList.contains('flip'); });
    cards.forEach(function (c) { c.classList.toggle('flip', any); });
  });

  /* Landing page filters */
  document.querySelectorAll('.filters').forEach(function (bar) {
    bar.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      bar.querySelectorAll('button').forEach(function (x) { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      var grid = document.getElementById(bar.dataset.grid), f = b.dataset.f;
      grid.querySelectorAll('.ecard').forEach(function (c) { c.style.display = f === 'all' || (c.dataset.f || '').indexOf(f) > -1 ? '' : 'none'; });
    });
  });

  /* Practice tests */
  var test = document.getElementById('test');
  if (test) {
    var key = JSON.parse(document.getElementById('answer-key').textContent);
    var tf = {};
    var total = key.mc.length + key.tf.length + key.fill.length;
    function answered() {
      var n = 0;
      key.mc.forEach(function (a, i) { if (test.querySelector('input[name=mc' + i + ']:checked')) n++; });
      key.tf.forEach(function (a, i) { if (tf[i] !== undefined) n++; });
      key.fill.forEach(function (a, i) { if (document.getElementById('f' + i).value.trim()) n++; });
      return n;
    }
    function prog() {
      var n = answered(), p = Math.round(n / total * 100);
      document.getElementById('t-fill').style.width = p + '%';
      document.getElementById('t-count').textContent = n + ' of ' + total + ' answered';
      document.getElementById('t-pct').textContent = p + '%';
    }
    test.addEventListener('change', prog);
    test.addEventListener('input', prog);
    test.addEventListener('click', function (e) {
      var b = e.target.closest('.tfb'); if (!b || test.classList.contains('graded')) return;
      var i = +b.dataset.q;
      b.parentNode.querySelectorAll('.tfb').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      tf[i] = b.dataset.v === 'true'; prog();
    });
    document.getElementById('submit').addEventListener('click', function () {
      var left = total - answered();
      if (left > 0 && !confirm(left + ' question' + (left > 1 ? 's are' : ' is') + ' still blank. Submit anyway?')) return;
      var s = { mc: 0, tf: 0, fill: 0 };
      key.mc.forEach(function (a, i) {
        var card = document.getElementById('q-mc' + i);
        var sel = test.querySelector('input[name=mc' + i + ']:checked');
        test.querySelectorAll('input[name=mc' + i + ']').forEach(function (r) {
          if (+r.value === a) r.closest('.opt').classList.add('c-ok');
          r.disabled = true;
        });
        if (sel && +sel.value === a) { s.mc++; card.classList.add('ok'); }
        else { if (sel) sel.closest('.opt').classList.add('c-no'); card.classList.add('no'); }
      });
      key.tf.forEach(function (a, i) {
        var card = document.getElementById('q-tf' + i);
        card.querySelectorAll('.tfb').forEach(function (b) {
          var v = b.dataset.v === 'true';
          if (v === a) b.classList.add('c-ok');
          else if (tf[i] === v) b.classList.add('c-no');
          b.disabled = true;
        });
        if (tf[i] === a) { s.tf++; card.classList.add('ok'); } else card.classList.add('no');
      });
      key.fill.forEach(function (accepts, i) {
        var el = document.getElementById('f' + i), card = document.getElementById('q-f' + i);
        var v = el.value.trim().toLowerCase().replace(/[.!]+$/, '').replace(/\s+/g, ' ');
        var good = v && accepts.some(function (a) { return v === a || v.replace(/^(the|a|an) /, '') === a || (v.length > 3 && v.indexOf(a) > -1 && a.length > 3); });
        el.classList.add(good ? 'c-ok' : 'c-no'); card.classList.add(good ? 'ok' : 'no'); el.readOnly = true;
        if (good) s.fill++;
      });
      test.classList.add('graded', 'done');
      var score = s.mc + s.tf + s.fill, pct = Math.round(score / total * 100);
      var name = (document.getElementById('sname').value || '').trim();
      var msg = pct >= 90 ? '🏆 Outstanding — you are competition ready!' : pct >= 75 ? '🌟 Great work — review the ones you missed.' : pct >= 60 ? '👍 Good start — study the Study Guide tab and try again.' : '📚 Keep going — review the study guide and slides, then retake.';
      document.getElementById('s-big').textContent = score + ' / ' + total;
      document.getElementById('s-pct').textContent = pct + '% correct' + (name ? ' — ' + name : '');
      document.getElementById('s-msg').textContent = msg;
      document.getElementById('s-mc').textContent = 'Multiple choice ' + s.mc + '/' + key.mc.length;
      document.getElementById('s-tf').textContent = 'True / False ' + s.tf + '/' + key.tf.length;
      document.getElementById('s-fill').textContent = 'Fill in ' + s.fill + '/' + key.fill.length;
      document.getElementById('submit').style.display = 'none';
      var sc = document.getElementById('score'); sc.style.display = 'block';
      sc.scrollIntoView({ behavior: 'smooth', block: 'center' });
    });
    prog();
  }

  paintThemeBtn();
})();
