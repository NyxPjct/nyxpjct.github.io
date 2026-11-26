#!/usr/bin/env python3
"""
Gerador do portfólio Nyx Project R (site estático, sem dependências além do Python 3).

    python3 build.py              # gera o site publicável em ./dist
    python3 build.py --preview    # gera uma prévia: faixa "Prévia", formulário desligado,
                                  # marcações nos textos a revisar e links com index.html

Conteúdo editável em ./content (JSON). Código da página em ./src. Arquivos fixos em ./static.
"""
import glob, html, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PREVIEW = '--preview' in sys.argv
OUT = os.path.join(HERE, sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else 'dist')
YEAR = 2026


def load(p):
    with open(os.path.join(HERE, 'content', p), encoding='utf-8') as f:
        return json.load(f)


SITE = load('site.json')
AREAS = load('areas.json')['areas']
AREA = {a['id']: a for a in AREAS}
SKILLS = load('skills.json')
PROJECTS = sorted([load(os.path.relpath(p, os.path.join(HERE, 'content'))) for p in glob.glob(os.path.join(HERE, 'content/projects/*.json'))], key=lambda p: p.get('order', 99))
READY = [p for p in PROJECTS if p.get('status') == 'pronto']          # só projetos prontos ganham página
SOON = [p for p in PROJECTS if p.get('status') == 'em-breve']
FEATURED = next((p for p in READY if p.get('featured')), READY[0] if READY else None)
FORM = SITE['contact'].get('form_endpoint', '')
COLORS = {}  # classe -> cor; vira assets/css/theme.css (sem estilo inline, por causa da CSP)


def cc(key, color):
    """Classe CSS que define --c para uma área ou projeto."""
    k = 'c-' + re.sub(r'[^a-z0-9-]', '', key.lower())
    COLORS[k] = color
    return k

e = lambda s: html.escape(str(s), quote=True)


def tr(v, l):
    """Texto de um campo {pt, en} (ou string única)."""
    return v.get(l, '') if isinstance(v, dict) else (v or '')


def L(v, tag='span', cls='', attrs=''):
    """Renderiza o texto nos dois idiomas; o CSS mostra só o ativo."""
    c = f' class="{cls}"' if cls else ''
    a = f' {attrs}' if attrs else ''
    pt, en = tr(v, 'pt'), tr(v, 'en')
    if pt == en:
        return f'<{tag}{c}{a}>{pt}</{tag}>'
    return f'<{tag}{c}{a} data-l="pt">{pt}</{tag}><{tag}{c}{a} data-l="en" lang="en">{en}</{tag}>'


def LE(v, tag='span', cls=''):
    """Como L(), escapando o texto."""
    return L({'pt': e(tr(v, 'pt')), 'en': e(tr(v, 'en'))}, tag, cls)


def attr_en(**kw):
    """data-en="atributo:Texto|...": o script troca os atributos quando o idioma é inglês."""
    return 'data-en="' + e('|'.join(f'{k.replace("_", "-")}:{v}' for k, v in kw.items())) + '"'


def has(v):
    return bool(tr(v, 'pt') or tr(v, 'en')) if isinstance(v, dict) else bool(v)


def page_url(p, base):
    return f'{base}projetos/{p["slug"]}/' + ('index.html' if PREVIEW else '')


def home_url(base):
    return base + ('index.html' if PREVIEW else '')


def tech_en(t):
    return SKILLS.get('translations', {}).get(t, t)


# ---------- ícones ----------
ICON = {
    'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
    'ext': '<path d="M7 17L17 7M8 7h9v9"/>',
    'back': '<path d="M19 12H5M11 18l-6-6 6-6"/>',
    'lock': '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
    'gamepad': '<rect x="2.5" y="7" width="19" height="11" rx="5"/><path d="M7 11v3M5.5 12.5h3M15.5 11.5h.01M18 13.5h.01"/>',
    'copy': '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V6a2 2 0 0 0-2-2H6a2 2 0 0 0-2 2v8a2 2 0 0 0 2 2h2"/>',
}


def ic(k, cls=''):
    c = f' class="{cls}"' if cls else ''
    return f'<svg{c} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[k]}</svg>'


BRAND_MARK = ('<svg viewBox="0 0 400 430" aria-hidden="true"><path d="M78 20 L150 118 L200 104 L250 118 L322 20 L338 170 L382 232 L300 292 L226 392 L200 410 L174 392 L100 292 L18 232 L62 170 Z" '
              'fill="#120f1c" stroke="currentColor" stroke-width="26" stroke-linejoin="round"/>'
              '<path d="M116 212 L178 232 L152 248 L120 236 Z M284 212 L222 232 L248 248 L280 236 Z" fill="#a78bfa"/></svg>')


# ---------- imagens responsivas ----------
def img(src, alt, base, sizes='100vw', cls='', lazy=True, eager_high=False, w=None, h=None):
    """<img> com srcset quando existem variantes (geradas por tools/images.py)."""
    name, ext = os.path.splitext(src)
    variants = []
    for wd in (480, 960, 1440):
        v = f'assets/img/{os.path.basename(name)}-{wd}.webp'
        if os.path.exists(os.path.join(HERE, 'static', v)):
            variants.append((wd, v))
    srcset = f' srcset="{", ".join(f"{base}{v} {wd}w" for wd, v in variants)}" sizes="{sizes}"' if variants else ''
    dims = ''
    if w is None and ext != '.svg':
        try:
            from PIL import Image  # opcional: só para gravar largura/altura
            with Image.open(os.path.join(HERE, 'static', src)) as im:
                w, h = im.size
        except Exception:
            pass
    if w:
        dims = f' width="{w}" height="{h}"'
    load_attr = ' loading="lazy" decoding="async"' if lazy else (' fetchpriority="high"' if eager_high else '')
    c = f' class="{cls}"' if cls else ''
    alt_pt, alt_en = tr(alt, 'pt'), tr(alt, 'en')
    en = f' {attr_en(alt=alt_en)}' if alt_en and alt_en != alt_pt else ''
    return f'<img src="{base}{src}"{srcset} alt="{e(alt_pt)}"{en}{dims}{load_attr}{c}>'


