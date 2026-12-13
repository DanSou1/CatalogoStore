#!/usr/bin/env python3
"""Caja mailer autoarmable XperienceLove (genérica, discreta).
Medidas internas L x W x D (mm). Genera:
  caja-arte.pdf (solo arte con 3 mm de sangrado), caja-troquel.pdf (solo troquel + cotas),
  caja-prueba.pdf/.png (arte + troquel), y paneles PNG para el mockup.
Uso: python3 build_caja.py
"""
import base64, io, os, sys
from PIL import Image
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
FONTS = os.path.join(REPO, 'tools', 'piezas', 'fonts')

L, W, D = 160, 110, 50          # medidas internas
DI = D - 2                       # paredes internas (dobles)
T = 45                           # solapa de cierre
M = 15                           # margen de la hoja
B = 3                            # sangrado

cx0 = M + DI + D                 # x izquierda de la base
cx1 = cx0 + L
y_tuck, y_lid, y_back, y_base, y_front, y_fin, y_end = 0, T, T+W, T+W+D, T+2*W+D, T+2*W+2*D, T+2*W+2*D+DI
Y = lambda v: M + v
PW = 2*M + 2*(D+DI) + L
PH = 2*M + y_end + 6

# ---------- geometría ----------
cut, fold = [], []
def P(pts): return 'M' + ' L'.join(f'{x:.2f},{y:.2f}' for x, y in pts) + ' Z'

# Contorno exterior (corte) recorrido en sentido horario
yl0, yl1 = Y(y_lid), Y(y_back)
yb0, yb1 = Y(y_back), Y(y_base)
ys0, ys1 = Y(y_base), Y(y_front)
yf0, yf1 = Y(y_front), Y(y_fin)
yi1 = Y(y_end)
r = 8
outline = [
    # solapa de cierre (esquinas redondeadas aprox.)
    (cx0+3, yl0), (cx0+3, Y(y_tuck)+r), (cx0+3+r, Y(y_tuck)), (cx1-3-r, Y(y_tuck)), (cx1-3, Y(y_tuck)+r), (cx1-3, yl0),
    # aleta lateral derecha de la tapa
    (cx1, yl0), (cx1, yl0+2), (cx1+D-3, yl0+14), (cx1+D-3, yl1-14), (cx1, yl1-2),
    # oreja derecha de la pared trasera
    (cx1, yb0+2), (cx1+D-5, yb0+10), (cx1+D-5, yb1-2), (cx1, yb1),
    # pared lateral derecha (externa + interna)
    (cx1+D, ys0), (cx1+D, ys0+2), (cx1+D+DI, ys0+8), (cx1+D+DI, ys1-8), (cx1+D, ys1-2), (cx1+D, ys1), (cx1, ys1),
    # oreja derecha de la pared frontal
    (cx1, yf0+2), (cx1+D-5, yf0+4), (cx1+D-5, yf1-8), (cx1, yf1-2),
    # pared frontal interna + pestañas de seguro
    (cx1-2, yf1), (cx1-2, yi1), (cx0+L*0.75+12, yi1), (cx0+L*0.75+12, yi1+6), (cx0+L*0.75-12, yi1+6), (cx0+L*0.75-12, yi1),
    (cx0+L*0.25+12, yi1), (cx0+L*0.25+12, yi1+6), (cx0+L*0.25-12, yi1+6), (cx0+L*0.25-12, yi1), (cx0+2, yi1), (cx0+2, yf1),
    # lado izquierdo (espejo)
    (cx0, yf1-2), (cx0-D+5, yf1-8), (cx0-D+5, yf0+4), (cx0, yf0+2),
    (cx0, ys1), (cx0-D, ys1), (cx0-D, ys1-2), (cx0-D-DI, ys1-8), (cx0-D-DI, ys0+8), (cx0-D, ys0+2), (cx0-D, ys0),
    (cx0, yb1), (cx0-D+5, yb1-2), (cx0-D+5, yb0+10), (cx0, yb0+2),
    (cx0, yl1-2), (cx0-D+3, yl1-14), (cx0-D+3, yl0+14), (cx0, yl0+2), (cx0, yl0),
]
cut.append(P(outline))
# ranuras para las pestañas (en el pliegue base/frente)
for fx in (0.25, 0.75):
    cut.append(P([(cx0+L*fx-12.5, ys1-1), (cx0+L*fx+12.5, ys1-1), (cx0+L*fx+12.5, ys1+1), (cx0+L*fx-12.5, ys1+1)]))
