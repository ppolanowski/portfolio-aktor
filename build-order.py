"""Wpisuje kolejność zdjęć z src/order.json i opisy alt na sztywno do src/index.html.

Uruchamiać przed każdym deployem (po pobraniu order.json z gh-pages).
Strona nie musi wtedy pytać GitHuba o kolejność przy wejściu.
"""
import json, os, re
from PIL import Image

IDX, IMG = 'src/index.html', 'src/img/'
CREDIT = 'fot. Jakub Bartnicki ©&nbsp;2026'
ALT = {
    'pL1008178': 'Paweł Polanowski, czarno-biały plan pełny pod wiaduktem, okulary, wojskowe spodnie, karabin',
    'p16': 'Czarno-biały plan średni pod wiaduktem, karabin na ramieniu',
    'pL1008248': 'Plan średni w kolorze pod wiaduktem, karabin na ramieniu, kobieta w tle',
    'pL1008162': 'Czarno-biały plan ogólny pod wiaduktem, postać z karabinem',
    'pL1008137': 'Detal: dłoń na drzwiach samochodu, zegarek, karabin',
    'pL1008114': 'Czarno-biały plan pełny, okulary, opuszczony karabin, kobieta w tle',
    'pL1008121': 'Czarno-biały plan ogólny z karabinem, kobieta na pierwszym planie',
    'pL1008181': 'Czarno-biały plan ogólny pod wiaduktem, postać w pasie światła',
    'pL1008213': 'Czarno-biały plan ogólny w pasie światła, rozmyta twarz na pierwszym planie',
    'pL1008159': 'Plan pełny w kolorze pod wiaduktem, kobieta na pierwszym planie',
    'pL1150130': 'Zbliżenie, celowanie z karabinu, kobieta w tle',
    'p15': 'Portret nad morzem, ciemne okulary, czarny t-shirt',
    'p18': 'Siedząc pod betonową ścianą, oliwkowy t-shirt, wojskowe spodnie',
    'pL1150177': 'Portret z bliska, oparty o betonową ścianę, ciepłe światło',
    'p19': 'Plan ogólny, siedząc w drzwiach kampera, jasna koszula',
    'p20': 'Siedząc na progu kampera, biała koszula, boso',
    'p23': 'Czarno-biały portret, biała koszula, dłoń przy brodzie',
    'p22': 'Czarno-białe ujęcie, pochylona głowa, dłoń przy twarzy',
    'p21': 'Czarno-biały plan pełny w białej koszuli, oparty o betonową ścianę',
    'p08': 'Czarno-biały plan ogólny na schodach kładki',
    'p11': 'Czarno-biały plan średni za szybą kawiarni, przy stoliku',
    'p12': 'Czarno-biały plan średni za szybą kawiarni, płaszcz, filiżanka',
    'pL1150313': 'Portret castingowy, biała koszula, ręce skrzyżowane, ciemne tło',
    'p07': 'Plan ogólny w kolorze na schodach kładki nocą',
    'pL1008046': 'Za szybą kawiarni w kolorze, jasny płaszcz, filiżanka',
    'p24': 'Czarno-biały plan ogólny w podziemnym korytarzu',
    'pL1008228': 'Czarno-biały plan średni, siedząc w trawie, wzrok w bok',
    'p25': 'Czarno-biały plan pełny w snopie światła, ręce w kieszeniach',
    'p27': 'Plan pełny w snopie światła na ciemnej scenie, wzrok w górę',
    'p06': 'Czarno-biały portret w jasnej marynarce przy ceglanej ścianie, ręce skrzyżowane',
}


def dims(k):
    return Image.open(f'{IMG}{k}-480.jpg').size


def picture(k, sizes, hero=False):
    w, h = dims(k)
    ss = lambda ext: f'img/{k}-480.{ext} 480w, img/{k}-960.{ext} 960w'
    load = ('fetchpriority="high" onload="document.documentElement.classList.remove(\'ld\')" '
            'onerror="document.documentElement.classList.remove(\'ld\')"') if hero else 'loading="lazy"'
    return (f'<picture><source type="image/avif" srcset="{ss("avif")}" sizes="{sizes}">'
            f'<source type="image/webp" srcset="{ss("webp")}" sizes="{sizes}">'
            f'<img src="img/{k}-480.jpg" width="{w}" height="{h}" {load} alt="{ALT[k]}"></picture>')


s = open(IDX).read()
o = json.load(open('src/order.json'))
keys = sorted(set(re.findall(r'src="img/([^"]+?)-480\.jpg"', s)) | set(ALT))
keys = [k for k in keys if os.path.exists(f'{IMG}{k}-480.jpg')]
assert all(os.path.exists(f'{IMG}{k}-max.jpg') for k in keys), 'brak -max.jpg'
hero = o['hero'] if o.get('hero') in keys else keys[0]
seq = [hero] + [k for k in o.get('order', []) if k in keys and k != hero]
seq += [k for k in keys if k not in seq]
missing = [k for k in seq if k not in ALT]
assert not missing, f'brak opisu alt: {missing}'

hw, hh = dims(hero)
wide = hw > hh
hsizes = '(min-width:46rem) 70rem, 100vw' if wide else '(min-width:46rem) 28rem, 100vw'
hero_html = f'<figure>\n      {picture(hero, hsizes, True)}\n      <figcaption>{CREDIT}</figcaption>\n    </figure>'
cls = 'wrap intro wide' if wide else 'wrap intro'
style = f' style="--ar:{hw / hh:.4f}"' if wide else ''
s, n = re.subn(r'<div class="wrap intro[^"]*"[^>]*>\s*<figure>.*?</figure>',
               f'<div class="{cls}"{style}>\n    {hero_html}', s, count=1, flags=re.S)
assert n == 1

items = []
for k in seq[1:]:
    w, h = dims(k)
    sz = '(min-width:46rem) 30rem, 100vw' if w > h else '(min-width:46rem) 15rem, 50vw'
    items.append(f'        <li{" class=\"wide\"" if w > h else ""}><figure>{picture(k, sz)}'
                 f'<figcaption>{CREDIT}</figcaption></figure></li>')
s, n = re.subn(r'<ul class="gallery">.*?</ul>', '<ul class="gallery">\n' + '\n'.join(items) + '\n      </ul>', s, count=1, flags=re.S)
assert n == 1
s, n = re.subn(r'<link rel="preload" as="image"[^>]*>',
               f'<link rel="preload" as="image" type="image/avif" imagesrcset="img/{hero}-480.avif 480w, img/{hero}-960.avif 960w" imagesizes="{hsizes}" fetchpriority="high">', s, count=1)
assert n == 1
s = re.sub(r'("image":"https://polanowski\.ovh/img/)[^"]+(-480\.jpg")', rf'\g<1>{hero}\2', s)
import datetime
t = datetime.date.today()
age = t.year - 1999 - ((t.month, t.day) < (11, 8))  # data urodzenia jak w skrypcie strony
s = re.sub(r'<span id="wiek">\d+</span>', f'<span id="wiek">{age}</span>', s)
open(IDX, 'w').write(s)
print('hero', hero, '| galeria', len(seq) - 1, 'zdjęć + hero | poziome hero' if wide else '| pionowe hero')
