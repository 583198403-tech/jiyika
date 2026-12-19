# -*- coding: utf-8 -*-
"""生成记忆卡 PWA 图标（Pillow）"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
os.makedirs(OUT, exist_ok=True)

BG = (79, 70, 229, 255)       # #4f46e5
WHITE = (255, 255, 255, 255)
LINE = (199, 210, 254, 255)   # #c7d2fe
AMBER = (251, 191, 36, 255)   # #fbbf24
TEXT = (79, 70, 229, 255)

FONT_CANDIDATES = [
    r'C:\Windows\Fonts\msyhbd.ttc',
    r'C:\Windows\Fonts\msyh.ttc',
    r'C:\Windows\Fonts\simhei.ttf',
    r'C:\Windows\Fonts\Deng.ttf',
]


def find_font_path():
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return p
    return None


def draw_icon(size, maskable, font_path):
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if maskable:
        d.rectangle([0, 0, size, size], fill=BG)
        scale = 0.60
    else:
        d.rounded_rectangle([0, 0, size - 1, size - 1], radius=int(size * 0.22), fill=BG)
        scale = 0.78
    s = size * scale
    cx, cy = size / 2.0, size / 2.0
    d.rounded_rectangle(
        [cx - s * 0.36 + s * 0.12, cy - s * 0.32 - s * 0.12,
         cx + s * 0.36 + s * 0.12, cy + s * 0.32 - s * 0.12],
        radius=int(s * 0.09), fill=(255, 255, 255, 110))
    d.rounded_rectangle(
        [cx - s * 0.36, cy - s * 0.32, cx + s * 0.36, cy + s * 0.32],
        radius=int(s * 0.09), fill=WHITE)
    font = None
    if font_path:
        try:
            font = ImageFont.truetype(font_path, int(s * 0.52))
        except Exception:
            font = None
    if font:
        text = '记'
        bbox = d.textbbox((0, 0), text, font=font)
        d.text((cx - (bbox[0] + bbox[2]) / 2.0, cy - (bbox[1] + bbox[3]) / 2.0),
               text, font=font, fill=TEXT)
    else:
        lw = max(2, int(s * 0.055))
        for i in (-1, 0, 1):
            y = cy + i * s * 0.14
            half = s * 0.24 if i != 1 else s * 0.14
            d.rounded_rectangle([cx - half, y - lw / 2.0, cx + half, y + lw / 2.0],
                                radius=int(lw / 2.0), fill=LINE)
        dot = s * 0.09
        d.ellipse([cx + s * 0.22 - dot, cy + s * 0.16 - dot,
                   cx + s * 0.22 + dot, cy + s * 0.16 + dot], fill=AMBER)
    return img


def main():
    font_path = find_font_path()
    print('font:', font_path or '(未找到中文字体，使用线条样式)')
    specs = {
        'icon-192.png': (192, False),
        'icon-512.png': (512, False),
        'icon-maskable-512.png': (512, True),
        'apple-touch-icon.png': (180, False),
    }
    for name, (size, maskable) in specs.items():
        img = draw_icon(size, maskable, font_path)
        img.save(os.path.join(OUT, name))
        print('wrote', name, img.size)
    print('done')


if __name__ == '__main__':
    main()