# pliegues
def line(x1, y1, x2, y2): fold.append(f'M{x1:.2f},{y1:.2f} L{x2:.2f},{y2:.2f}')
line(cx0+3, yl0, cx1-3, yl0)                     # tapa / solapa
for yy in (yb0, ys0, yf0, yf1): line(cx0, yy, cx1, yy)
line(cx0, yl0, cx0, yl1); line(cx1, yl0, cx1, yl1)  # aletas tapa
line(cx0, yb0, cx0, yb1); line(cx1, yb0, cx1, yb1)  # orejas traseras
line(cx0, ys0, cx0, ys1); line(cx1, ys0, cx1, ys1)  # laterales
line(cx0-D, ys0, cx0-D, ys1); line(cx1+D, ys0, cx1+D, ys1)
line(cx0, yf0, cx0, yf1); line(cx1, yf0, cx1, yf1)  # orejas frontales
line(cx0+2, yf1, cx1-2, yf1)

# ---------- arte ----------
def b64(path, scale=1):
    im = Image.open(path).convert('RGBA')
    if scale != 1: im = im.resize((im.width*scale, im.height*scale), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, 'PNG'); return base64.b64encode(buf.getvalue()).decode()
LOGO = b64(os.path.join(REPO, 'tools', 'piezas', 'logo_alpha.png'), 3)

# Zonas impresas (cara exterior): solapa, tapa, trasera, base, frente, laterales externos.
print_zones = [
    (cx0+3, Y(y_tuck), cx1-3, yl0), (cx0, yl0, cx1, yl1), (cx0, yb0, cx1, yb1),
    (cx0-D, ys0, cx1+D, ys1), (cx0, yf0, cx1, yf1),
]
def zone_rects(pad):
    return ''.join(f'<rect x="{x0-pad}" y="{y0-pad}" width="{x1-x0+2*pad}" height="{y1-y0+2*pad}"/>' for x0, y0, x1, y1 in print_zones)

cxm = (cx0+cx1)/2
RB = 22  # ancho de la cinta
lid_cy = (yl0+yl1)/2
side_cy = (ys0+ys1)/2

def ribbon_v(y0, y1):
    return (f'<rect x="{cxm-RB/2}" y="{y0}" width="{RB}" height="{y1-y0}" fill="url(#gV)" opacity=".92"/>'
            f'<rect x="{cxm-RB/2+2.2}" y="{y0}" width="0.35" height="{y1-y0}" fill="#F6EEF8" opacity=".55"/>'
            f'<rect x="{cxm+RB/2-2.55}" y="{y0}" width="0.35" height="{y1-y0}" fill="#F6EEF8" opacity=".55"/>')
def ribbon_h(x0, x1, cy):
    return (f'<rect x="{x0}" y="{cy-RB/2}" width="{x1-x0}" height="{RB}" fill="url(#gH)" opacity=".92"/>'
            f'<rect x="{x0}" y="{cy-RB/2+2.2}" width="{x1-x0}" height="0.35" fill="#F6EEF8" opacity=".55"/>'
            f'<rect x="{x0}" y="{cy+RB/2-2.55}" width="{x1-x0}" height="0.35" fill="#F6EEF8" opacity=".55"/>')

import random
random.seed(7)
def sparkles(x0, y0, x1, y1, n):
    out = []
    for _ in range(n):
        x, y = random.uniform(x0, x1), random.uniform(y0, y1)
        if abs(x-cxm) < RB or abs(y-lid_cy) < RB*0.8 and yl0 < y < yl1 or abs(y-side_cy) < RB*0.8 and ys0 < y < ys1: continue
        s = random.uniform(0.8, 2.4); o = random.uniform(.25, .8)
        c = random.choice(['#FF4FB3', '#A855F7', '#5B8CFF', '#F6EEF8'])
        out.append(f'<path d="M{x},{y-s} Q{x},{y} {x+s},{y} Q{x},{y} {x},{y+s} Q{x},{y} {x-s},{y} Q{x},{y} {x},{y-s}Z" fill="{c}" opacity="{o:.2f}"/>')
    return ''.join(out)

def rot180(content, cx, cy): return f'<g transform="rotate(180 {cx} {cy})">{content}</g>'