# ---------- cabeçalho do documento ----------
def csp():
    connect = ["'self'"]
    if FORM and not PREVIEW:
        connect.append('https://formspree.io')
    if SITE.get('stats_url') and not PREVIEW:
        connect.append('https://nyxpjct.goatcounter.com')
    pol = ["default-src 'none'", "script-src 'self'", "style-src 'self'", "img-src 'self' data:" + (' https://nyxpjct.goatcounter.com' if not PREVIEW else ''),
           "font-src 'self'", "connect-src " + ' '.join(connect), "base-uri 'none'", "form-action 'self'" + (' https://formspree.io' if FORM and not PREVIEW else ''),
           "object-src 'none'", "manifest-src 'self'"]
    if not PREVIEW:
        pol.append('upgrade-insecure-requests')
    return '; '.join(pol)


def head(base, title, desc, path, og_img, jsonld, extra=''):
    url = SITE['url'] + '/' + path
    t_pt, t_en, d_pt, d_en = tr(title, 'pt'), tr(title, 'en'), tr(desc, 'pt'), tr(desc, 'en')
    cfg = {'base': base, 'form': FORM, 'preview': PREVIEW, 'stats': SITE.get('stats_url', ''), 'statsHost': SITE.get('stats_host', '')}
    return f'''<!DOCTYPE html>
<html lang="pt-BR" data-title-pt="{e(t_pt)}" data-title-en="{e(t_en)}" data-desc-pt="{e(d_pt)}" data-desc-en="{e(d_en)}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="{csp()}">
<meta name="referrer" content="strict-origin-when-cross-origin">
<title>{e(t_pt)}</title>
<meta name="description" content="{e(d_pt)}">
<meta name="author" content="{e(SITE['name'])}">
<meta name="theme-color" content="#0b0b0e">
<meta name="color-scheme" content="dark">
{'<meta name="robots" content="noindex">' if PREVIEW else ''}
<link rel="canonical" href="{url}">
<link rel="icon" href="{base}favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(SITE['name'])}">
<meta property="og:locale" content="pt_BR">
<meta property="og:locale:alternate" content="en_US">
<meta property="og:title" content="{e(t_pt)}">
<meta property="og:description" content="{e(d_pt)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE['url']}/{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{base}assets/css/main.css">
<link rel="stylesheet" href="{base}assets/css/theme.css">
<script src="{base}assets/js/early.js"></script>
<script src="{base}assets/vendor/gsap.min.js" defer></script>
<script src="{base}assets/vendor/ScrollTrigger.min.js" defer></script>
<script src="{base}assets/js/main.js" defer></script>
<script type="application/json" id="nyx-config">{json.dumps(cfg)}</script>
<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>
{extra}</head>'''


def nav(base, on_home):
    h = '' if on_home else home_url(base)
    links = [('#projetos', {'pt': 'Projetos', 'en': 'Projects'}), ('#areas', {'pt': 'Áreas', 'en': 'Areas'}),
             ('#sobre', {'pt': 'Sobre', 'en': 'About'}), ('#contato', {'pt': 'Contato', 'en': 'Contact'})]
    items = ''.join(f'<a href="{h}{a}">{L(t)}</a>' for a, t in links)
    return f'''<a class="skip" href="#conteudo">{L({'pt': 'Pular para o conteúdo', 'en': 'Skip to content'})}</a>
<header class="nav">
  <div class="nav-in wrap">
    <a class="brand" href="{h or '#inicio'}" aria-label="{e(SITE['name'])}">{BRAND_MARK}<span>{e(SITE['name'])}</span></a>
    <nav class="menu" id="menu" aria-label="Principal" {attr_en(aria_label='Main')}>{items}</nav>
    <div class="nav-actions">
      <button class="lang" type="button" data-lang-toggle aria-label="Switch to English">EN</button>
      <button class="burger" type="button" data-burger aria-controls="menu" aria-expanded="false" aria-label="Menu"><span></span><span></span><span></span></button>
    </div>
  </div>
</header>'''


def footer(base, on_home):
    h = '' if on_home else home_url(base)
    links = [('#projetos', {'pt': 'Projetos', 'en': 'Projects'}), ('#areas', {'pt': 'Áreas', 'en': 'Areas'}),
             ('#sobre', {'pt': 'Sobre', 'en': 'About'}), ('#contato', {'pt': 'Contato', 'en': 'Contact'})]
    return f'''<footer class="footer">
  <div class="wrap footer-in">
    <span>© {YEAR} {e(SITE['name'])}</span>
    <nav aria-label="Rodapé" {attr_en(aria_label='Footer')}>{''.join(f'<a href="{h}{a}">{L(t)}</a>' for a, t in links)}<a href="{base}.well-known/security.txt">security.txt</a></nav>
  </div>
</footer>
{'<div class="preview-bar" role="status">' + L({'pt': 'Prévia — ainda não publicada', 'en': 'Preview — not published yet'}) + '</div>' if PREVIEW else ''}
</body>
</html>'''


