#!/usr/bin/env python3
"""Gera as imagens de compartilhamento (1200x630) de cada projeto em static/assets/og.
A da página inicial é uma captura da abertura (feita com Playwright, opcional).
Uso: pip install pillow && python3 tools/og.py"""
import glob, json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = lambda n, s: ImageFont.truetype(os.path.join(HERE, 'tools/fonts', n), s)
OUT = os.path.join(HERE, 'static/assets/og'); os.makedirs(OUT, exist_ok=True)
areas = {a['id']: a for a in json.load(open(os.path.join(HERE, 'content/areas.json')))['areas']}

def wrap(d, text, font, width):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= width: cur = t
        else: lines.append(cur); cur = w
    return lines + [cur]

for f in glob.glob(os.path.join(HERE, 'content/projects/*.json')):
    p = json.load(open(f))
    if p.get('status') != 'pronto': continue
    W, H = 1200, 630
    im = Image.new('RGB', (W, H), (11, 11, 14))
    acc = tuple(int(p.get('accent', '#8b5cf6')[i:i + 2], 16) for i in (1, 3, 5))
    glow = Image.new('RGB', (W, H), (11, 11, 14)); gd = ImageDraw.Draw(glow)
    gd.ellipse((700, 80, 1300, 700), fill=tuple(int(c * .35) for c in acc)); glow = glow.filter(ImageFilter.GaussianBlur(120))
    im = Image.blend(im, glow, 1)
    cov = p['cover']; src = os.path.join(HERE, 'static', cov)
    if cov.endswith('.svg'):
        cov_png = os.path.join(HERE, 'tools', p['slug'] + '-cover.png')
        src = cov_png if os.path.exists(cov_png) else None
    if src:
        c = Image.open(src).convert('RGB'); c.thumbnail((620, 420))
        m = Image.new('L', c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.size[0] - 1, c.size[1] - 1), 18, fill=255)
        im.paste(c, (W - c.size[0] - 50, (H - c.size[1]) // 2), m)
    d = ImageDraw.Draw(im)
    a = areas.get(p['area'], {}); ac = tuple(int(a.get('color', '#8b5cf6')[i:i + 2], 16) for i in (1, 3, 5))
    d.ellipse((60, 74, 72, 86), fill=ac); d.text((84, 68), a.get('name', {}).get('pt', '').upper(), font=F('JetBrainsMono-Regular.ttf', 20), fill=(185, 188, 199))
    y = 120
    for line in wrap(d, p['name'] if isinstance(p['name'], str) else p['name']['pt'], F('SpaceGrotesk-Bold.ttf', 64), 470 if src else 1000):
        d.text((58, y), line, font=F('SpaceGrotesk-Bold.ttf', 64), fill=(238, 241, 246)); y += 72
    y += 14
    for line in wrap(d, p['summary']['pt'], F('Inter-Regular.ttf', 25), 470 if src else 1000)[:5]:
        d.text((60, y), line, font=F('Inter-Regular.ttf', 25), fill=(185, 188, 199)); y += 36
    d.text((60, 560), 'NYX PROJECT R  ·  nyxpjct.github.io', font=F('JetBrainsMono-Regular.ttf', 20), fill=(167, 139, 250))
    im.save(os.path.join(OUT, p['slug'] + '.jpg'), 'JPEG', quality=86, optimize=True, progressive=True)
    print('og', p['slug'])