SEAL_R = 36
lid_art = (
    # nudo / sello central con la pantera
    f'<circle cx="{cxm}" cy="{lid_cy}" r="{SEAL_R+6}" fill="url(#glow)"/>'
    f'<circle cx="{cxm}" cy="{lid_cy}" r="{SEAL_R}" fill="#0B0612"/>'
    f'<circle cx="{cxm}" cy="{lid_cy}" r="{SEAL_R}" fill="none" stroke="url(#gH)" stroke-width="1.4"/>'
    f'<circle cx="{cxm}" cy="{lid_cy}" r="{SEAL_R-3}" fill="none" stroke="#F6EEF8" stroke-opacity=".35" stroke-width=".3"/>'
    f'<image href="data:image/png;base64,{LOGO}" x="{cxm-26}" y="{lid_cy-29}" width="52" height="52"/>'
    f'<path id="arcB" d="M{cxm-SEAL_R+7},{lid_cy} A{SEAL_R-7},{SEAL_R-7} 0 0 0 {cxm+SEAL_R-7},{lid_cy}" fill="none"/>'
    f'<text font-family="Archivo" font-size="2.6" letter-spacing="1.3" fill="#F6EEF8" fill-opacity=".8" text-anchor="middle">'
    f'<textPath href="#arcB" startOffset="50%">· PARA DOS ·</textPath></text>'
)
front_cy = (yf0+yf1)/2
front_art = (
    f'<text x="{cxm-RB/2-8}" y="{front_cy+5}" text-anchor="end" font-family="Bodoni Moda" font-size="15" fill="#F6EEF8">Ábranlo</text>'
    f'<text x="{cxm+RB/2+8}" y="{front_cy+6}" text-anchor="start" font-family="Cormorant Garamond" font-style="italic" font-size="21" fill="url(#gH)">juntos.</text>'
)
back_cy = (yb0+yb1)/2
back_art = (
    f'<text x="{cxm-RB/2-8}" y="{back_cy+1.5}" text-anchor="end" font-family="Archivo" font-size="2.8" letter-spacing="0.6" fill="#F6EEF8" fill-opacity=".85">@X_EXPERIENCELOVE</text>'
    f'<text x="{cxm+RB/2+8}" y="{back_cy+1.5}" text-anchor="start" font-family="Archivo" font-size="2.8" letter-spacing="0.6" fill="#F6EEF8" fill-opacity=".85">WHATSAPP 300 467 5206</text>'
)
base_cy = side_cy
base_art = (
    f'<text x="{cxm}" y="{base_cy+RB/2+14}" text-anchor="middle" font-family="Cormorant Garamond" font-style="italic" font-size="7" fill="#F6EEF8" fill-opacity=".8">Hecho con cariño en Bogotá</text>'
)
tuck_cy = (Y(y_tuck)+yl0)/2
tuck_art = (
    f'<text x="{cxm}" y="{tuck_cy-1}" text-anchor="middle" font-family="Cormorant Garamond" font-style="italic" font-size="9" fill="url(#gH)">Lo que pasa aquí,</text>'
    f'<text x="{cxm}" y="{tuck_cy+9}" text-anchor="middle" font-family="Cormorant Garamond" font-style="italic" font-size="9" fill="#F6EEF8">se queda entre ustedes.</text>'
)

defs = f'''<defs>
<linearGradient id="gV" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF4FB3"/><stop offset=".5" stop-color="#A855F7"/><stop offset="1" stop-color="#5B8CFF"/></linearGradient>
<linearGradient id="gH" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FF4FB3"/><stop offset=".5" stop-color="#A855F7"/><stop offset="1" stop-color="#5B8CFF"/></linearGradient>
<radialGradient id="glow"><stop offset=".75" stop-color="#A855F7" stop-opacity=".55"/><stop offset="1" stop-color="#A855F7" stop-opacity="0"/></radialGradient>
<radialGradient id="bgL" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#2A0F3A"/><stop offset="1" stop-color="#07040B"/></radialGradient>
<pattern id="lines" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width=".25" height="6" fill="#A855F7" opacity=".10"/></pattern>
<clipPath id="bleed">{zone_rects(B)}</clipPath>
</defs>'''

art = (
    f'<g clip-path="url(#bleed)">'
    f'<rect x="0" y="0" width="{PW}" height="{PH}" fill="#07040B"/>'
    f'<ellipse cx="{cxm}" cy="{lid_cy}" rx="{L*0.65}" ry="{W*0.7}" fill="url(#bgL)"/>'
    f'<ellipse cx="{cxm}" cy="{side_cy}" rx="{L}" ry="{W*0.6}" fill="url(#bgL)" opacity=".7"/>'
    f'<rect x="0" y="0" width="{PW}" height="{PH}" fill="url(#lines)"/>'
    + sparkles(cx0-D, Y(0), cx1+D, yf1, 140)
    + ribbon_v(yl0-B, yf1+B) + ribbon_h(cx0-B, cx1+B, lid_cy) + ribbon_h(cx0-D-B, cx1+D+B, side_cy)
    + rot180(lid_art, cxm, lid_cy) + rot180(front_art, cxm, front_cy) + back_art + base_art + rot180(tuck_art, cxm, tuck_cy)
    + '</g>'
)