def review(p, field):
    """Na prévia, marca textos escritos por mim que precisam da sua confirmação."""
    if PREVIEW and field in p.get('review', []):
        return '<span class="review">' + L({'pt': 'prévia · confirmar texto', 'en': 'preview · confirm text'}) + '</span>'
    return ''


# ---------- a lente ----------
def lens():
    ticks = []
    for i in range(120):
        a = i * 3
        r1 = 188.5 if i % 10 == 0 else 192.5
        import math
        x1, y1 = 200 + r1 * math.sin(math.radians(a)), 200 - r1 * math.cos(math.radians(a))
        x2, y2 = 200 + 197 * math.sin(math.radians(a)), 200 - 197 * math.cos(math.radians(a))
        if 168 < a < 192:  # espaço para a máscara kitsune no alto da borda
            continue
        ticks.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}"/>')
    kitsune = ''
    if SITE.get('identity', {}).get('kitsune'):
        # máscara kitsune gravada na borda, embaixo (a lente gira no espaço, então fica visível)
        kitsune = ('<g class="kitsune" transform="translate(188 383)">'
                   '<path d="M0 0 L6 5 L9.5 5 L12 7 L14.5 5 L18 5 L24 0 L22.5 8 L15.5 13.5 L12 15 L8.5 13.5 L1.5 8 Z"/>'
                   '<path d="M5.5 8.6 L9.6 9.4 M18.5 8.6 L14.4 9.4 M12 9.2 L12 11.8"/></g>')
    return f'''<div class="lens-stage" aria-hidden="true">
      <canvas class="lens-specks"></canvas>
      <div class="lens" data-lens>
        <div class="lens-shadow"></div>
        <div class="ring ring-outer"></div>
        <div class="ring ring-edge"></div>
        <div class="ring ring-mid"></div>
        <div class="ring ring-step"></div>
        <div class="glass">
          <div class="glass-iris"></div>
          <div class="glass-core"></div>
          <div class="glint glint-arc"></div>
          <div class="glint glint-v"></div>
          <div class="glint glint-w"></div>
          <div class="glint glint-r"></div>
          <div class="sweep"></div>
        </div>
        <svg class="engrave" viewBox="0 0 400 400">
          <defs><path id="lens-arc" d="M 18 200 A 182 182 0 0 1 382 200"/></defs>
          <g class="ticks">{''.join(ticks)}</g>
          <text><textPath href="#lens-arc" startOffset="50%" text-anchor="middle">NYX PROJECT R · 1:1.4 · Ø 72 · OPTIC 01</textPath></text>
          {kitsune}
        </svg>
      </div>
    </div>'''


# ---------- a raposa (peça central) ----------
# Máscara kitsune de frente, no mesmo material da lente: borda de metal escovado,
# vidro fumê, reflexos violeta e um pequeno reflexo vermelho. Desenhada em SVG.
FOX_OUTLINE = 'M78 20 L150 118 L200 104 L250 118 L322 20 L338 170 L382 232 L300 292 L226 392 L200 410 L174 392 L100 292 L18 232 L62 170 Z'


