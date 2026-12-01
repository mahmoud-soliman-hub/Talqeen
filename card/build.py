"""Build the Talqeen business card: print PDFs (with bleed), PNG previews and a mock-up.
Usage: python3 card/build.py        (run from the repository root)
Edit card/card.json for the name, title, phone, WhatsApp link, website and social handles."""
import json, os, subprocess, sys
import segno
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.dirname(ROOT))
CHROME = os.environ.get('CHROME') or next(
    p for p in ['/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', '/usr/bin/chromium', '/usr/bin/google-chrome'] if os.path.exists(p))
D = json.load(open('card/card.json', encoding='utf-8'))
MM = 3.7795275591  # CSS px per mm
PW, PH, BLEED = 96, 61, 3


def asset(name):
    return open(f'card/assets/{name}.svg', encoding='utf-8').read()


def arch_path(w, h):
    """Pointed dome arch echoing the logo's mihrab (same curve as the film's ArchFrame)."""
    r, s = w / 2, h * 0.34
    return (f'M0 {h} L0 {s} C0 {s*.45}, {r*.55} {s*.18}, {r*.86} {s*.1} C{r*.95} {s*.07}, {r} 0, {r} 0 '
            f'C{r} 0, {r*1.05} {s*.07}, {r*1.14} {s*.1} C{w-r*.55} {s*.18}, {w} {s*.45}, {w} {s} L{w} {h} Z')


ICON = {
    'phone': '<path d="M8 2.8h8a1.6 1.6 0 0 1 1.6 1.6v15.2A1.6 1.6 0 0 1 16 21.2H8a1.6 1.6 0 0 1-1.6-1.6V4.4A1.6 1.6 0 0 1 8 2.8z"/><path d="M10.6 18.2h2.8"/>',
    'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c2.6 2.5 3.9 5.5 3.9 9s-1.3 6.5-3.9 9c-2.6-2.5-3.9-5.5-3.9-9S9.400 5.5 12 3z"/>',
    'mail': '<path d="M3.5 6h17v12h-17z"/><path d="M3.5 7l8.5 6.4L20.500 7"/>',
    'x': '<path d="M4.5 4.5l15 15"/><path d="M19.5 4.5l-15 15"/>',
    'instagram': '<rect x="3.6" y="3.6" width="16.8" height="16.8" rx="4.6"/><circle cx="12" cy="12" r="3.9"/><path d="M17 7h.01"/>',
    'youtube': '<rect x="2.8" y="5.6" width="18.4" height="12.8" rx="3.6"/><path d="M10.200 9.400l4.6 2.6-4.6 2.6z"/>',
    'snapchat': '<path d="M12 3.2c2.700 0 4.300 2 4.300 4.500v2.300l1.900.8-1.700 1.400c.5 1.500 1.600 2.600 3.100 3.100-.7 1-1.800 1.200-2.900 1.300l-.5 1.300c-1.300-.3-2.300 0-4.200 1.500-1.900-1.500-2.900-1.800-4.200-1.500l-.5-1.300c-1.100-.1-2.200-.3-2.900-1.300 1.500-.5 2.600-1.600 3.100-3.100L5.800 10.800l1.900-.8V7.700C7.700 5.200 9.300 3.200 12 3.200z"/>',
    'tiktok': '<path d="M13.500 3.500v11.300a3.300 3.300 0 1 1-3.300-3.300"/><path d="M13.500 3.500c.3 2.500 1.900 4.100 4.500 4.300"/>',
    'handset': '<path d="M7 3.200h3.600l1.500 4.600-2.300 1.500a11.500 11.500 0 0 0 4.900 4.900l1.500-2.300 4.600 1.500v3.600a2 2 0 0 1-2 2A15.800 15.800 0 0 1 5 5.200a2 2 0 0 1 2-2z"/>',
    'whatsapp': '<path d="M12 3.200a8.800 8.800 0 0 0-7.600 13.200L3.200 20.800l4.500-1.200A8.800 8.800 0 1 0 12 3.200z"/><path d="M9.300 8.300c-.5.500-.6 1.300-.3 2.100.8 2 2.400 3.600 4.400 4.400.8.300 1.600.2 2.100-.3l.4-.6-1.900-1.100-.8.700c-.9-.4-1.700-1.200-2.100-2.100l.7-.8-1.100-1.900z"/>',
}


def icon(name):
    return f'<svg class="icon" viewBox="0 0 24 24">{ICON[name]}</svg>'


def divider(w=46):
    """Fine gold line with the diamond-chain centrepiece used in the film."""
    half, parts = w / 2, []
    for x, s, fill in [(-3.6, .42, 'none'), (-1.9, .62, 'none'), (0, .95, '#A6D394'), (1.9, .62, 'none'), (3.6, .42, 'none')]:
        stroke = '#6FAE62' if fill != 'none' else '#B89A5E'
        parts.append(f'<rect x="{half+x-s}" y="{1.5-s}" width="{2*s}" height="{2*s}" rx=".14" transform="rotate(45 {half+x} 1.5)" fill="{fill}" stroke="{stroke}" stroke-width=".14"/>')
    return (f'<svg viewBox="0 0 {w} 3" style="width:100%;overflow:visible"><g stroke="#B89A5E" stroke-width=".14">'
            f'<path d="M{half-5.6} 1.5H1"/><path d="M{half+5.6} 1.5H{w-1}"/></g>'
            f'<circle cx="1" cy="1.5" r=".3" fill="#A6D394"/><circle cx="{w-1}" cy="1.5" r=".3" fill="#A6D394"/>{"".join(parts)}</svg>')