def dieline(show_dims):
    s = ''.join(f'<path d="{d}" fill="none" stroke="#EC008C" stroke-width=".35"/>' for d in cut)
    s += ''.join(f'<path d="{d}" fill="none" stroke="#00AEEF" stroke-width=".35" stroke-dasharray="3 2"/>' for d in fold)
    if show_dims:
        t = lambda x, y, txt, a='middle', sz=3.2: f'<text x="{x}" y="{y}" text-anchor="{a}" font-family="Archivo" font-size="{sz}" fill="#9a9a9a">{txt}</text>'
        s += t(cxm, ys0+8, f'BASE {L} × {W} mm')
        s += t(cxm, yl0+8, f'TAPA {L} × {W} mm')
        s += t(cxm, yb0+6, f'TRASERA alto {D}')
        s += t(cxm, yf0+6, f'FRENTE alto {D}')
        s += t(cxm, yf1+8, 'FRENTE INTERNO (doble pared)')
        s += t(cxm, Y(y_tuck)+6, 'SOLAPA DE CIERRE')
        s += t(cx0-D/2, ys0+6, 'LATERAL', sz=2.8) + t(cx1+D/2, ys0+6, 'LATERAL', sz=2.8)
        s += t(cx0-D-DI/2, ys0+14, 'INTERNO', sz=2.6) + t(cx1+D+DI/2, ys0+14, 'INTERNO', sz=2.6)
        s += t(M, PH-6, f'Caja mailer XperienceLove · medidas internas {L/10:g} × {W/10:g} × {D/10:g} cm · Corte = magenta continuo · Pliegue = cian punteado · Sangrado 3 mm · Hoja {PW} × {PH} mm', 'start', 3.4)
    return s

def page(content):
    ff = ''.join(f"@font-face{{font-family:'{n}';src:url('file://{FONTS}/{f}');{st}}}" for n, f, st in [
        ('Bodoni Moda', 'BodoniModa.ttf', ''), ('Cormorant Garamond', 'CormorantGaramond-Italic.ttf', 'font-style:italic;'), ('Archivo', 'Archivo.ttf', '')])
    return (f'<!doctype html><html><head><meta charset="utf-8"><style>{ff}@page{{size:{PW}mm {PH}mm;margin:0}}'
            f'html,body{{margin:0;background:#fff}}svg{{display:block}}</style></head><body>'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{PW}mm" height="{PH}mm" viewBox="0 0 {PW} {PH}">{defs}{content}</svg></body></html>')

OUT = HERE
with sync_playwright() as p:
    br = p.chromium.launch()
    for name, content in [('caja-arte', art), ('caja-troquel', dieline(True)), ('caja-prueba', art + dieline(True))]:
        html = os.path.join(OUT, f'_{name}.html'); open(html, 'w').write(page(content))
        pg = br.new_page(); pg.goto('file://' + html); pg.wait_for_timeout(500)
        pg.pdf(path=os.path.join(OUT, f'{name}.pdf'), width=f'{PW}mm', height=f'{PH}mm', print_background=True)
        if name in ('caja-prueba', 'caja-arte'):
            pxmm = 6
            pg.set_viewport_size({'width': int(PW*96/25.4)+2, 'height': int(PH*96/25.4)+2})
            pg2 = br.new_page(viewport={'width': int(PW*96/25.4)+2, 'height': int(PH*96/25.4)+2}, device_scale_factor=pxmm*25.4/96)
            pg2.goto('file://' + html); pg2.wait_for_timeout(500)
            pg2.locator('svg').screenshot(path=os.path.join(OUT, f'{name}.png'))
        os.remove(html)
    br.close()

# Paneles para el mockup (a 6 px/mm, desde caja-arte.png)
im = Image.open(os.path.join(OUT, 'caja-arte.png')).convert('RGB')
k = im.width / PW
crop = lambda x0, y0, x1, y1: im.crop((round(x0*k), round(y0*k), round(x1*k), round(y1*k)))
os.makedirs(os.path.join(OUT, 'mockup'), exist_ok=True)
crop(cx0, yl0, cx1, yl1).rotate(180).save(os.path.join(OUT, 'mockup', 'tapa.png'))
crop(cx0, yf0, cx1, yf1).rotate(180).save(os.path.join(OUT, 'mockup', 'frente.png'))
crop(cx0-D, ys0, cx0, ys1).rotate(-90, expand=True).save(os.path.join(OUT, 'mockup', 'lateral-derecho.png'))
print('ok', PW, PH)