def fox():
    o = FOX_OUTLINE
    return f'''<div class="lens-stage" aria-hidden="true">
      <canvas class="lens-specks"></canvas>
      <div class="lens fox-piece" data-lens>
        <div class="lens-shadow"></div>
        <svg class="fox-svg" viewBox="0 0 400 430">
          <defs>
            <linearGradient id="fx-metal" x1="0" y1="0" x2="1" y2="1">
              <stop offset="0" stop-color="#2a2b31"/><stop offset=".18" stop-color="#c9ccd4"/><stop offset=".32" stop-color="#3c3e46"/>
              <stop offset=".5" stop-color="#9aa0aa"/><stop offset=".66" stop-color="#25262c"/><stop offset=".82" stop-color="#b9bcc6"/><stop offset="1" stop-color="#1d1e23"/>
            </linearGradient>
            <radialGradient id="fx-glass" cx="50%" cy="52%" r="62%">
              <stop offset="0" stop-color="#241c3a"/><stop offset=".55" stop-color="#110e1b"/><stop offset="1" stop-color="#050508"/>
            </radialGradient>
            <radialGradient id="fx-eye" cx="45%" cy="45%" r="70%">
              <stop offset="0" stop-color="#efe9ff"/><stop offset=".35" stop-color="#a78bfa"/><stop offset="1" stop-color="#2e1a5c"/>
            </radialGradient>
            <radialGradient id="fx-violet" cx="50%" cy="50%" r="50%">
              <stop offset="0" stop-color="#a78bfa" stop-opacity=".55"/><stop offset=".45" stop-color="#8b5cf6" stop-opacity=".16"/><stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/>
            </radialGradient>
            <radialGradient id="fx-red" cx="50%" cy="50%" r="50%">
              <stop offset="0" stop-color="#ff3b5c" stop-opacity=".95"/><stop offset="1" stop-color="#b3122e" stop-opacity="0"/>
            </radialGradient>
            <linearGradient id="fx-sweep" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0" stop-color="#ebe6ff" stop-opacity="0"/><stop offset=".5" stop-color="#ffffff" stop-opacity=".5"/><stop offset="1" stop-color="#ebe6ff" stop-opacity="0"/>
            </linearGradient>
            <clipPath id="fx-clip"><path d="{o}"/></clipPath>
            <filter id="fx-glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6"/></filter>
          </defs>
          <path class="fx-rim" d="{o}" fill="none" stroke="url(#fx-metal)" stroke-width="14" stroke-linejoin="round"/>
          <path d="{o}" fill="none" stroke="rgba(255,255,255,.28)" stroke-width="1" stroke-linejoin="round" transform="translate(0 -1)"/>
          <path d="{o}" fill="url(#fx-glass)" stroke="#0b0b0f" stroke-width="2" stroke-linejoin="round"/>
          <g clip-path="url(#fx-clip)">
            <!-- planos do rosto -->
            <path d="M18 232 L62 170 L118 214 L150 246 L100 292 Z" fill="#ffffff" opacity=".035"/>
            <path d="M200 104 L250 118 L322 20 L338 170 L282 214 L224 232 L214 166 L200 140 Z" fill="#ffffff" opacity=".028"/>
            <path d="M150 246 L176 232 L200 330 L174 392 L100 292 Z" fill="#000" opacity=".18"/>
            <!-- orelhas internas e linhas gravadas -->
            <path d="M92 56 L140 120 L76 152 Z M308 56 L260 120 L324 152 Z" fill="#0a0910" stroke="rgba(167,139,250,.35)" stroke-width="1.2" stroke-linejoin="round"/>
            <g class="fx-lines" fill="none" stroke="rgba(235,232,250,.2)" stroke-width="1">
              <path d="M200 104 L200 140 M200 192 L200 330 M176 232 L200 330 L224 232 M62 170 L118 214 M338 170 L282 214 M100 292 L200 330 L300 292"/>
              <path d="M58 252 L112 264 M54 272 L108 280 M342 252 L288 264 M346 272 L292 280"/>
            </g>
            <path d="M200 140 L214 166 L200 192 L186 166 Z" fill="none" stroke="#a78bfa" stroke-width="1.4"/>
            <circle cx="200" cy="166" r="3" fill="#a78bfa"/>
            <!-- olhos -->
            <g class="fx-eyes">
              <path d="M116 212 L178 232 L152 248 L120 236 Z M284 212 L222 232 L248 248 L280 236 Z" fill="#8b5cf6" filter="url(#fx-glow)" opacity=".7"/>
              <path d="M116 212 L178 232 L152 248 L120 236 Z M284 212 L222 232 L248 248 L280 236 Z" fill="url(#fx-eye)"/>
            </g>
            <path d="M188 370 L212 370 L200 386 Z" fill="#1a1626" stroke="rgba(255,255,255,.3)" stroke-width="1"/>
            <!-- reflexos: movem com o cursor -->
            <g class="fx-glint-v"><ellipse cx="120" cy="120" rx="150" ry="110" fill="url(#fx-violet)" transform="rotate(-24 120 120)"/></g>
            <g class="fx-glint-w"><ellipse cx="128" cy="96" rx="26" ry="9" fill="#fff" opacity=".7" transform="rotate(-30 128 96)" filter="url(#fx-glow)"/></g>
            <g class="fx-glint-r"><ellipse cx="292" cy="312" rx="16" ry="9" fill="url(#fx-red)" transform="rotate(-30 292 312)"/></g>
            <rect class="sweep" x="0" y="-120" width="56" height="700" fill="url(#fx-sweep)"/>
          </g>
          <text class="fx-engrave" x="200" y="356" text-anchor="middle">NYX · R</text>
        </svg>
      </div>
    </div>'''


def centerpiece():
    return fox() if SITE.get('identity', {}).get('centerpiece', 'raposa') == 'raposa' else lens()


# ---------- página inicial ----------
def card(p, base):
    a = AREA.get(p['area'], {})
    techs = p.get('technologies', [])[:5]
    return f'''<article class="card rise {cc(p['slug'], p.get('accent') or a.get('color', '#8b5cf6'))}" data-area="{e(p['area'])}">
        <div class="card-media">{img(p['cover'], p['cover_alt'], base, '(min-width: 700px) 45vw, 100vw')}</div>
        <div class="card-body">
          <div class="card-top"><span class="chip"><span class="dot"></span>{LE(a.get('name', ''))}</span><span class="ver mono">{e(p.get('version', ''))}</span></div>
          <h3><a class="cover-link" href="{page_url(p, base)}">{e(tr(p['name'], 'pt'))}</a></h3>
          {LE(p['summary'], 'p')}
          <ul class="tags" aria-label="Tecnologias" {attr_en(aria_label='Technologies')}>{''.join(f'<li>{LE({"pt": t, "en": tech_en(t)})}</li>' for t in techs)}</ul>
          <span class="open">{L({'pt': 'Abrir estudo de caso', 'en': 'Open case study'})}{ic('ext')}</span>
        </div>
      </article>'''


