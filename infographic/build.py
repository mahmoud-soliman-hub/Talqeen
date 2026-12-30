"""Build the Talqeen two-month impact infographic (9:16, 2160x3840).
Usage: python3 infographic/build.py   (from the repository root). Edit infographic/report.json for the figures."""
import json, os, subprocess
from PIL import Image

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHROME = os.environ.get('CHROME') or '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome'
D = json.load(open('infographic/report.json', encoding='utf-8'))


def asset(name):
    return open(f'card/assets/{name}.svg', encoding='utf-8').read()


ICON = {
    'student': '<path d="M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8z"/><path d="M4.500 20.500c.8-3.800 3.900-6 7.500-6s6.700 2.200 7.500 6"/>',
    'users': '<path d="M8 11a3 3 0 1 0 0-6 3 3 0 0 0 0 6z"/><path d="M2.500 19c.6-3.300 3-5 5.500-5s4.900 1.700 5.500 5"/><path d="M16 11a2.500 2.500 0 1 0 0-5"/><path d="M18 14c2 .6 3.300 2.300 3.600 5"/>',
    'teacher': '<path d="M12 4l9 4-9 4-9-4z"/><path d="M7 10v4.500c0 1.400 2.200 2.500 5 2.500s5-1.100 5-2.500V10"/><path d="M21 8v6"/>',
    'book': '<path d="M3 5.500C5.500 4.500 8.500 4.500 12 6.500c3.500-2 6.500-2 9-1v13c-2.500-1-5.500-1-9 1-3.500-2-6.500-2-9-1z"/><path d="M12 6.500v13"/>',
    'voice': '<path d="M12 3a3 3 0 0 1 3 3v6a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3z"/><path d="M5.500 11.500a6.500 6.500 0 0 0 13 0"/><path d="M12 18v3"/>',
    'growth': '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
    'page': '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5"/><path d="M10 13h6"/><path d="M10 17h6"/>',
    'ayah': '<path d="M12 2.800l2.400 1.700 2.900-.1.900 2.800 2.300 1.800-.9 2.800.9 2.800-2.300 1.800-.9 2.800-2.900-.1L12 21.200l-2.400-1.700-2.900.1-.9-2.800-2.300-1.800.9-2.800-.9-2.800 2.300-1.800.9-2.800 2.900.1z"/><circle cx="12" cy="12" r="3.200"/>',
    'juz': '<path d="M4 5h4v15H4z"/><path d="M10 5h4v15h-4z"/><path d="M16.200 6.200l3.800-1 3 13.500-3.800 1z" transform="translate(-2.500 0)"/>',
    'globe': '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c2.600 2.500 3.900 5.500 3.900 9s-1.300 6.500-3.900 9c-2.600-2.500-3.900-5.500-3.900-9S9.400 5.500 12 3z"/>',
    'x': '<path d="M4.500 4.500l15 15"/><path d="M19.500 4.500l-15 15"/>',
    'instagram': '<rect x="3.600" y="3.600" width="16.800" height="16.800" rx="4.600"/><circle cx="12" cy="12" r="3.900"/><path d="M17 7h.01"/>',
    'snapchat': '<path d="M12 3.200c2.700 0 4.300 2 4.300 4.500v2.300l1.900.8-1.700 1.400c.5 1.500 1.600 2.600 3.100 3.100-.7 1-1.800 1.200-2.900 1.300l-.5 1.300c-1.300-.3-2.300 0-4.200 1.500-1.900-1.500-2.900-1.800-4.200-1.500l-.5-1.300c-1.100-.1-2.200-.3-2.900-1.300 1.500-.5 2.600-1.600 3.100-3.100L5.800 10.800l1.900-.8V7.700C7.700 5.200 9.300 3.200 12 3.200z"/>',
}


def icon(n, cls=''):
    return f'<svg class="ic {cls}" viewBox="0 0 24 24">{ICON[n]}</svg>'


def divider(w=360, white=False):
    c, g = ('#FFFFFF', '#FFFFFF') if white else ('#B89A5E', '#A6D394')
    half, parts = w / 2, []
    for x, s, fill in [(-34, 4, 'none'), (-18, 6, 'none'), (0, 9, g), (18, 6, 'none'), (34, 4, 'none')]:
        parts.append(f'<rect x="{half+x-s}" y="{14-s}" width="{2*s}" height="{2*s}" rx="1.4" transform="rotate(45 {half+x} 14)" fill="{fill}" stroke="{g if fill != "none" else c}" stroke-width="1.4"/>')
    return (f'<svg viewBox="0 0 {w} 28" width="{w}" height="28" style="overflow:visible"><g stroke="{c}" stroke-width="1.4">'
            f'<path d="M{half-54} 14H6"/><path d="M{half+54} 14H{w-6}"/></g>{"".join(parts)}</svg>')