def qr_svg():
    q = segno.make(D['whatsapp_url'], error='q', micro=False)
    n = q.symbol_size(border=0)[0]
    rects = ''.join(f'<rect x="{x}" y="{y}" width="1.02" height="1.02"/>' for y, row in enumerate(q.matrix) for x, v in enumerate(row) if v)
    return f'<svg viewBox="0 0 {n} {n}" fill="#2F3437">{rects}</svg>'


def front():
    aw, ah = 25, 39
    d = arch_path(aw, ah)
    return f'''<section class="face front">
  <img class="field" src="../assets/field.svg" alt="">
  <div class="ribbon"></div>
  <div class="abs arch">
    <svg viewBox="0 0 {aw} {ah}">
      <path d="{d}" fill="#FFFFFF"/>
      <path d="{d}" fill="none" stroke="#B89A5E" stroke-width=".22"/>
      <path d="{arch_path(aw + 1.8, ah + .9).replace(' Z', '')}" fill="none" stroke="#D9C79E" stroke-width=".14" transform="translate(-.9 -.9)"/>
    </svg>
    <div class="abs wa">{icon('whatsapp')}</div>
    <div class="abs qr">{qr_svg()}</div>
  </div>
  <p class="abs scan">{D['scan_caption']}</p>
  <div class="abs logo">{asset('logo-horizontal')}</div>
  <div class="abs who">
    <p class="name">{D['name']}</p>
    <p class="role">{D['title']}</p>
    <div class="rule"></div>
    <div class="phone">
      <span class="chip">{icon('phone')}</span>
      <span class="chip wa2">{icon('whatsapp')}</span>
      <span class="num ltr"><small>{D['phone_label']}</small>{D['phone_display']}</span>
    </div>
  </div>
</section>'''


def contacts():
    items = []
    if D.get('website'):
        items.append(f'<span class="item">{icon("globe")}<span>{D["website"]}</span></span>')
    if D.get('email'):
        items.append(f'<span class="item">{icon("mail")}<span>{D["email"]}</span></span>')
    if D.get('association_phone'):
        items.append(f'<span class="item">{icon("handset")}<span>{D["association_phone"]}</span></span>')
    row = f'<div class="contacts">{"<span class=sep></span>".join(items)}</div>'
    soc = D.get('social', {})
    if soc.get('platforms') and soc.get('handle'):
        row += (f'<div class="contacts social"><span class="item">{"".join(icon(p) for p in soc["platforms"])}'
                f'<span class="handle">{soc["handle"]}</span></span></div>')
    return row


def back(teal=False):
    w = '-white' if teal else ''
    foot = '<div class="ribbon"></div>' if teal else f'<div class="abs foot"></div><div class="abs band">{asset("band")}</div>'
    field = 'field-white' if teal else 'field'
    licence = f'<p class="licence">{D["licence"]}</p>' if D.get('licence') else ''
    return f'''<section class="face back{' teal' if teal else ''}">
  <img class="field" src="../assets/{field}.svg" alt="">
  {foot}
  <div class="abs stack">
    <div class="logo">{asset('logo-vertical' + w)}</div>
    <p class="region"><i></i>{D['region']}<i></i></p>
    {licence}
    <div class="divider">{divider()}</div>
    {contacts()}
  </div>
</section>'''


def chrome(*args):
    subprocess.run([CHROME, '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--virtual-time-budget=4000', *args],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def page(name, faces):
    html = open('card/card.template.html', encoding='utf-8').read().replace('{{FACES}}', '\n'.join(faces))
    path = f'card/build/{name}.html'
    open(path, 'w', encoding='utf-8').write(html)
    return 'file://' + os.path.abspath(path)


def shot(name, face, scale=8):
    """PNG of one face: full bleed, plus a copy cropped to the 90×55 trim."""
    url = page(name, [face])
    w, h = round(PW * MM), round(PH * MM)
    full = f'card/build/{name}-bleed.png'
    chrome(f'--screenshot={full}', f'--window-size={w},{h}', f'--force-device-scale-factor={scale}', url)
    im = Image.open(full).convert('RGB')
    b = round(BLEED * MM * scale)
    im.crop((b, b, im.width - b, im.height - b)).save(f'card/out/{name}.png')
    return f'card/out/{name}.png'


def main():
    os.makedirs('card/build', exist_ok=True)
    os.makedirs('card/out', exist_ok=True)
    f, bl, bt = front(), back(False), back(True)
    for name, faces in [('talqeen-card-print', [f, bl]), ('talqeen-card-print-teal-back', [f, bt])]:
        chrome(f'--print-to-pdf=card/out/{name}.pdf', '--no-pdf-header-footer', page(name, faces))
    for name, face in [('card-front', f), ('card-back', bl), ('card-back-teal', bt)]:
        print(shot(name, face))
    for name, back_png in [('mockup', 'card-back.png'), ('mockup-teal-back', 'card-back-teal.png')]:
        html = open('card/mockup.template.html', encoding='utf-8').read().replace('{{BACK}}', back_png)
        open(f'card/build/{name}.html', 'w', encoding='utf-8').write(html)
        chrome(f'--screenshot=card/build/{name}.png', '--window-size=2400,1500', '--force-device-scale-factor=1',
               'file://' + os.path.abspath(f'card/build/{name}.html'))
        Image.open(f'card/build/{name}.png').convert('RGB').save(f'card/out/{name}.jpg', quality=92)
        print(f'card/out/{name}.jpg')


if __name__ == '__main__':
    main()