def index():
    base = ''
    hero = SITE['hero']
    t_pt, t_en = tr(hero['title'], 'pt'), tr(hero['title'], 'en')

    def split(t):  # segunda frase do título em tom mais suave
        m = re.match(r'^(.*?[.!?])\s+(.*)$', t)
        return f'{e(m.group(1))} <span class="soft">{e(m.group(2))}</span>' if m else e(t)
    title = L({'pt': split(t_pt), 'en': split(t_en)})
    others = [p for p in READY if p is not FEATURED]
    # filtros gerados a partir das áreas cadastradas
    counts = {a['id']: sum(1 for p in others if p['area'] == a['id']) for a in AREAS}
    filters = [f'<button class="filter" type="button" data-filter="todos" aria-pressed="true">{L({"pt": "Todos", "en": "All"})} <span class="n">{len(others)}</span></button>']
    filters += [f'<button class="filter {cc('a-' + a['id'], a['color'])}" type="button" data-filter="{e(a["id"])}" aria-pressed="false"><span class="dot"></span>{LE(a["name"])} <span class="n">{counts[a["id"]]}</span></button>' for a in AREAS]
    f = FEATURED
    fa = AREA.get(f['area'], {}) if f else {}
    feature = f'''<article class="feature rise {cc(f['slug'], f.get('accent') or fa.get('color'))}">
        <a class="feature-media" href="{page_url(f, base)}" tabindex="-1" aria-hidden="true"><span class="feature-glow"></span>{img(f['cover'], f['cover_alt'], base, '(min-width: 960px) 58vw, 100vw')}</a>
        <div class="feature-body">
          <div class="card-top"><span class="chip"><span class="dot"></span>{LE(fa.get('name', ''))}</span><span class="ver mono">{e(f.get('version', ''))}</span></div>
          <h3>{e(tr(f['name'], 'pt'))}</h3>
          <p class="problem">{LE(f['problem'])}{review(f, 'problem')}</p>
          <dl><dt>{L({'pt': 'Minha contribuição', 'en': 'My contribution'})}</dt><dd>{LE(f['contribution'])}{review(f, 'contribution')}</dd></dl>
          <a class="btn btn-primary" href="{page_url(f, base)}">{L({'pt': 'Abrir estudo de caso', 'en': 'Open case study'})}{ic('arrow')}</a>
        </div>
      </article>''' if f else ''
    soon = ''
    if SOON:
        items = ''.join(f'''<div class="soon-item {cc(p['slug'], p.get('accent', '#8b5cf6'))}">{ic('lock' if 'secret' in p['slug'] else 'gamepad')}<div><strong>{LE(p['name'])}</strong>{LE(p['summary'])}</div><span class="mono">{LE(p.get('eta', ''))}</span></div>''' for p in SOON)
        soon = f'<div class="soon rise"><p class="eyebrow">{L({"pt": "Em breve", "en": "Coming soon"})}</p><div class="soon-row">{items}</div></div>'
    # áreas
    areas_html = ''
    for a in AREAS:
        rel = [p for p in READY if p['area'] == a['id']]
        lst = ''.join(f'<li><a href="{page_url(p, base)}">{e(tr(p["name"], "pt"))}</a></li>' for p in rel)
        areas_html += f'''<article class="area rise {cc('a-' + a['id'], a['color'])}">
          <p class="eyebrow">{len(rel)} {L({'pt': 'projeto' + ('s' if len(rel) != 1 else ''), 'en': 'project' + ('s' if len(rel) != 1 else '')})}</p>
          <h3>{LE(a['name'])}</h3>
          {LE(a['description'], 'p')}
          {'<ul>' + lst + '</ul>' if lst else ''}
          <a class="btn btn-ghost" href="?area={e(a['id'])}#projetos" data-goto-area="{e(a['id'])}">{L({'pt': 'Ver projetos da área', 'en': 'See projects in this area'})}{ic('arrow')}</a>
        </article>'''
    # competências: cada tecnologia usada num projeto aponta para ele
    used = {}
    for p in READY:
        for t in p.get('technologies', []):
            used.setdefault(t, []).append({'name': tr(p['name'], 'pt'), 'url': page_url(p, base)})
    skills_html = ''
    for g in SKILLS['groups']:
        lis = ''
        for t in g['items']:
            if t in used:
                lis += f'<li><button class="tech" type="button" aria-expanded="false" data-name-pt="{e(t)}" data-name-en="{e(tech_en(t))}" data-projects="{e(json.dumps(used[t], ensure_ascii=False))}">{LE({"pt": t, "en": tech_en(t)})}</button></li>'
            else:
                lis += f'<li><span class="tech">{LE({"pt": t, "en": tech_en(t)})}</span></li>'
        skills_html += f'''<div class="skill rise" data-skill>
          <h3>{LE(g['title'])}<span class="n">{len(g['items'])}</span></h3>
          <ul>{lis}</ul>
          <p class="used" data-used hidden aria-live="polite"></p>
        </div>'''
    about = SITE['about']
    about_p = ''.join(L({'pt': e(pt), 'en': e(en)}, 'p', 'intro' if i == 0 else '') for i, (pt, en) in enumerate(zip(about['pt'], about['en'])))
    # contato
    ch = ''
    for c in SITE['contact']['channels']:
        if not c.get('url'):
            continue
        ch += f'<a href="{e(c["url"])}" target="_blank" rel="noopener"><span>{e(c["label"])}</span><span class="h">{e(c.get("handle", ""))}{ic("ext")}</span></a>'
    if SITE['contact'].get('email'):
        em = SITE['contact']['email']
        ch += f'<button type="button" data-copy="{e(em)}"><span>E-mail</span><span class="h">{L({"pt": "Copiar e-mail", "en": "Copy email"})}{ic("copy")}</span></button>'
    if SITE['contact'].get('resume'):
        ch += f'<a href="{e(SITE["contact"]["resume"])}" target="_blank" rel="noopener"><span>{L({"pt": "Currículo", "en": "Résumé"})}</span><span class="h">PDF{ic("ext")}</span></a>'

    jsonld = {'@context': 'https://schema.org', '@type': 'Organization', 'name': SITE['name'], 'url': SITE['url'] + '/',
              'logo': SITE['url'] + '/favicon.svg', 'description': tr(hero['lead'], 'pt'),
              'sameAs': [c['url'] for c in SITE['contact']['channels'] if c.get('url')]}
    doc = head(base, {'pt': f"{SITE['name']} — {t_pt}", 'en': f"{SITE['name']} — {t_en}"}, hero['lead'], '', 'assets/og/home.jpg', jsonld)
    doc += f'''
<body>
{nav(base, True)}
<main id="conteudo">
  <section class="hero" id="inicio" aria-labelledby="hero-title">
    <div class="wrap hero-grid">
      <div class="hero-copy">
        <p class="hero-id">{e(SITE['name'])}</p>
        <h1 id="hero-title">{title}</h1>
        {LE(hero['lead'], 'p', 'hero-lead')}
        <div class="hero-ctas">
          <a class="btn btn-primary" href="#projetos">{LE(hero['cta_primary'])}{ic('arrow')}</a>
          <a class="btn btn-ghost" href="#contato">{LE(hero['cta_secondary'])}</a>
        </div>
        <p class="hero-meta"><span class="live">{LE(SITE['available'])}</span><span>{LE(SITE['location'])}</span></p>
      </div>
      {centerpiece()}
    </div>
  </section>

  <section class="section" id="projetos" aria-labelledby="projetos-title">
    <div class="wrap">
      <header class="section-head rise">
        <p class="eyebrow">{L({'pt': 'Projetos', 'en': 'Projects'})}</p>
        <h2 id="projetos-title">{L({'pt': 'Como eu trabalho, projeto a projeto.', 'en': 'How I work, project by project.'})}</h2>
        {L({'pt': 'Cada estudo de caso mostra o problema, minha contribuição, as decisões técnicas e o resultado.', 'en': 'Each case study shows the problem, my contribution, the technical decisions and the result.'}, 'p')}
      </header>
      {feature}
      <div class="filters" role="group" aria-label="Filtrar por área" {attr_en(aria_label='Filter by area')}>{''.join(filters)}</div>
      <div class="grid" data-grid aria-live="polite">
      {''.join(card(p, base) for p in others)}
      </div>
      <p class="empty" data-empty hidden>{L({'pt': 'Ainda não há projetos publicados nesta área.', 'en': 'No published projects in this area yet.'})}</p>
      {soon}
    </div>
  </section>

  <section class="section" id="areas" aria-labelledby="areas-title">
    <div class="wrap">
      <header class="section-head rise">
        <p class="eyebrow">{L({'pt': 'Áreas', 'en': 'Areas'})}</p>
        <h2 id="areas-title">{L({'pt': 'Onde eu atuo.', 'en': 'Where I work.'})}</h2>
      </header>
      <div class="areas">{areas_html}</div>
    </div>
  </section>

  <section class="section" id="sobre" aria-labelledby="sobre-title">
    <div class="wrap about">
      <div class="about-text rise">
        <p class="eyebrow">{L({'pt': 'Sobre', 'en': 'About'})}</p>
        <h2 id="sobre-title" class="sr">{L({'pt': 'Sobre', 'en': 'About'})}</h2>
        {about_p}
        <div class="facts">
          <div class="fact"><span class="k">{L({'pt': 'Formação', 'en': 'Education'})}</span><span class="v">{L({'pt': 'Defesa Cibernética · em andamento', 'en': 'Cyber Defense · in progress'})}</span></div>
          <div class="fact"><span class="k">TryHackMe</span><span class="v">ATHOS · {L({'pt': 'trilha', 'en': 'path'})} <span data-thm="path">Jr Penetration Tester</span></span></div>
        </div>
        <div class="thm" aria-label="TryHackMe">
          <div><b data-thm="rank">Top 15%</b><span>ranking</span></div>
          <div><b data-thm="level">8</b><span>{L({'pt': 'nível', 'en': 'level'})}</span></div>
          <div><b data-thm="rooms">44</b><span>{L({'pt': 'salas', 'en': 'rooms'})}</span></div>
          <div><b data-thm="badges">7</b><span>badges</span></div>
        </div>
      </div>
      <div>
        <p class="skills-hint">{L({'pt': 'Toque numa tecnologia marcada para ver em quais projetos ela foi usada.', 'en': 'Tap a marked technology to see which projects use it.'})}</p>
        <div class="skills">{skills_html}</div>
      </div>
    </div>
  </section>

  <section class="section" id="contato" aria-labelledby="contato-title">
    <div class="wrap contact">
      <div class="contact-text rise">
        <p class="contact-name" aria-hidden="true">{e(SITE['name'])}</p>
        <h2 id="contato-title">{LE(SITE['contact']['title'])}</h2>
        {LE(SITE['contact']['text'], 'p')}
        <div class="channels">{ch}</div>
      </div>
      <form class="form rise" data-contact action="{e(FORM) if FORM and not PREVIEW else '#'}" method="POST" novalidate>
        <div class="field"><label for="f-name">{L({'pt': 'Nome', 'en': 'Name'})}</label><input id="f-name" name="name" type="text" autocomplete="name" required></div>
        <div class="field"><label for="f-email">E-mail</label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
        <div class="field"><label for="f-msg">{L({'pt': 'Mensagem', 'en': 'Message'})}</label><textarea id="f-msg" name="message" required></textarea></div>
        <div class="hp" aria-hidden="true"><label>Não preencha<input type="text" name="_gotcha" tabindex="-1" autocomplete="off"></label></div>
        <button class="btn btn-primary" type="submit">{L({'pt': 'Enviar mensagem', 'en': 'Send message'})}{ic('arrow')}</button>
        <p class="form-status" role="status" aria-live="polite"></p>
      </form>
    </div>
  </section>
</main>
{footer(base, True)}'''
    return doc


