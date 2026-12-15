"""Karta aktora A4 -> src/Pawel-Polanowski-aktor.pdf.

Dane castingowe czytane z src/index.html (tabela .spec), żeby PDF i strona się nie rozjechały.
Uruchamiać pythonem z reportlab (venv documents), po build-order.py.
"""
import html, re
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from PIL import Image

pdfmetrics.registerFont(TTFont('D', '/usr/share/fonts/TTF/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DB', '/usr/share/fonts/TTF/DejaVuSans-Bold.ttf'))
s = open('src/index.html').read()
txt = lambda c: html.unescape(re.sub('<[^>]+>', '', c)).replace('\xa0', ' ').strip()
spec = [[txt(c) for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', r, re.S)]
        for r in re.findall(r'<tr>(.*?)</tr>', s.split('class="spec"')[1].split('</table>')[0], re.S)]
spec = [r for r in spec if len(r) == 2 and r[1] != '—']
hero = re.search(r'<div class="wrap intro[^>]*>.*?src="img/([^"]+?)-480\.jpg"', s, re.S)[1]
PHOTOS = [hero, 'pL1150313', 'pL1150177', 'p06']
MAIL, URL, CREDIT = 'kontakt@polanowski.ovh', 'polanowski.ovh', 'fot. Jakub Bartnicki © 2026'

W, H = A4
M = 14 * mm
c = canvas.Canvas('src/Pawel-Polanowski-aktor.pdf', pagesize=A4)
c.setTitle('Paweł Polanowski, aktor'); c.setAuthor('Paweł Polanowski'); c.setSubject('Karta aktora')


def img(k, x, y, w, h):
    """Wpisz zdjęcie w ramkę bez kadrowania, wyrównane do góry."""
    p = f'src/img/{k}-960.jpg'
    iw, ih = Image.open(p).size
    sc = min(w / iw, h / ih)
    dw, dh = iw * sc, ih * sc
    c.drawImage(p, x, y + h - dh, dw, dh)
    return dw, dh


# lewa kolumna: hero
col = (W - 2 * M - 8 * mm) * 0.58
dw, dh = img(PHOTOS[0], M, H - M - 190 * mm, col, 190 * mm)
# prawa kolumna: nazwisko i dane
x = M + dw + 8 * mm
y = H - M - 8 * mm
c.setFont('DB', 20); c.drawString(x, y, 'Paweł Polanowski')
y -= 8 * mm; c.setFont('D', 11); c.setFillGray(.35); c.drawString(x, y, 'Aktor. Warszawa.')
c.setFillGray(0); y -= 12 * mm
for k, v in spec:
    c.setFont('D', 8); c.setFillGray(.4); c.drawString(x, y, k.upper())
    y -= 5 * mm; c.setFont('D', 10.5); c.setFillGray(0)
    words, line = v.split(), ''
    for w_ in words:
        t = (line + ' ' + w_).strip()
        if c.stringWidth(t, 'D', 10.5) > W - M - x and line:
            c.drawString(x, y, line); y -= 5 * mm; line = w_
        else:
            line = t
    c.drawString(x, y, line); y -= 8 * mm
y -= 2 * mm
c.setFont('D', 8); c.setFillGray(.4); c.drawString(x, y, 'KONTAKT'); y -= 5 * mm
c.setFont('DB', 10.5); c.setFillGray(0); c.drawString(x, y, MAIL)
c.linkURL('mailto:' + MAIL, (x, y - 2, x + c.stringWidth(MAIL, 'DB', 10.5), y + 10))
y -= 5.5 * mm; c.setFont('D', 10.5); c.drawString(x, y, URL)
c.linkURL('https://' + URL + '/', (x, y - 2, x + c.stringWidth(URL, 'D', 10.5), y + 10))
# dolny rząd: 3 zdjęcia
top = H - M - dh - 6 * mm
bh = top - M - 6 * mm
gap = 5 * mm
ars = [(lambda im: im.size[0] / im.size[1])(Image.open(f'src/img/{k}-960.jpg')) for k in PHOTOS[1:]]
rh = min(bh, (W - 2 * M - gap * (len(ars) - 1)) / sum(ars))
xx = M
for k, a in zip(PHOTOS[1:], ars):
    c.drawImage(f'src/img/{k}-960.jpg', xx, top - rh, a * rh, rh)
    xx += a * rh + gap
c.setFont('D', 7); c.setFillGray(.45)
c.drawString(M, M, CREDIT)
c.drawRightString(W - M, M, URL)
c.save()
print('PDF ok, dane:', len(spec), 'pozycji, zdjęcia:', PHOTOS)
