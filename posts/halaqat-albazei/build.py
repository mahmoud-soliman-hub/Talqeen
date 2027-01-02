"""Build the Al-Bazei mosque halaqat announcement (9:16, 2160x3840). Run from the repository root:
python3 posts/halaqat-albazei/build.py      Text lives in posts/halaqat-albazei/post.json."""
import json, os, re, subprocess
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.dirname(os.path.dirname(HERE)))
P = 'posts/halaqat-albazei'
CHROME = os.environ.get('CHROME') or '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'
D = json.load(open(f'{P}/post.json', encoding='utf-8'))
ICON = {
    'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c2.600 2.500 3.900 5.500 3.900 9s-1.300 6.500-3.900 9c-2.600-2.500-3.900-5.500-3.900-9S9.400 5.500 12 3z"/>',
    'x': '<path d="M4.500 4.500l15 15"/><path d="M19.500 4.500l-15 15"/>',
    'instagram': '<rect x="3.600" y="3.600" width="16.800" height="16.800" rx="4.600"/><circle cx="12" cy="12" r="3.900"/><path d="M17 7h.01"/>',
    'snapchat': '<path d="M12 3.200c2.700 0 4.300 2 4.300 4.500v2.300l1.900.8-1.700 1.400c.5 1.500 1.600 2.600 3.100 3.100-.7 1-1.800 1.200-2.900 1.300l-.5 1.300c-1.300-.3-2.300 0-4.200 1.500-1.900-1.500-2.900-1.800-4.200-1.500l-.5-1.300c-1.100-.1-2.200-.3-2.900-1.300 1.500-.5 2.600-1.600 3.100-3.100L5.800 10.800l1.900-.8V7.700C7.700 5.200 9.300 3.200 12 3.200z"/>',
}


def icon(n):
    if n not in ICON:  # Lucide file: keep only the shapes inside <svg>
        s = open(f'{P}/assets/icons/{n}.svg', encoding='utf-8').read()
        ICON[n] = re.sub(r'\s+', ' ', re.search(r'<svg[^>]*>(.*)</svg>', s, re.S).group(1)).strip()
    return f'<svg class="ic" viewBox="0 0 24 24">{ICON[n]}</svg>'


asset = lambda n: open(f'card/assets/{n}.svg', encoding='utf-8').read()
lines = lambda xs: ''.join(f'<span>{x}</span>' for x in xs)
feats = ''.join(f'<div class="feat"><span class="badge">{icon(i)}</span><span class="t">{t}</span></div>' for i, t in D['features'])
vals = dict(D, logo=asset('logo-vertical'), band_w=asset('band-white'), grades=lines(D['grades']), schedule=lines(D['schedule']), features=feats,
            i_grades=icon('graduation-cap'), i_clock=icon('clock'), i_phone=icon('phone'), i_globe=icon('globe'),
            i_social=icon('instagram') + icon('x') + icon('snapchat'))
html = open(f'{P}/post.template.html', encoding='utf-8').read()
for k, v in vals.items():
    html = html.replace(f'[[{k}]]', str(v))
assert '[[' not in html, html[html.index('[['):][:40]
os.makedirs(f'{P}/build', exist_ok=True)
open(f'{P}/build/post.html', 'w', encoding='utf-8').write(html)
out = f'{P}/out/talqeen-halaqat-albazei-4k.png'
subprocess.run([CHROME, '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--virtual-time-budget=5000',
                f'--screenshot={out}', '--window-size=1080,1920', '--force-device-scale-factor=2',
                'file://' + os.path.abspath(f'{P}/build/post.html')], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
im = Image.open(out).convert('RGB')
assert im.size == (2160, 3840), im.size
im.save(out, optimize=True)
im.save(out.replace('.png', '.jpg'), quality=95, subsampling=0)
im.resize((1080, 1920), Image.LANCZOS).save(f'{P}/build/preview.jpg', quality=90)
print(out, im.size)