# ---------- estudo de caso ----------
def case(p, i):
    base = '../../'
    a = AREA.get(p['area'], {})
    c = p.get('accent') or a.get('color', '#8b5cf6')
    name = tr(p['name'], 'pt')
    is_cyber = p['area'] == 'ciberseguranca'
    blocks, n = [], 0

    def block(key, content, field=None):
        nonlocal n
        n += 1
        rv = review(p, field) if field else ''
        blocks.append(f'''<section class="block rise">
          <h2 class="block-k"><span class="num">{n:02d}</span>{L(key)}</h2>
          <div class="block-v">{content}{('<p>' + rv + '</p>') if rv else ''}</div>
        </section>''')
    if has(p.get('context')):
        block({'pt': 'Contexto', 'en': 'Context'}, LE(p['context'], 'p'))
    if has(p.get('problem')):
        block({'pt': 'Problema', 'en': 'Problem'}, LE(p['problem'], 'p', 'lead'), 'problem')
    if has(p.get('contribution')):
        block({'pt': 'Minha contribuição', 'en': 'My contribution'}, LE(p['contribution'], 'p'), 'contribution')
    if p.get('architecture'):
        items = ''.join(f'<li><b>{LE(s["label"])}</b><span>{LE(s["detail"])}</span></li>' for s in p['architecture'])
        block({'pt': 'Etapas do laboratório', 'en': 'Lab stages'} if is_cyber else {'pt': 'Arquitetura', 'en': 'Architecture'},
              f'<ol class="flow n{len(p["architecture"])}">{items}</ol>')
    if p.get('features') and has(p['features']):
        lst = lambda l: ''.join(f'<li>{e(x)}</li>' for x in p['features'][l])
        block({'pt': 'O que faz', 'en': 'What it does'} if not is_cyber else {'pt': 'O que pratico', 'en': 'What I practice'},
              L({'pt': lst('pt'), 'en': lst('en')}, 'ul', 'points'))
    if p.get('decisions') and has(p['decisions']):
        lst = lambda l: ''.join(f'<li>{e(x)}</li>' for x in p['decisions'][l])
        block({'pt': 'Decisões técnicas', 'en': 'Technical decisions'}, L({'pt': lst('pt'), 'en': lst('en')}, 'ul', 'points'), 'decisions')
    if p.get('media'):
        fig = lambda m, sz: f'<figure>{img(m["src"], m["alt"], base, sz)}{LE(m["alt"], "figcaption")}</figure>'
        wide = [m for m in p['media'] if m.get('kind') != 'phone']
        phone = [m for m in p['media'] if m.get('kind') == 'phone']
        g = ''
        if wide:
            g += '<div class="gallery">' + ''.join(fig(m, '(min-width: 960px) 760px, 100vw') for m in wide) + '</div>'
        if phone:
            g += '<div class="gallery phones">' + ''.join(fig(m, '(min-width: 960px) 30vw, 50vw') for m in phone) + '</div>'
        block({'pt': 'Imagens', 'en': 'Images'}, g)
    res = ''
    if p.get('metrics'):  # resultados mensuráveis (só números que têm fonte no projeto)
        res += '<div class="stats">' + ''.join(f'<div><b>{e(m["value"])}</b>{LE(m["label"])}</div>' for m in p['metrics']) + '</div>'
    if has(p.get('result')):
        res += LE(p['result'], 'p')
    if p.get('thm_stats'):
        res += f'''<div class="stats">
          <div><b data-thm="rank">Top 15%</b><span>{L({'pt': 'ranking no TryHackMe', 'en': 'TryHackMe ranking'})}</span></div>
          <div><b data-thm="rooms">44</b><span>{L({'pt': 'salas concluídas', 'en': 'rooms completed'})}</span></div>
          <div><b data-thm="level">8</b><span>{L({'pt': 'nível', 'en': 'level'})}</span></div>
          <div><b data-thm="badges">7</b><span>badges</span></div>
          <div><b data-thm="points">4129</b><span>{L({'pt': 'pontos', 'en': 'points'})}</span></div>
        </div>{L({'pt': 'Números lidos do perfil público, atualizados automaticamente.', 'en': 'Figures read from the public profile and updated automatically.'}, 'p')}'''
    if res:
        block({'pt': 'Resultado', 'en': 'Result'}, res)
    if has(p.get('learnings')):
        block({'pt': 'Aprendizados', 'en': 'Learnings'}, LE(p['learnings'], 'p'))
    links = [l for l in p.get('links', []) if l.get('url')]
    if links:
        block({'pt': 'Links', 'en': 'Links'}, '<div class="case-links">' + ''.join(f'<a class="btn btn-ghost" href="{e(l["url"])}" target="_blank" rel="noopener">{LE(l["label"])}{ic("ext")}</a>' for l in links) + '</div>')
    nxt = READY[(i + 1) % len(READY)]
    meta = []
    if p.get('version'):
        meta.append(f'<span>{L({"pt": "versão", "en": "version"})} <b>{e(p["version"])}</b></span>')
    if has(p.get('platforms')):
        meta.append(f'<span>{L({"pt": "plataformas", "en": "platforms"})} <b>{LE(p["platforms"])}</b></span>')
    if p.get('license'):
        meta.append(f'<span>{L({"pt": "licença", "en": "license"})} <b>{e(p["license"])}</b></span>')
    og = f'assets/og/{p["slug"]}.jpg' if os.path.exists(os.path.join(HERE, 'static/assets/og', p['slug'] + '.jpg')) else 'assets/og/home.jpg'
    jsonld = {'@context': 'https://schema.org', '@type': 'CreativeWork', 'name': name, 'description': tr(p['summary'], 'pt'),
              'url': f"{SITE['url']}/projetos/{p['slug']}/", 'author': {'@type': 'Organization', 'name': SITE['name'], 'url': SITE['url'] + '/'},
              'keywords': ', '.join(p.get('technologies', []))}
    doc = head(base, {'pt': f"{name} — {tr(a.get('name'), 'pt')} · {SITE['name']}", 'en': f"{name} — {tr(a.get('name'), 'en')} · {SITE['name']}"},
               p['summary'], f'projetos/{p["slug"]}/', og, jsonld)
    doc += f'''
<body>
{nav(base, False)}
<main id="conteudo" class="{cc(p['slug'], c)}">
  <header class="case-hero">
    <div class="wrap">
      <a class="back" href="{home_url(base)}#projetos" data-back>{ic('back')}{L({'pt': 'Todos os projetos', 'en': 'All projects'})}</a>
      <span class="chip"><span class="dot"></span>{LE(a.get('name', ''))}</span>
      <h1>{e(name)}</h1>
      {LE(p['summary'], 'p', 'summary')}
      <div class="case-meta">{''.join(meta)}</div>
      <ul class="tags case-tags" aria-label="Tecnologias" {attr_en(aria_label='Technologies')}>{''.join(f'<li>{LE({"pt": t, "en": tech_en(t)})}</li>' for t in p.get('technologies', []))}</ul>
    </div>
  </header>
  <div class="wrap">
    <div class="case-cover">{img(p['cover'], p['cover_alt'], base, '(min-width: 1240px) 1240px, 100vw', lazy=False, eager_high=True)}</div>
    <div class="case-body">{''.join(blocks)}</div>
  </div>
  <nav class="next" aria-label="Próximo projeto" {attr_en(aria_label='Next project')}>
    <div class="wrap"><a href="{page_url(nxt, base)}"><span class="k">{L({'pt': 'Próximo projeto', 'en': 'Next project'})}</span><strong>{e(tr(nxt['name'], 'pt'))} →</strong></a></div>
  </nav>
</main>
{footer(base, False)}'''
    return doc


