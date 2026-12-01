"""Split brand/talqeen-logo.pdf (via pdftocairo -svg) into vector assets for print work.
Usage: python3 card/extract_brand.py   → card/assets/*.svg"""
import copy, re, subprocess, xml.etree.ElementTree as ET

SVG = 'http://www.w3.org/2000/svg'
ET.register_namespace('', SVG)
ET.register_namespace('xlink', 'http://www.w3.org/1999/xlink')
NS = '{%s}' % SVG

subprocess.run(['pdftocairo', '-svg', 'brand/talqeen-logo.pdf', 'card/build/logo-page.svg'], check=True)
root = ET.parse('card/build/logo-page.svg').getroot()
defs = root.find(NS + 'defs')
kids = [c for c in root if c.tag != NS + 'defs']
NUM = re.compile(r'-?\d+\.?\d*(?:e-?\d+)?')


def bbox(els):
    xs, ys = [], []
    for el in els:
        for p in el.iter(NS + 'path'):
            n = [float(x) for x in NUM.findall(p.get('d', ''))]
            xs += n[0::2]
            ys += n[1::2]
    return min(xs), min(ys), max(xs), max(ys)


def write(name, els, recolor=None, with_defs=False, box=None, pad=0.0):
    x0, y0, x1, y1 = box or bbox(els)
    x0, y0, x1, y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
    out = ET.Element(NS + 'svg', {'viewBox': f'{x0:.3f} {y0:.3f} {x1 - x0:.3f} {y1 - y0:.3f}'})
    if with_defs:
        out.append(copy.deepcopy(defs))
    for el in els:
        el = copy.deepcopy(el)
        if recolor:
            for p in el.iter():
                for attr in ('fill', 'stroke'):
                    if p.get(attr) and p.get(attr) != 'none':
                        p.set(attr, recolor)
        out.append(el)
    ET.ElementTree(out).write(f'card/assets/{name}.svg', encoding='unicode', xml_declaration=False)
    print(f'{name:22s} {len(els):4d} elements  {x1 - x0:7.2f} x {y1 - y0:7.2f} pt')


def rows(lo, hi):
    return [c for c in kids if lo <= bbox([c])[1] and bbox([c])[3] <= hi]


horizontal, vertical = kids[0:30], kids[62:92]
write('logo-horizontal', horizontal)
write('logo-vertical', vertical)
write('logo-mark', vertical[0:4])
write('logo-vertical-white', vertical, recolor='#FFFFFF')
write('logo-horizontal-white', horizontal, recolor='#FFFFFF')
write('logo-mark-white', vertical[0:4], recolor='#FFFFFF')
band = rows(320, 362)
write('band', band, with_defs=True, box=(0, 324, 594.55, 358.5))
write('band-white', band, recolor='#FFFFFF', with_defs=True, box=(0, 324, 594.55, 358.5))
field = rows(520, 831)
fx0, fy0, fx1, fy1 = bbox(field)
write('field', field, with_defs=True, box=(0, fy0, 594.55, fy1))
write('field-white', field, recolor='#FFFFFF', with_defs=True, box=(0, fy0, 594.55, fy1))