def bar(label, value, cls):
    return (f'<div class="bar"><span class="blabel">{label}</span><div class="track"><div class="fill {cls}" style="width:{value}%"></div></div>'
            f'<span class="bval ltr">{value}<small>%</small></span></div>')


def html(dark=False, a4=False):
    b, a, q = D['beneficiaries'], D['achievement'], D['impact']
    male_pct = round(b['male_students'] / b['total'] * 100, 1)
    vals = {
        'logo': asset('logo-vertical-white' if dark else 'logo-vertical'), 'body_class': ' '.join(c for c, on in [('dark', dark), ('a4', a4)] if on),
        'hero_img': 'stock/s11-waqf.jpg' if dark else 'img/01-quran-light.jpg', 'logo_h': asset('logo-horizontal'), 'band': asset('band-white'),
        'title_a': D['title_a'], 'title_b': D['title_b'], 'program': D['program'], 'period': D['period'], 'region': D['region'],
        'div': divider(), 'div_w': divider(420, True),
        'total': b['total'], 'male': b['male_students'], 'female': b['female_students'], 'male_pct': male_pct, 'female_pct': round(100 - male_pct, 1),
        't_male': b['male_teachers'], 't_female': b['female_teachers'], 't_total': b['male_teachers'] + b['female_teachers'],
        'lessons': f"{a['lessons']:,}", 'sessions': f"{a['sessions']:,}",
        'bars_lessons': bar('أكتوبر', a['lessons_rate']['oct'], 'soft') + bar('نوفمبر', a['lessons_rate']['nov'], 'strong'),
        'bars_sessions': bar('أكتوبر', a['sessions_rate']['oct'], 'soft') + bar('نوفمبر', a['sessions_rate']['nov'], 'strong'),
        'improve': a['improvement'],
        'pages': f"{q['pages']:,}", 'ayat': f"{q['ayat']:,}", 'ajza': q['ajza'], 'khatmat': q['khatmat'], 'note': q['note'],
        'website': D['website'], 'handle': D['handle'],
        'i_student': icon('student'), 'i_users': icon('users'), 'i_teacher': icon('teacher'), 'i_book': icon('book'), 'i_voice': icon('voice'),
        'i_growth': icon('growth'), 'i_page': icon('page'), 'i_ayah': icon('ayah'), 'i_juz': icon('juz'), 'i_globe': icon('globe'),
        'i_social': icon('instagram') + icon('x') + icon('snapchat'),
    }
    out = open('infographic/report.template.html', encoding='utf-8').read()
    for k, v in vals.items():
        out = out.replace(f'[[{k}]]', str(v))
    assert '[[' not in out, out[out.index('[['):][:40]
    return out


def shot(name, w, **kw):
    open(f'infographic/build/{name}.html', 'w', encoding='utf-8').write(html(**kw))
    raw = f'infographic/build/{name}.png'
    subprocess.run([CHROME, '--headless=new', '--no-sandbox', '--disable-gpu', '--hide-scrollbars', '--virtual-time-budget=5000',
                    f'--screenshot={raw}', f'--window-size={w},1920', '--force-device-scale-factor=2',
                    'file://' + os.path.abspath(f'infographic/build/{name}.html')], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return Image.open(raw).convert('RGB')


def main():
    for theme, dark in [('light', False), ('dark', True)]:
        base = f'infographic/out/talqeen-impact-oct-nov-2026-{theme}'
        im = shot(f'story-{theme}', 1080, dark=dark)
        assert im.size == (2160, 3840), im.size
        im.save(f'{base}-4k.png', optimize=True)
        im.save(f'{base}-4k.jpg', quality=95, subsampling=0)
        im.resize((1080, 1920), Image.LANCZOS).save(f'infographic/build/preview-{theme}.jpg', quality=90)
        a4 = shot(f'a4-{theme}', 1358, dark=dark, a4=True).resize((2480, 3508), Image.LANCZOS)  # A4 at 300 dpi
        a4.save(f'{base}-A4-300dpi.png', dpi=(300, 300), optimize=True)
        a4.save(f'{base}-A4-print.pdf', resolution=300.0, quality=95)
        a4.resize((1240, 1754), Image.LANCZOS).save(f'infographic/build/preview-a4-{theme}.jpg', quality=90)
        print(base)


if __name__ == '__main__':
    main()