def page_404():
    base = '/' if not PREVIEW else ''
    jsonld = {'@context': 'https://schema.org', '@type': 'WebPage', 'name': '404'}
    doc = head(base, {'pt': f"404 · {SITE['name']}", 'en': f"404 · {SITE['name']}"}, {'pt': 'Página não encontrada.', 'en': 'Page not found.'}, '404.html', 'assets/og/home.jpg', jsonld,
               '<meta name="robots" content="noindex">\n')
    doc += f'''
<body>
{nav(base, False)}
<main id="conteudo">
  <section class="hero" aria-labelledby="t404">
    <div class="wrap hero-grid">
      <div class="hero-copy">
        <p class="hero-id">404</p>
        <h1 id="t404">{L({'pt': 'Essa página saiu de foco.', 'en': 'This page is out of focus.'})}</h1>
        {L({'pt': 'O endereço não existe ou mudou de lugar.', 'en': 'The address does not exist or has moved.'}, 'p', 'hero-lead')}
        <div class="hero-ctas"><a class="btn btn-primary" href="{home_url(base)}#projetos">{L({'pt': 'Ver projetos', 'en': 'See projects'})}{ic('arrow')}</a><a class="btn btn-ghost" href="{home_url(base)}">{L({'pt': 'Página inicial', 'en': 'Home'})}</a></div>
      </div>
      {centerpiece()}
    </div>
  </section>
</main>
{footer(base, False)}'''
    return doc


