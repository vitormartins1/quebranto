/* QUEBRANTO landing. No text lives here: every label comes from the HTML (data-* attributes), so the four languages stay in data/i18n. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var saveData = !!(navigator.connection && navigator.connection.saveData);
  // Test switches, by exact parameter name (?foto, ?still, ?attract). A campaign link such as ?utm_campaign=fotos never matches one.
  var params; try { params = new URLSearchParams(location.search); } catch (e) { params = null; }
  function flag(name) { return !!params && params.has(name); }
  var store = {
    get: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private window: the page works without it */ } }
  };
  function play(v) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
  // (24/12/2026) a hardware VP9 decoder may fail in the middle of a valid .webm: the browser does not try the next <source> then, so we do, once
  function mp4OnError(v) {
    v.addEventListener('error', function () {
      if (v.dataset.fell || !/\.webm(\?|$)/.test(v.currentSrc || '')) return;
      v.dataset.fell = '1'; v.src = v.currentSrc.replace(/\.webm/, '.mp4'); v.load();
      if (v.dataset.stopped !== '1') play(v);
    });
  }

  /* ---------- 1. the eye: asleep at the top, awake at the end ---------- */
  function lid(o) { return 'M22 59Q60 ' + (70 - 48 * o).toFixed(1) + ' 98 59Q60 83 22 59Z'; }
  function Eye(svg) { this.paths = $$('.eye-lid', svg); this.o = 0; this.to = 0; this.raf = 0; }
  Eye.prototype.draw = function (o) { var d = lid(o); this.paths.forEach(function (p) { p.setAttribute('d', d); }); };
  Eye.prototype.set = function (o) { this.o = this.to = o; this.draw(o); };
  Eye.prototype.go = function (to) {
    this.to = to;
    if (calm) { this.set(to); return; }
    if (this.raf) return;
    var self = this;
    (function step() {
      var d = self.to - self.o;
      if (Math.abs(d) < 0.004) { self.set(self.to); self.raf = 0; return; }
      self.o += d * 0.11; self.draw(self.o);
      self.raf = requestAnimationFrame(step);
    })();
  };
  var eyes = {};
  $$('.js-eye').forEach(function (svg) { eyes[svg.dataset.eye] = new Eye(svg); });
  if (eyes.end) eyes.end.set(1);

  var hovering = false;
  function peek() { // she stirs in her sleep
    if (hovering || !eyes.hero || document.hidden) return;
    eyes.hero.go(0.3);
    setTimeout(function () { if (!hovering) eyes.hero.go(0); }, 900);
  }
  if (!calm) setInterval(peek, 6500);
  var actions = $('#title-actions');
  if (actions && eyes.hero) { // the eye half-opens when a hand reaches for a button
    var stir = function (on) { hovering = on; eyes.hero.go(on ? 0.5 : 0); };
    actions.addEventListener('pointerenter', function () { stir(true); });
    actions.addEventListener('pointerleave', function () { stir(false); });
    actions.addEventListener('focusin', function () { stir(true); });
    actions.addEventListener('focusout', function () { stir(false); });
  }
  // the last eye is the Cuca's: a gold iris that follows the pointer
  var endSvg = $('.js-eye[data-eye="end"]'), iris = endSvg && $('.eye-iris', endSvg);
  if (iris && !calm) {
    var want = null;
    window.addEventListener('pointermove', function (e) {
      if (want) { want = e; return; }
      want = e;
      requestAnimationFrame(function () {
        var r = endSvg.getBoundingClientRect(), ev = want; want = null;
        if (r.bottom < -200 || r.top > window.innerHeight + 200) return;
        var dx = (ev.clientX - (r.left + r.width / 2)) / window.innerWidth, dy = (ev.clientY - (r.top + r.height / 2)) / window.innerHeight;
        var x = Math.max(-1, Math.min(1, dx * 2.4)) * 15, y = Math.max(-1, Math.min(1, dy * 2.4)) * 5;
        iris.setAttribute('transform', 'translate(' + x.toFixed(1) + ' ' + y.toFixed(1) + ')');
      });
    }, { passive: true });
  }

  /* ---------- 2. bar: solid after the title, eye opens with the scroll, current act ---------- */
  var bar = $('#bar'), title = $('#top');
  function onScroll() {
    var y = window.scrollY, max = document.documentElement.scrollHeight - window.innerHeight;
    bar.classList.toggle('is-solid', y > title.offsetHeight - 120);
    if (eyes.scroll) eyes.scroll.go(Math.max(0, Math.min(1, max > 0 ? y / max : 0)));
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();
  if ('IntersectionObserver' in window) {
    var actLinks = $$('.bar-acts a');
    var actIO = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        actLinks.forEach(function (a) {
          if (a.getAttribute('href') === '#' + e.target.id) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
        });
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    $$('section.act').forEach(function (s) { actIO.observe(s); });
  }

  /* ---------- 3. motion: one switch for the whole page, one button per loop ---------- */
  var reel = $('#reel'), motionBtn = $('#motion-toggle');
  var loops = $$('video.loop');
  var motionOff = calm || saveData || store.get('qb-motion') === 'off' || flag('still'); // ?still: nothing moves, and the button says so
  var playerOpen = false;
  function arm(v) { // attach the sources only when the loop is about to be needed
    if (v.dataset.armed) return; v.dataset.armed = '1';
    if ($('source', v) || !v.dataset.src) return; // the sources are in the HTML (so the loops also work without this script); preload="none" keeps them unfetched until play
    ['webm', 'mp4'].forEach(function (ext) {
      var s = document.createElement('source'); s.src = v.dataset.src + '.' + ext; s.type = 'video/' + ext; v.appendChild(s);
    });
    v.load();
  }
  function loopBtn(v) { return $('.loop-toggle', v.parentNode); }
  function setLoop(v, on) {
    var b = loopBtn(v);
    if (on) { arm(v); play(v); } else v.pause();
    if (b) { b.setAttribute('aria-pressed', String(!on)); b.setAttribute('aria-label', on ? b.dataset.pause : b.dataset.play); }
  }
  function wants(v) { return !motionOff && !playerOpen && v.dataset.stopped !== '1' && v.dataset.seen === '1'; }
  loops.forEach(function (v) {
    var b = loopBtn(v);
    mp4OnError(v);
    if (b) b.addEventListener('click', function () {
      var on = v.paused;
      v.dataset.stopped = on ? '' : '1';
      setLoop(v, on);
    });
    if (motionOff && b) { b.setAttribute('aria-pressed', 'true'); b.setAttribute('aria-label', b.dataset.play); }
  });
  if ('IntersectionObserver' in window) {
    var loopIO = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        var v = e.target; v.dataset.seen = e.isIntersecting ? '1' : '';
        if (wants(v)) setLoop(v, true); else if (!e.isIntersecting) v.pause();
      });
    }, { rootMargin: '160px 0px', threshold: 0.2 });
    loops.forEach(function (v) { loopIO.observe(v); });
  }

  /* ---------- 4. attract mode: the title screen falls into gameplay about a second after it paints ---------- */
  var caps = $$('.reel-cap-line[data-from]'), capPlate = $('.reel-cap-line[data-cap="plate"]');
  function caption() {
    if (!reel || !title.classList.contains('is-reel')) return;
    var t = reel.currentTime;
    if (capPlate) capPlate.classList.remove('is-on');
    caps.forEach(function (c) { c.classList.toggle('is-on', t >= +c.dataset.from && t < +c.dataset.to); });
  }
  function startReel() {
    if (!reel || reel.dataset.on) return;
    reel.dataset.on = '1';
    mp4OnError(reel);
    var base = window.matchMedia('(max-width: 699px)').matches ? reel.dataset.srcM : reel.dataset.src;
    ['webm', 'mp4'].forEach(function (ext) {
      var s = document.createElement('source'); s.src = base + '.' + ext; s.type = 'video/' + ext; reel.appendChild(s);
    });
    reel.addEventListener('playing', function () { title.classList.add('is-reel'); caption(); }, { once: true });
    reel.addEventListener('timeupdate', caption);
    reel.load(); play(reel);
  }
  function setMotion(off) {
    motionOff = off;
    if (motionBtn) { motionBtn.setAttribute('aria-pressed', String(off)); motionBtn.textContent = off ? motionBtn.dataset.play : motionBtn.dataset.pause; }
    if (reel) { if (off) reel.pause(); else { startReel(); play(reel); } }
    loops.forEach(function (v) { if (off) setLoop(v, false); else if (wants(v)) setLoop(v, true); });
  }
  if (motionBtn) {
    motionBtn.hidden = false;
    if (motionOff) { motionBtn.setAttribute('aria-pressed', 'true'); motionBtn.textContent = motionBtn.dataset.play; }
    motionBtn.addEventListener('click', function () {
      var off = !motionOff; store.set('qb-motion', off ? 'off' : 'on'); setMotion(off);
    });
  }
  if (reel && !motionOff) {
    var kick = function () { setTimeout(function () { if (!motionOff) startReel(); }, flag('attract') ? 0 : 700); };
    if (document.readyState === 'complete') kick(); else window.addEventListener('load', kick);
  }
  if (reel && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (es) {
      if (!reel.dataset.on || motionOff || playerOpen) return;
      if (es[0].isIntersecting) play(reel); else reel.pause();
    }).observe(title);
  }

  /* ---------- 5. trailers: nothing from YouTube loads before the click ---------- */
  var player = $('#player'), frame = $('#player-frame'), playerLink = $('#player-link'), lastFocus = null;
  $$('[data-trailer]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      if (!player || !player.showModal) return; // no <dialog>: the link opens YouTube
      e.preventDefault();
      var id = a.dataset.trailer, f = document.createElement('iframe');
      f.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0&hl=' + document.documentElement.lang;
      f.title = player.dataset.title; f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen'; f.allowFullscreen = true;
      f.referrerPolicy = 'strict-origin-when-cross-origin';
      frame.textContent = ''; frame.appendChild(f); playerLink.href = 'https://youtu.be/' + id;
      playerOpen = true; lastFocus = a;
      if (reel) reel.pause();
      loops.forEach(function (v) { v.pause(); });
      player.showModal();
    });
  });
  if (player) player.addEventListener('close', function () {
    frame.textContent = ''; playerOpen = false;
    if (!motionOff) {
      if (reel && reel.dataset.on && title.getBoundingClientRect().bottom > 0) play(reel);
      loops.forEach(function (v) { if (wants(v)) setLoop(v, true); });
    }
    if (lastFocus) lastFocus.focus();
  });

  /* ---------- 6. stills viewer: previous, next, counter, arrow keys ---------- */
  var viewer = $('#viewer'), viewerImg = $('#viewer-img'), count = $('#viewer-count'), viewerScroll = $('#viewer-scroll');
  var stills = [], at = 0, opener = null;
  var narrow = window.matchMedia('(max-width: 699px)');
  function zoom(on) { // phones only: the still opens whole; a tap blows it up and it scrolls sideways from its centre
    if (!viewerScroll) return;
    viewerScroll.classList.toggle('is-zoomed', on);
    if (on) requestAnimationFrame(function () { viewerScroll.scrollLeft = (viewerScroll.scrollWidth - viewerScroll.clientWidth) / 2; });
  }
  function show(i) {
    at = (i + stills.length) % stills.length;
    var a = stills[at];
    zoom(false);
    viewerImg.src = a.href; viewerImg.alt = $('img', a).alt;
    count.textContent = (at + 1) + ' ' + count.dataset.of + ' ' + stills.length;
  }
  $$('a[data-zoom]').forEach(function (a) {
    a.addEventListener('click', function (e) {
      if (!viewer || !viewer.showModal) return;
      e.preventDefault(); opener = a;
      // the stills page through each other; a screen opened from the text is shown alone
      stills = a.closest('#stills-grid') ? $$('#stills-grid a[data-zoom]') : [a];
      $('#viewer-prev').hidden = $('#viewer-next').hidden = count.hidden = stills.length < 2;
      show(stills.indexOf(a)); viewer.showModal();
    });
  });
  if (viewer) {
    viewerImg.addEventListener('click', function () { if (narrow.matches) zoom(!viewerScroll.classList.contains('is-zoomed')); });
    $('#viewer-prev').addEventListener('click', function () { show(at - 1); });
    $('#viewer-next').addEventListener('click', function () { show(at + 1); });
    viewer.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') { e.preventDefault(); show(at - 1); }
      if (e.key === 'ArrowRight') { e.preventDefault(); show(at + 1); }
    });
    viewer.addEventListener('close', function () { zoom(false); viewerImg.removeAttribute('src'); if (opener) opener.focus(); });
  }
  [player, viewer].forEach(function (d) {
    if (d) d.addEventListener('click', function (e) { if (e.target === d) d.close(); });
  });

  /* ---------- 7. the game in four languages ---------- */
  var shot = $('#tongues-shot'), shown = document.querySelector('[data-tongue].is-on');
  $$('[data-tongue]').forEach(function (b) {
    b.addEventListener('click', function () {
      if (!shot || b === shown) return;
      var from = 'ui-legends-' + shown.dataset.tongue + '-', to = 'ui-legends-' + b.dataset.tongue + '-';
      $$('source, img, a', shot).forEach(function (el) {
        ['srcset', 'src', 'href'].forEach(function (k) { var v = el.getAttribute(k); if (v) el.setAttribute(k, v.split(from).join(to)); });
      });
      $$('[data-tongue]').forEach(function (x) { var on = x === b; x.classList.toggle('is-on', on); x.setAttribute('aria-pressed', String(on)); });
      shown = b;
    });
  });

  /* ---------- 8. languages: the choice is remembered; the browser's language is only ever a suggestion ---------- */
  var langBox = $('#lang');
  if (langBox) {
    document.addEventListener('click', function (e) { if (langBox.open && !langBox.contains(e.target)) langBox.open = false; });
    langBox.addEventListener('keydown', function (e) { if (e.key === 'Escape' && langBox.open) { langBox.open = false; $('summary', langBox).focus(); } });
  }
  $$('a[data-lang]').forEach(function (a) { a.addEventListener('click', function () { store.set('qb-lang', a.dataset.lang); }); });
  (function suggest() {
    var box = $('#suggest'), raw = $('#lang-data');
    if (!box || !raw) return;
    var data; try { data = JSON.parse(raw.textContent); } catch (e) { return; }
    var chosen = store.get('qb-lang'), target = null;
    if (chosen) { // they picked a language before and landed on another page (a shared link): offer theirs
      if (chosen !== data.current) target = data.langs.filter(function (l) { return l.code === chosen; })[0];
    } else if (!store.get('qb-lang-asked')) {
      var prefs = navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || ''];
      for (var i = 0; i < prefs.length && !target; i++) {
        var p = String(prefs[i]).toLowerCase().split('-')[0];
        var hit = data.langs.filter(function (l) { return l.match === p; })[0];
        if (hit) { if (hit.code !== data.current) target = hit; break; }
      }
    }
    if (!target || sessionAsked() || flag('foto')) return;
    var text = $('#suggest-text'), go = $('#suggest-go'), x = $('#suggest-x');
    text.textContent = target.text; text.lang = target.html_lang;
    go.textContent = target.go; go.lang = target.html_lang; go.href = target.href; go.hreflang = target.html_lang;
    x.setAttribute('aria-label', target.dismiss);
    go.addEventListener('click', function () { store.set('qb-lang', target.code); });
    x.addEventListener('click', function () { // staying is a choice too
      box.hidden = true; store.set('qb-lang', data.current); store.set('qb-lang-asked', '1');
      try { sessionStorage.setItem('qb-lang-asked', '1'); } catch (e) { /* fine */ }
    });
    box.hidden = false;
    function sessionAsked() { try { return sessionStorage.getItem('qb-lang-asked') === '1'; } catch (e) { return false; } }
  })();

  /* ---------- 10. for photographing the page: ?foto loads every lazy image at once (?still keeps the title plate, ?attract starts the reel now) ---------- */
  if (flag('foto')) $$('img').forEach(function (im) { im.loading = 'eager'; im.decoding = 'sync'; });

  /* ---------- 9. copy the e-mail ---------- */
  $$('.copy').forEach(function (b) {
    if (!navigator.clipboard) return;
    b.hidden = false;
    var label = b.textContent;
    b.addEventListener('click', function () {
      navigator.clipboard.writeText(b.dataset.copy).then(function () {
        b.textContent = b.dataset.done; setTimeout(function () { b.textContent = label; }, 1800);
      }, function () { /* clipboard refused: the address is selectable text right beside the button */ });
    });
  });
})();
