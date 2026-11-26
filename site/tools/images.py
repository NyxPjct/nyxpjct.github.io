#!/usr/bin/env python3
"""Gera versões menores das imagens de projeto (480, 960 e 1440 px de largura) em static/assets/img.
Rode depois de adicionar uma capa ou imagem nova:  pip install pillow && python3 tools/images.py"""
import glob, os
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, 'static/assets/img')
os.makedirs(OUT, exist_ok=True)
for src in glob.glob(os.path.join(HERE, 'static/assets/projects/*.webp')) + glob.glob(os.path.join(HERE, 'static/assets/cases/*.webp')):
    name = os.path.splitext(os.path.basename(src))[0]
    with Image.open(src) as im:
        for w in (480, 960, 1440):
            dst = os.path.join(OUT, f'{name}-{w}.webp')
            if w >= im.width or os.path.exists(dst):
                continue
            im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(dst, 'WEBP', quality=82, method=6)
            print('gerado', os.path.relpath(dst, HERE))