def redirect(target):
    return f'''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><title>Redirecionando…</title>
<meta http-equiv="refresh" content="0; url={target}"><link rel="canonical" href="{SITE['url']}/{target.lstrip('./')}"><meta name="robots" content="noindex"></head>
<body><p><a href="{target}">Abrir a nova página</a></p></body></html>'''


# ---------- escrita ----------
def write(rel, text):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        f.write(text)


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(HERE, 'static'), OUT)
    for f in ('main.css', 'main.js', 'early.js'):
        sub = 'css' if f.endswith('.css') else 'js'
        os.makedirs(os.path.join(OUT, 'assets', sub), exist_ok=True)
        shutil.copy(os.path.join(HERE, 'src', f), os.path.join(OUT, 'assets', sub, f))
    write('index.html', index())
    for i, p in enumerate(READY):
        write(f'projetos/{p["slug"]}/index.html', case(p, i))
        # endereço antigo (cases/<app>.html) continua funcionando
        if p['slug'] in ('dailyapp', 'drawsketch', 'marketai', 'honeymoney'):
            write(f'cases/{p["slug"]}.html', redirect(f'../projetos/{p["slug"]}/'))
    write('404.html', page_404())
    write('assets/css/theme.css', '/* gerado pelo build.py a partir de content/: cor de cada área e projeto */\n' + ''.join(f'.{k} {{ --c: {v}; }}\n' for k, v in sorted(COLORS.items())))
    urls = [''] + [f'projetos/{p["slug"]}/' for p in READY]
    write('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
          ''.join(f'  <url><loc>{SITE["url"]}/{u}</loc></url>\n' for u in urls) + '</urlset>\n')
    write('robots.txt', ('User-agent: *\nDisallow: /\n' if PREVIEW else f'User-agent: *\nAllow: /\nSitemap: {SITE["url"]}/sitemap.xml\n'))
    # nada de estilo inline: confere
    bad = [f for f in glob.glob(os.path.join(OUT, '**/*.html'), recursive=True) if re.search(r'<script(?![^>]*\bsrc=)(?![^>]*type="application/(?:ld\+)?json")', open(f, encoding='utf-8').read())]
    styl = [f for f in glob.glob(os.path.join(OUT, '**/*.html'), recursive=True) if re.search(r'\sstyle=', open(f, encoding='utf-8').read())]
    print(f'ok {"PREVIEW" if PREVIEW else "PROD"} | {len(READY)} projetos | {len(AREAS)} áreas | inline scripts: {bad} | inline styles: {styl}')


if __name__ == '__main__':
    main()
