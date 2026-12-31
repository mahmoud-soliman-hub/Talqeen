"""Build the Founding Day / 300 years post (9:16, 2160x3840). Run from the repository root:
python3 posts/founding-300/build.py      Text lives in posts/founding-300/post.json."""
import json, os, subprocess
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.dirname(os.path.dirname(HERE)))
CHROME = os.environ.get('CHROME') or '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'
D = json.load(open('posts/founding-300/post.json', encoding='utf-8'))
ICON = {
    'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c2.600 2.500 3.900 5.500 3.900 9s-1.300 6.500-3.900 9c-2.600-2.500-3.900-5.500-3.900-9S9.400 5.500 12 3z"/>',
    'x': '<path d="M4.500 4.500l15 15"/><path d="M19.500 4.500l-15 15"/>',
    'instagram': '<rect x="3.600" y="3.600" width="16.800" height="16.800" rx="4.600"/><circle cx="12" cy="12" r="3.900"/><path d="M17 7h.01"/>',
    'snapchat': '<path d="M12 3.200c2.700 0 4.300 2 4.300 4.500v2.300l1.900.8-1.700 1.400c.5 1.500 1.600 2.600 3.100 3.100-.7 1-1.800 1.200-2.900 1.300l-.5 1.300c-1.300-.3-2.300 0-4.200 1.500-1.900-1.500-2.900-1.800-4.200-1.500l-.5-1.300c-1.100-.1-2.200-.3-2.900-1.300 1.500-.5 2.600-1.600 3.100-3.100L5.800 10.800l1.900-.8V7.700C7.700 5.200 9.300 3.200 12 3.200z"/>',
}
icon = lambda n: f'<svg class="ic" viewBox="0 0 24 24">{ICON[n]}</svg>'
asset = lambda n: open(f'card/assets/{n}.svg', encoding='utf-8').read()


def arch_path(w, h):
    r, s = w / 2, h * 0.34
    return (f'M0 {h} L0 {s} C0 {s*.45}, {r*.55} {s*.18}, {r*.86} {s*.1} C{r*.95} {s*.07}, {r} 0, {r} 0 '
            f'C{r} 0, {r*1.05} {s*.07}, {r*1.14} {s*.1} C{w-r*.55} {s*.18}, {w} {s*.45}, {w} {s} L{w} {h} Z')


def arch(w=620, h=850):
    d, o = arch_path(w, h), arch_path(w + 44, h + 22).replace(' Z', '')
    return (f'<svg viewBox="0 0 {w} {h}" width="{w}" height="{h}"><path d="{d}" fill="#FFFFFF"/>'
            f'<path d="{d}" fill="none" stroke="#B89A5E" stroke-width="3"/>'
            f'<path d="{o}" fill="none" stroke="#D9C79E" stroke-width="2" transform="translate(-22 -22)"/></svg>')


def divider(w=420):
    half, parts = w / 2, []
    for x, s, fill in [(-34, 4, 'none'), (-18, 6, 'none'), (0, 9, '#A6D394'), (18, 6, 'none'), (34, 4, 'none')]:
        parts.append(f'<rect x="{half+x-s}" y="{14-s}" width="{2*s}" height="{2*s}" rx="1.4" transform="rotate(45 {half+x} 14)" fill="{fill}" stroke="{"#6FAE62" if fill != "none" else "#B89A5E"}" stroke-width="1.4"/>')
    return (f'<svg viewBox="0 0 {w} 28" width="{w}" height="28" style="overflow:visible"><g stroke="#B89A5E" stroke-width="1.4">'
            f'<path d="M{half-54} 14H6"/><path d="M{half+54} 14H{w-6}"/></g>{"".join(parts)}</svg>')


vals = dict(D, logo=asset('logo-vertical'), band=asset('band'), arch=arch(), divider=divider(),
            i_globe=icon('globe'), i_social=icon('instagram') + icon('x') + icon('snapchat'))
html = open('posts/founding-300/post.template.html', encoding='utf-8').read()
for k, v in vals.items():
    html = html.replace(f'[[{k}]]', str(v))
assert '[[' not in html
open('posts/founding-300/build/post.html', 'w', encoding='utf-8').write(html)
out = 'posts/founding-300/out/talqeen-founding-300-4k.png'
subprocess.run([CHROME, '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--virtual-time-budget=5000',
                f'--screenshot={out}', '--window-size=1080,1920', '--force-device-scale-factor=2',
                'file://' + os.path.abspath('posts/founding-300/build/post.html')], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
im = Image.open(out).convert('RGB')
assert im.size == (2160, 3840), im.size
im.save(out, optimize=True)
im.save(out.replace('.png', '.jpg'), quality=95, subsampling=0)
im.resize((1080, 1920), Image.LANCZOS).save('posts/founding-300/build/preview.jpg', quality=90)
print(out, im.size)
