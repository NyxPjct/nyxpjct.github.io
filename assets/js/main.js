/* ==========================================================================
   Nyx Project R — main.js
   Módulos: idioma, navegação, lente, revelação no scroll, filtros,
   competências, formulário, TryHackMe e estatísticas anônimas.
   Tudo é opcional: sem JS o site continua legível e navegável.
   ========================================================================== */
(function () {
  'use strict';
  var d = document, root = d.documentElement;
  var $ = function (s, c) { return (c || d).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || d).querySelectorAll(s)); };
  var RM = root.classList.contains('rm');
  var CFG = {}; try { CFG = JSON.parse(($('#nyx-config') || {}).textContent || '{}'); } catch (e) {}

  /* ---------- 1. Idioma: troca a classe do <html> e os atributos traduzidos ---------- */
  function lang() { return root.classList.contains('l-en') ? 'en' : 'pt'; }
  function applyLang(l) {
    root.classList.remove('l-pt', 'l-en'); root.classList.add('l-' + l);
    root.lang = l === 'pt' ? 'pt-BR' : 'en';
    var t = root.getAttribute('data-title-' + l); if (t) d.title = t;
    var m = $('meta[name="description"]'), md = root.getAttribute('data-desc-' + l); if (m && md) m.setAttribute('content', md);
    // atributos: data-en="aria-label:Texto|alt:Texto"; o original em PT fica guardado em data-pt
    $$('[data-en]').forEach(function (el) {
      if (!el.hasAttribute('data-pt')) {
        el.setAttribute('data-pt', el.getAttribute('data-en').split('|').map(function (p) { var k = p.split(':')[0]; return k + ':' + (el.getAttribute(k) || ''); }).join('|'));
      }
      el.getAttribute('data-' + l).split('|').forEach(function (p) { var i = p.indexOf(':'); el.setAttribute(p.slice(0, i), p.slice(i + 1)); });
    });
    $$('[data-lang-toggle]').forEach(function (b) { b.textContent = l === 'pt' ? 'EN' : 'PT'; b.setAttribute('aria-label', l === 'pt' ? 'Switch to English' : 'Mudar para português'); });
  }
  $$('[data-lang-toggle]').forEach(function (b) {
    b.addEventListener('click', function () { var l = lang() === 'pt' ? 'en' : 'pt'; try { localStorage.setItem('lang', l); } catch (e) {} applyLang(l); });
  });
  applyLang(lang());
  var T = function (pt, en) { return lang() === 'pt' ? pt : en; };

  /* ---------- 2. Navegação: fundo ao rolar, menu do celular, seção ativa ---------- */
  var nav = $('.nav'), burger = $('[data-burger]'), menu = $('#menu');
  function onScroll() { if (nav) nav.classList.toggle('scrolled', window.scrollY > 10); }
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();
  function setMenu(open) {
    if (!burger || !menu) return;
    burger.setAttribute('aria-expanded', open ? 'true' : 'false'); menu.classList.toggle('open', open);
    root.style.overflow = open ? 'hidden' : '';
  }
  if (burger) {
    burger.addEventListener('click', function () { setMenu(burger.getAttribute('aria-expanded') !== 'true'); });
    $$('a', menu).forEach(function (a) { a.addEventListener('click', function () { setMenu(false); }); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape') setMenu(false); });
    window.matchMedia('(min-width: 861px)').addEventListener('change', function () { setMenu(false); });
  }
  if ('IntersectionObserver' in window) {
    var links = $$('.menu a[href*="#"]');
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (!e.isIntersecting) return; links.forEach(function (a) { a.setAttribute('aria-current', a.hash === '#' + e.target.id ? 'true' : 'false'); }); });
    }, { rootMargin: '-45% 0px -50% 0px' });
    $$('main section[id]').forEach(function (s) { io.observe(s); });
  }

  /* ---------- 3. A lente: faixa de luz na entrada, perspectiva com o cursor, rolagem ---------- */
  var lens = $('[data-lens]');
  if (lens) {
    requestAnimationFrame(function () { lens.classList.add('lit'); });   // faixa de luz atravessa a lente
    if (!RM && window.matchMedia('(pointer: fine)').matches) {
      var tx = 0, ty = 0, raf = 0;
      window.addEventListener('pointermove', function (e) {
        tx = e.clientX / window.innerWidth - .5; ty = e.clientY / window.innerHeight - .5;
        if (!raf) raf = requestAnimationFrame(function () {
          raf = 0;
          lens.style.setProperty('--ry', (tx * 14).toFixed(2) + 'deg');
          lens.style.setProperty('--rx', (-ty * 10).toFixed(2) + 'deg');
          lens.style.setProperty('--gx', (tx * 26).toFixed(1) + 'px');
          lens.style.setProperty('--gy', (ty * 20).toFixed(1) + 'px');
        });
      }, { passive: true });
    }
    // efeito mais pesado (poeira de luz em volta da lente) só depois da primeira renderização
    if (!RM) (window.requestIdleCallback || function (f) { setTimeout(f, 600); })(specks);
  }
  function specks() {
    var cv = $('.lens-specks'); if (!cv || !cv.getContext) return;
    var ctx = cv.getContext('2d'), dpr = Math.min(window.devicePixelRatio || 1, 2), P = [], w = 0, h = 0, on = false, raf = 0;
    function size() { var r = cv.getBoundingClientRect(); w = r.width; h = r.height; cv.width = w * dpr; cv.height = h * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0); }
    size(); window.addEventListener('resize', size);
    for (var i = 0; i < 46; i++) P.push({ a: Math.random() * 6.28, r: .28 + Math.random() * .22, s: (Math.random() * .0006 + .0002) * (Math.random() < .5 ? -1 : 1), z: Math.random(), red: Math.random() < .08 });
    function frame(t) {
      ctx.clearRect(0, 0, w, h);
      P.forEach(function (p) {
        p.a += p.s * 16; var x = w / 2 + Math.cos(p.a) * p.r * w, y = h / 2 + Math.sin(p.a) * p.r * h * .9;
        var al = .15 + .45 * p.z * (.6 + .4 * Math.sin(t / 900 + p.a * 3));
        ctx.fillStyle = p.red ? 'rgba(214,28,60,' + al + ')' : 'rgba(200,190,255,' + al + ')';
        ctx.beginPath(); ctx.arc(x, y, .6 + p.z * 1.2, 0, 6.283); ctx.fill();
      });
      if (on) raf = requestAnimationFrame(frame);
    }
    cv.classList.add('on');
    var vis = new IntersectionObserver(function (es) { on = es[0].isIntersecting && !d.hidden; cancelAnimationFrame(raf); if (on) raf = requestAnimationFrame(frame); });
    vis.observe(cv);
    d.addEventListener('visibilitychange', function () { on = !d.hidden; if (on) raf = requestAnimationFrame(frame); });
  }
  // ao rolar: a lente perde intensidade e o olhar vai para a imagem do primeiro projeto
  if (lens && !RM && window.gsap && window.ScrollTrigger) {
    gsap.registerPlugin(ScrollTrigger);
    var stage = $('.lens-stage');
    gsap.to(stage, { opacity: .25, scale: .86, y: 80, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: .6 } });
    var fm = $('.feature-media img');
    if (fm) gsap.fromTo(fm, { scale: 1.14 }, { scale: 1, ease: 'none', scrollTrigger: { trigger: '.feature', start: 'top bottom', end: 'center center', scrub: .6 } });
  }

  /* ---------- 4. Revelação suave ao rolar ---------- */
  if (!RM && 'IntersectionObserver' in window) {
    var ro = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); ro.unobserve(e.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
    $$('.rise').forEach(function (el) { ro.observe(el); });
  } else $$('.rise').forEach(function (el) { el.classList.add('in'); });

  /* ---------- 5. Filtros por área (guardados na URL: ?area=...) ---------- */
  var grid = $('[data-grid]');
  if (grid) {
    var btns = $$('[data-filter]'), cards = $$('[data-area]', grid), empty = $('[data-empty]');
    var valid = btns.map(function (b) { return b.getAttribute('data-filter'); });
    function current() { var a = new URLSearchParams(location.search).get('area'); return valid.indexOf(a) > -1 ? a : 'todos'; }
    function show(area, animate) {
      btns.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-filter') === area ? 'true' : 'false'); });
      function swap() {
        var n = 0;
        cards.forEach(function (c) { var ok = area === 'todos' || c.getAttribute('data-area') === area; c.hidden = !ok; if (ok) n++; });
        if (empty) empty.hidden = n > 0;
      }
      if (!animate || RM) { swap(); return; }
      grid.classList.add('out');
      setTimeout(function () { swap(); grid.classList.remove('out'); }, 180);
    }
    function set(area, animate) {
      var u = new URL(location.href);
      if (area === 'todos') u.searchParams.delete('area'); else u.searchParams.set('area', area);
      history.replaceState(null, '', u.pathname + u.search + u.hash);
      try { sessionStorage.setItem('nyx-area', area); } catch (e) {}
      show(area, animate);
    }
    btns.forEach(function (b) { b.addEventListener('click', function () { set(b.getAttribute('data-filter'), true); }); });
    $$('[data-goto-area]').forEach(function (a) {
      a.addEventListener('click', function (e) {
        e.preventDefault(); set(a.getAttribute('data-goto-area'), false);
        var p = $('#projetos'); if (p) p.scrollIntoView({ behavior: RM ? 'auto' : 'smooth' });
      });
    });
    show(current(), false);
  }
  // no estudo de caso, "voltar" leva para a lista com o mesmo filtro
  var back = $('[data-back]');
  if (back) {
    var area = null; try { area = sessionStorage.getItem('nyx-area'); } catch (e) {}
    if (area && area !== 'todos') back.href = back.getAttribute('href').replace('#projetos', '?area=' + encodeURIComponent(area) + '#projetos');
  }

  /* ---------- 6. Competências: tocar numa tecnologia mostra onde ela foi usada ---------- */
  $$('[data-skill]').forEach(function (group) {
    var out = $('[data-used]', group), bs = $$('button.tech', group);
    bs.forEach(function (b) {
      b.addEventListener('click', function () {
        var open = b.getAttribute('aria-expanded') === 'true';
        bs.forEach(function (x) { x.setAttribute('aria-expanded', 'false'); });
        if (open) { out.hidden = true; return; }
        b.setAttribute('aria-expanded', 'true');
        var list = JSON.parse(b.getAttribute('data-projects'));
        out.innerHTML = '';
        var lab = d.createElement('span'); lab.textContent = T('Usado em', 'Used in') + ' ' + (lang() === 'pt' ? b.getAttribute('data-name-pt') : b.getAttribute('data-name-en')) + ':'; out.appendChild(lab);
        list.forEach(function (p) { var a = d.createElement('a'); a.href = p.url; a.textContent = p.name; out.appendChild(a); });
        out.hidden = false;
      });
    });
  });

  /* ---------- 7. Copiar e-mail (só aparece se houver e-mail configurado) ---------- */
  $$('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var v = b.getAttribute('data-copy'), h = $('.h', b), old = h.innerHTML;
      (navigator.clipboard ? navigator.clipboard.writeText(v) : Promise.reject()).then(function () {
        b.classList.add('copied'); h.textContent = T('E-mail copiado', 'Email copied');
        setTimeout(function () { b.classList.remove('copied'); h.innerHTML = old; }, 2200);
      }, function () { location.href = 'mailto:' + v; });
    });
  });

  /* ---------- 8. Formulário de contato (Formspree) ---------- */
  var form = $('[data-contact]');
  if (form) {
    var status = $('.form-status', form), btn = $('button[type="submit"]', form);
    var say = function (m, k) { status.className = 'form-status' + (k ? ' ' + k : ''); status.textContent = m; };
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var ok = true;
      ['name', 'email', 'message'].forEach(function (n) {
        var f = form.elements[n], bad = !f.value.trim() || (n === 'email' && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(f.value.trim()));
        f.setAttribute('aria-invalid', bad ? 'true' : 'false'); if (bad) ok = false;
      });
      if (!ok) { say(T('Confira os campos destacados.', 'Please check the highlighted fields.'), 'err'); return; }
      if (form.elements._gotcha.value) return;
      if (CFG.preview) { say(T('Prévia: o envio está desligado aqui. No site publicado a mensagem chega no seu e-mail.', 'Preview: sending is turned off here. On the live site the message reaches your inbox.'), 'ok'); return; }
      if (!CFG.form) { say(T('O envio ainda não está configurado.', 'Sending is not set up yet.'), 'err'); return; }
      btn.disabled = true; say(T('Enviando…', 'Sending…'));
      var data = new FormData(form); data.append('_subject', 'Novo contato pelo portfólio — ' + form.elements.name.value.trim());
      fetch(CFG.form, { method: 'POST', body: data, headers: { Accept: 'application/json' } })
        .then(function (r) { if (!r.ok) throw 0; form.reset(); say(T('Mensagem enviada! Respondo em breve.', 'Message sent! I will reply soon.'), 'ok'); })
        .catch(function () { say(T('Não consegui enviar agora. Tente de novo em instantes.', 'I could not send it right now. Please try again shortly.'), 'err'); })
        .then(function () { btn.disabled = false; });
    });
  }

  /* ---------- 9. TryHackMe (dados atualizados por um workflow do GitHub) ---------- */
  var thm = $$('[data-thm]');
  if (thm.length) {
    fetch(CFG.base + 'assets/data/thm.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
      if (!j) return;
      thm.forEach(function (el) { var k = el.getAttribute('data-thm'); if (j[k] != null) el.textContent = j[k]; });
    }).catch(function () {});
  }

  /* ---------- 10. Estatísticas anônimas (GoatCounter, sem cookies) ---------- */
  if (CFG.stats && location.hostname === CFG.statsHost) {
    var q = '?p=' + encodeURIComponent(location.pathname) + '&t=' + encodeURIComponent(d.title) + '&r=' + encodeURIComponent(d.referrer) + '&s=' + screen.width + ',' + screen.height + ',1&rnd=' + Math.random().toString(36).slice(2);
    if (navigator.sendBeacon) navigator.sendBeacon(CFG.stats + q); else (new Image()).src = CFG.stats + q;
  }
})();
