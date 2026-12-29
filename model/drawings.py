"""Drawing set from output/data/house.json : PDF (A2), DXF and SVG share one primitive list, so they cannot disagree."""
import json, math, os, csv
from collections import defaultdict
import numpy as np
from shapely.geometry import Polygon, box as sbox, LineString, MultiPolygon, Point, GeometryCollection
from shapely.ops import unary_union
from shapely import affinity
import ezdxf
from reportlab.pdfgen import canvas
from reportlab.lib.colors import Color, HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = ROOT + '/output/drawings'; os.makedirs(OUT + '/dxf', exist_ok=True); os.makedirs(OUT + '/svg', exist_ok=True)
H = json.load(open(ROOT + '/output/data/house.json')); CH = json.load(open(ROOT + '/output/data/checks.json')); FT = 10.7639
MM = 72 / 25.4; INK, GR, LG, ACC = '#23262a', '#7b7f84', '#c9ccd0', '#8a5a34'
def ftin(m): t = round(m / .0254); return f"{t//12}'-{t%12}\""
def polys(g):
    if g.is_empty: return []
    if isinstance(g, Polygon): return [g]
    return [q for p in getattr(g, 'geoms', []) for q in polys(p)]
class D:
    """primitives in metres"""
    def __init__(s, name): s.n = name; s.p = []
    def poly(s, g, layer, fill=None, line=INK, lw=.18):
        for q in polys(g if not isinstance(g, list) else Polygon(g)): s.p.append(('poly', [list(q.exterior.coords)] + [list(r.coords) for r in q.interiors], layer, fill, line, lw))
    def line(s, pts, layer, line=INK, lw=.18, dash=None): s.p.append(('line', [tuple(p) for p in pts], layer, line, lw, dash))
    def arc(s, c, r, a0, a1, layer, line=INK, lw=.13): n = 16; s.line([(c[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), c[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)], layer, line, lw)
    def text(s, x, y, t, h, layer='A-ANNO', col=INK, al='c', rot=0, bold=False): s.p.append(('text', x, y, t, h, layer, col, al, rot, bold))      # h in paper mm
    def dim(s, a, b, off, axis, ext=.12):
        if abs(b - a) < .05: return
        t = f'{round((b-a)*1000):,}'.replace(',', ' ')
        if axis == 'x': s.line([(a, off), (b, off)], 'A-DIMS', GR, .1); [s.line([(v - .09, off - .09), (v + .09, off + .09)], 'A-DIMS', INK, .25) for v in (a, b)]; [s.line([(v, off - ext), (v, off + ext)], 'A-DIMS', GR, .08) for v in (a, b)]; s.text((a + b) / 2, off + .07, t, 1.7 if b - a > .55 else 1.25, 'A-DIMS')
        else: s.line([(off, a), (off, b)], 'A-DIMS', GR, .1); [s.line([(off - .09, v - .09), (off + .09, v + .09)], 'A-DIMS', INK, .25) for v in (a, b)]; [s.line([(off - ext, v), (off + ext, v)], 'A-DIMS', GR, .08) for v in (a, b)]; s.text(off - .07, (a + b) / 2, t, 1.7 if b - a > .55 else 1.25, 'A-DIMS', rot=90)
    def dims(s, vals, off, axis): v = sorted({round(x, 3) for x in vals}); [s.dim(a, b, off, axis) for a, b in zip(v, v[1:])]
    def pdf(s, c, ox, oy, sc):
        k = 1000 / sc * MM; X = lambda p: (ox + p[0] * k, oy + p[1] * k)
        for q in s.p:
            if q[0] == 'poly':
                pa = c.beginPath()
                for r in q[1]: pa.moveTo(*X(r[0])); [pa.lineTo(*X(v)) for v in r[1:]]; pa.close()
                if q[3]: c.setFillColor(HexColor(q[3]))
                if q[4]: c.setStrokeColor(HexColor(q[4])); c.setLineWidth(q[5] * MM)
                c.drawPath(pa, stroke=1 if q[4] else 0, fill=1 if q[3] else 0, fillMode=0)
            elif q[0] == 'line':
                c.setStrokeColor(HexColor(q[3])); c.setLineWidth(q[4] * MM); c.setDash(*( [q[5]] if q[5] else [[]])); pa = c.beginPath(); pa.moveTo(*X(q[1][0])); [pa.lineTo(*X(v)) for v in q[1][1:]]; c.drawPath(pa); c.setDash([])
            else:
                _, x, y, t, h, _, col, al, rot, bold = q; c.saveState(); c.translate(*X((x, y))); c.rotate(rot); c.setFillColor(HexColor(col)); c.setFont('Helvetica-Bold' if bold else 'Helvetica', h * MM * 1.35); getattr(c, dict(c='drawCentredString', l='drawString', r='drawRightString')[al])(0, 0, t); c.restoreState()
    def dxf(s, sc):
        d = ezdxf.new('R2018', setup=True); d.units = ezdxf.units.MM; m = d.modelspace()
        for q in s.p:
            ly = q[2] if q[0] != 'text' else q[5]
            if ly not in d.layers: d.layers.add(ly, color={'A-WALL': 7, 'A-GLAZ': 4, 'A-DOOR': 3, 'A-FURN': 8, 'A-DIMS': 1, 'A-ANNO': 2, 'A-STRS': 6}.get(ly, 9))
            a = dict(layer=ly)
            if q[0] == 'poly':
                for r in q[1]: m.add_lwpolyline([(x * 1000, y * 1000) for x, y in r], close=True, dxfattribs=a)
                if ly == 'A-WALL': h = m.add_hatch(color=8, dxfattribs=a); [h.paths.add_polyline_path([(x * 1000, y * 1000) for x, y in r], is_closed=True, flags=1 if i == 0 else 16) for i, r in enumerate(q[1])]
            elif q[0] == 'line': m.add_lwpolyline([(x * 1000, y * 1000) for x, y in q[1]], dxfattribs=a)
            else: m.add_text(q[3], height=q[4] * sc, rotation=q[8], dxfattribs=a).set_placement((q[1] * 1000, q[2] * 1000), align=dict(c=ezdxf.enums.TextEntityAlignment.CENTER, l=ezdxf.enums.TextEntityAlignment.LEFT, r=ezdxf.enums.TextEntityAlignment.RIGHT)[q[7]])
        d.saveas(f'{OUT}/dxf/{s.n}.dxf')
    def svg(s, bb, sc=75):
        k = 100; X = lambda p: f'{(p[0]-bb[0])*k:.1f},{(bb[3]-p[1])*k:.1f}'; o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {(bb[2]-bb[0])*k:.0f} {(bb[3]-bb[1])*k:.0f}" font-family="Inter,Helvetica,Arial,sans-serif">']; mm = sc / 10
        for q in s.p:
            if q[0] == 'poly': o.append(f'<path d="{" ".join("M" + " L".join(X(p) for p in r) + "Z" for r in q[1])}" fill="{q[3] or "none"}" fill-rule="evenodd" stroke="{q[4] or "none"}" stroke-width="{q[5]*mm:.2f}"/>')
            elif q[0] == 'line': o.append(f'<path d="M{" L".join(X(p) for p in q[1])}" fill="none" stroke="{q[3]}" stroke-width="{q[4]*mm:.2f}"' + (f' stroke-dasharray="{" ".join(str(round(v*2,1)) for v in q[5])}"' if q[5] else '') + '/>')
            else:
                x, y = X((q[1], q[2])).split(','); t = q[3].replace('&', '&amp;'); o.append(f'<text x="{x}" y="{y}" font-size="{q[4]*mm*1.35:.1f}" fill="{q[6]}" text-anchor="{dict(c="middle",l="start",r="end")[q[7]]}"' + (f' transform="rotate({-q[8]} {x} {y})"' if q[8] else '') + (' font-weight="600"' if q[9] else '') + f'>{t}</text>')
        open(f'{OUT}/svg/{s.n}.svg', 'w', encoding='utf8').write('\n'.join(o) + '</svg>')
RM = {r['id']: r for r in H['rooms']}; WL = {w['id']: w for w in H['walls']}; LV = H['levels']
TINT = dict(living='#f5ecdd', bed='#f1e6d8', bath='#e3ebec', circ='#f3f1ec', service='#ececea', studio='#e4e1ea', garage='#eeeeee')
def fp(f): return affinity.translate(affinity.rotate(sbox(-f['w'] / 2, -f['d'] / 2, f['w'] / 2, f['d'] / 2), f['rot'], origin=(0, 0)), f['x'], f['y'])
def loc(f, pts): a = math.radians(f['rot']); return [(f['x'] + x * math.cos(a) - y * math.sin(a), f['y'] + x * math.sin(a) + y * math.cos(a)) for x, y in pts]
def furniture(d, lv, col, sb=False):
    ln, fl = ('#8d7f6d', '#fffdf8') if col else (GR, None); L = 'A-FURN'
    for f in H['furniture']:
        if f['level'] != lv or f.get('hide') or f['kind'] in ('tv', 'mirror', 'art', 'cloud', 'pendant_row', 'pendant_linear', 'fireplace', 'camera_mount', 'curtain', 'acoustic_panel', 'slat_panel', 'media_low', 'mech_panel', 'ev_charger') and not (f['kind'] == 'acoustic_panel' and not col): continue
        w, dd, k = f['w'], f['d'], f['kind']; q = lambda *r: Polygon(loc(f, [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])])); ci = lambda x, y, r: Polygon(loc(f, [(x + r * math.cos(i * .3927), y + r * math.sin(i * .3927)) for i in range(16)]))
        ff = {'rug': '#e9dfcd', 'platform': '#e2cda9', 'plant': '#cfdcc0'}.get(k, fl) if col else None
        if k in ('plant', 'floor_lamp', 'side_table', 'metal_stool', 'mic_stand', 'cafe_table', 'fire_bowl', 'water_tank') or k == 'coffee_table' and w < 1: d.poly(ci(0, 0, w / 2), L, ff, ln, .12); d.poly(ci(0, 0, w / 6), L, None, ln, .08); continue
        d.poly(fp(f), L, ff, ln, .13)
        if k in ('sofa', 'outdoor_sofa'): d.poly(q(-w / 2 + .15, -dd / 2, w / 2 - .15, dd / 2 - .22), L, None, ln, .09); [d.line(loc(f, [(x, -dd / 2), (x, dd / 2 - .22)]), L, ln, .09) for x in ([0] if w < 2.3 else [-(w - .3) / 6, (w - .3) / 6])]
        elif k in ('armchair', 'lounge_chair', 'outdoor_arm', 'office_chair'): d.poly(q(-w / 2 + .1, -dd / 2, w / 2 - .1, dd / 2 - .15), L, None, ln, .09)
        elif k in ('dining_chair', 'stack_chair', 'stool', 'outdoor_chair'): d.line(loc(f, [(-w / 2, dd / 2 - .07), (w / 2, dd / 2 - .07)]), L, ln, .09)
        elif k == 'bed': n = 2 if w > 1.4 else 1; [d.poly(q(-w / 2 + .08 + i * w / n, dd / 2 - .55, -w / 2 - .08 + (i + 1) * w / n, dd / 2 - .15), L, None, ln, .09) for i in range(n)]; d.line(loc(f, [(-w / 2, dd / 2 - .72), (w / 2, dd / 2 - .72)]), L, ln, .09)
        elif k in ('vanity', 'vanity2'): [d.poly(ci(x, 0, .18), L, None, ln, .09) for x in ((0,) if k == 'vanity' else (-w / 4, w / 4))]
        elif k == 'wc': d.poly(q(-w / 2, dd / 2 - .2, w / 2, dd / 2), L, None, ln, .09); d.poly(ci(0, -.12, .17), L, None, ln, .09)
        elif k in ('bath_free', 'bath_built'): d.poly(q(-w / 2 + .08, -dd / 2 + .08, w / 2 - .08, dd / 2 - .08).buffer(.06), L, None, ln, .09)
        elif k == 'shower': d.line(loc(f, [(-w / 2, -dd / 2), (w / 2, dd / 2)]), L, ln, .08); d.line(loc(f, [(-w / 2, dd / 2), (w / 2, -dd / 2)]), L, ln, .08)
        elif k in ('wardrobe', 'wardrobe_open', 'lockers', 'coat_wall'): d.line(loc(f, [(-w / 2, 0), (w / 2, 0)]), L, ln, .08); [d.line(loc(f, [(-w / 2 + (i + .5) * w / int(w / .12), -.18), (-w / 2 + (i + .5) * w / int(w / .12) + .03, .18)]), L, ln, .06) for i in range(int(w / .12))]
        elif k == 'kitchen_run' and f.get('items') == 'sink': sx = 0 if f['id'] == 'K-S' else -w / 2 + 1; d.poly(q(sx - .4, -.17, sx + .4, .22), L, None, ln, .09)
        elif k == 'kitchen_run': cx = w / 2 - 1.45; [d.poly(ci(cx + u, v, .09), L, None, ln, .09) for u in (-.2, .2) for v in (-.12, .12)]
        elif k == 'laundry_run': [d.poly(ci(x, -.02, .22), L, None, ln, .09) for x in (-.75, -.12)]
        elif k == 'studio_desk': [d.poly(affinity.rotate(q(x - .12, .1, x + .12, .35), -s * 26), L, None, ln, .09) for x, s in ((-.72, -1), (.72, 1))]
        elif k == 'keyboard': [d.line(loc(f, [(-w / 2 + .1 + i * .07, -dd / 2), (-w / 2 + .1 + i * .07, -.02)]), L, ln, .06) for i in range(int((w - .12) / .07))]
def plan(lv, col):
    d = D({'B': 'basement', 'G': 'ground', 'U': 'upper'}[lv] + ('-furnished' if col else '-technical'))
    for r in H['rooms']:
        if r['level'] == lv: d.poly(r['poly'], 'A-FLOR', TINT[r['use']] if col else None, None)
    if lv == 'U':
        fw = [q for q in H['solids'] if q['id'] in ('R-FRONT', 'R-GUEST', 'R-PATIO')]; mainb = sbox(0, 0, 13.8, 11.2)
        for q in fw: d.poly(Polygon(q['poly'], q['holes']).difference(mainb), 'A-ROOF', '#f4f4f3', LG, .15)
        d.poly(H['void']['poly'], 'A-FLOR', '#ffffff', GR, .15); d.text(7.08, 7.9, 'open to', 1.3, col=GR); d.text(7.08, 7.7, 'below', 1.3, col=GR)
        l = H['lantern']; d.line([(l[0], l[1]), (l[2], l[1]), (l[2], l[3]), (l[0], l[3]), (l[0], l[1])], 'A-ROOF', ACC, .18, [4, 2]); d.text(l[2] - .08, l[3] - .17, 'roof lantern over', 1.4, col=ACC, al='r')
    if lv == 'G':
        for q in H['solids']:
            if q['cat'] == 'paving' and q['id'] in ('S-DECK', 'S-PORCH', 'S-GPAD', 'S-DST0', 'S-DST1'): d.poly(q['poly'], 'A-SITE', '#efe6d8' if col and 'D' in q['id'][2] else '#f3f3f1', GR, .12)
        pr = next(q for q in H['solids'] if q['id'] == 'R-PATIO'); d.line(pr['poly'] + pr['poly'][:1], 'A-ROOF', GR, .13, [5, 3]); d.text(6.6, -3.55, 'covered patio', 2.0, col=GR); d.text(8.0, 13.95, 'covered entrance', 1.5, col=GR)
        d.poly(next(q for q in H['solids'] if q['id'] == 'CH-1')['poly'], 'A-WALL', '#6d6a66' if not col else '#8b8378', INK, .2)
    if lv in 'BG':
        for w in H['wells']: d.poly(sbox(*w[1:5]), 'A-SITE', None if lv == 'G' else '#eef1ea', GR, .12); d.text((w[1] + w[3]) / 2, (w[2] + w[4]) / 2 - .05, 'garden well' if w[5] == 'S' else 'well', 1.4, col=GR)
    furniture(d, lv, col)
    cut = unary_union([sbox(*w['rect']) for w in H['walls'] if w['level'] == lv])
    guests = unary_union([sbox(*w['rect']) for w in H['walls'] if w['id'].startswith('B-F')]) if lv == 'G' else None
    ops = [o for o in H['openings'] if o['level'] == lv]; cut = cut.difference(unary_union([sbox(*o['rect']).buffer(.0005, join_style=2) for o in ops]))
    studio = unary_union([sbox(*w['rect']) for w in H['walls'] if w['level'] == lv and w['type'].startswith('STUDIO')])
    if guests: d.poly(guests, 'A-WALL', '#d8d8d6', GR, .13); d.text(-.7, 8.6, 'guest stair below', 1.5, col=GR, rot=90)
    d.poly(cut, 'A-WALL', '#3a3d41' if not col else '#4a4641', INK, .3)
    if not studio.is_empty and not col: d.poly(studio.intersection(cut), 'A-WALL', ACC, INK, .2)
    for o in ops:
        x0, y0, x1, y1 = o['rect']; ax = o['axis'] == 'x'; t = (y1 - y0) if ax else (x1 - x0); mid = (y0 + y1) / 2 if ax else (x0 + x1) / 2
        if o['kind'] == 'window' or o.get('style') == 'slider':
            d.poly(sbox(*o['rect']), 'A-GLAZ', '#ffffff', INK, .13); [d.line([(x0, v), (x1, v)] if ax else [(v, y0), (v, y1)], 'A-GLAZ', '#3b7ea1', .15) for v in (mid - .02, mid + .02)]
            if not col: d.text(*(((x0 + x1) / 2, (y0 - .22 if mid < 5 else y1 + .12)) if ax else ((x0 - .12 if mid < 5 else x1 + .22), (y0 + y1) / 2)), o['id'], 1.35, 'A-GLAZ', '#3b7ea1', rot=0 if ax else 90)
        elif o['kind'] == 'door':
            st = o.get('style'); W_ = o['w']; a0, a1 = o['a0'], o['a1']; P = (lambda u, v: (u, v)) if ax else (lambda u, v: (v, u))
            if st in ('pocket',): d.line([P(a0, mid), P(a1 - .1, mid)], 'A-DOOR', INK, .25); d.line([P(a0 - W_ * .8, mid), P(a0, mid)], 'A-DOOR', GR, .12, [2, 2])
            elif st == 'garage': d.line([P(a0, mid), P(a1, mid)], 'A-DOOR', INK, .3)
            elif st == 'closet': d.line([P(a0, mid - .03), P((a0 + a1) / 2 + .03, mid - .03)], 'A-DOOR', INK, .2); d.line([P((a0 + a1) / 2 - .03, mid + .03), P(a1, mid + .03)], 'A-DOOR', INK, .2)
            else:
                sg = {'N': 1, 'E': 1, 'S': -1, 'W': -1}.get(o.get('swing'), -1); face = mid + sg * t / 2
                def leaf(h, L, dr):
                    d.line([P(h, face), P(h, face + sg * L)], 'A-DOOR', INK, .25); pts = [P(h + dr * L * math.sin(i * math.pi / 24), face + sg * L * math.cos(i * math.pi / 24)) for i in range(13)]; d.line(pts, 'A-DOOR', GR, .1)
                if st in ('double', 'glazed2'): leaf(a0, W_ / 2, 1); leaf(a1, W_ / 2, -1)
                elif st == 'entry': lw = o['leaf']; leaf(a1 if o['id'] == 'D-G01' else a0, lw, -1 if o['id'] == 'D-G01' else 1)
                elif o.get('hinge'): leaf(a1, W_, -1)
                else: leaf(a0, W_, 1)
            if not col: d.text(*(((a0 + a1) / 2, mid - .05) if ax else (mid + .05, (a0 + a1) / 2)), o['id'][2:], 1.05, 'A-DOOR', ACC, rot=0 if ax else 90)
    # stairs
    for s in H['stairs']:
        show = s['level'] == lv or lv == 'U' and s['id'] in ('ST-U1', 'ST-U2')
        if not show and not (lv == 'G' and s['id'] == 'ST-B1'): continue
        if lv == 'G' and s['id'] == 'ST-U2': continue
        if lv == 'B' and s['id'] == 'ST-B1': continue
        ls = GR if (lv == 'G' and s['id'] == 'ST-B1') or lv == 'U' else INK; [d.line([(s['x0'], s['y0'] + s['dir'] * i * s['going']), (s['x1'], s['y0'] + s['dir'] * i * s['going'])], 'A-STRS', ls, .12) for i in range(s['risers'])]
        xm = (s['x0'] + s['x1']) / 2; up = not (lv == 'U' or s['id'] == 'ST-B1'); ya, yb = (s['y0'], s['y1']) if up else (s['y1'], s['y0']); g = .25 * (1 if yb > ya else -1); d.line([(xm, ya), (xm, yb - g)], 'A-STRS', ls, .13); d.line([(xm - .09, yb - g * 1.8), (xm, yb - g), (xm + .09, yb - g * 1.8)], 'A-STRS', ls, .13); d.text(xm + .13, ya + (.12 if yb > ya else -.28), ('UP ' if up else 'DN ') + str(s['risers']) + 'R', 1.2, 'A-STRS', ls, al='l')
    if lv in 'GU': d.line([(5.4, 7.1), (5.4, 9.62)], 'A-STRS', INK, .2); d.line([(4.25, 9.62), (6.55, 9.62)], 'A-STRS', INK, .12)
    # room labels
    OFF = {'G-LDK': None, 'G-HALL': (7.75, 6.35), 'U-GAL': (6.6, 6.55), 'B-COR': (7.6, 6.75), 'G-OFF': (11.6, 10.55), 'B-LOB': (2.3, 6.85), 'U-PRIM': (10.6, 4.35), 'U-CHIZ': (5.75, 4.42), 'U-BED3': (1.6, 4.3), 'U-BED4': (1.1, 8.55), 'B-CTRL': (11.3, 11.35), 'B-HALL': (3.7, 3.05), 'U-ENS': (11.0, 9.1), 'B-PRAY': (11.1, 2.75), 'B-GST': (-.7, 6.55), 'B-KIT': (8.0, 8.4), 'B-STR': (4.86, 9.9), 'U-DRESS': (11.5, 6.6), 'B-BATH': (3.0, 8.2), 'B-MECH': (1.35, 8.45), 'G-MUD': (2.3, 9.25), 'G-PWD': (9.9, 6.75), 'B-BOOTH': (11.65, 6.35), 'B-LOWST': (5.0, 9.6)}
    for r in H['rooms']:
        if r['level'] != lv or r['id'] == 'G-COAT': continue
        c = OFF.get(r['id']) or tuple(Polygon(r['poly']).centroid.coords[0]); big = r['area'] > 7; h = 2.1 if big else 1.5
        if r['id'] == 'G-LDK':
            for n, x, y, q in (('Kitchen', 1.75, 2.75, '4.60 x 5.10 m'), ('Dining', 6.65, 4.95, '3.20 x 5.10 m'), ('Living', 11.2, 4.62, '5.20 x 5.10 m')): d.text(x, y, n, 2.1, bold=True); d.text(x, y - .24, q, 1.5, col=GR)
            continue
        nm = r['name']; rot = 90 if r['id'] in ('B-GST', 'B-CHR') else 0
        if rot: d.text(c[0], c[1] if r['id'] == 'B-CHR' else c[1] + 3, nm, 1.4, rot=90); continue
        if not big and len(nm) > 13 and ' ' in nm: a, b = nm.rsplit(' ', 1); d.text(c[0], c[1] + .1, a, h, bold=True); d.text(c[0], c[1] - .09, b, h, bold=True); y = c[1] - .09
        else: d.text(c[0], c[1], nm, h, bold=True); y = c[1]
        if big or not col: d.text(c[0], y - (.23 if big else .18), (f"{r['dims'][0]:.2f} x {r['dims'][1]:.2f} m" if len(r['poly']) == 4 or r['id'] in ('G-OFF', 'B-CTRL') else '') , h * .72, col=GR)
        if big: d.text(c[0], y - .43, f"{r['area']:.1f} m² / {r['area']*FT:.0f} sq ft", h * .72, col=GR)
    if not col:
        ex = lambda wid: [v for o in ops if o['wall'] == wid for v in (o['a0'], o['a1'])]; so = -.75 if lv == 'U' else -4.75 if lv == 'G' else -2.1
        d.dims([0, 13.8] + ex(f'{lv}-XS'), so, 'x'); d.dim(0, 13.8, so - .55, 'x'); ea = 14.6 if lv == 'U' else 15.2; yt = 11.2 if lv == 'U' else 13.4
        d.dims([0, yt] + ex(f'{lv}-XE') + ([11.2]), ea, 'y'); d.dim(0, yt, ea + .6, 'y')
        nx = {'U': 11.95, 'G': 18.7, 'B': 14.1}[lv]; d.dims({'U': [0, 13.8] + ex('U-XN'), 'G': [0, 6.7] + ex('G-GN'), 'B': [8.75, 13.8]}[lv], nx, 'x'); 
        if lv == 'G': d.dims([8.75, 13.8] + ex('G-SN'), 14.7, 'x'); d.dims([0, 11.2, 18.0], -2.35, 'y')
        if lv == 'U': d.dims([0, 11.2] + ex('U-XW'), -.8, 'y')
        if lv == 'B': d.dims([5.6, 12.5], -2.2, 'y'); d.dims([.0, .4, 7.6, 7.8, 8.8, 9.0, 13.4, 13.8], -2.95 + .3, 'x') if 0 else None
        # internal chains
        ys = {'B': (1.0, [.4, 7.6, 7.8, 8.8, 9.0, 13.4]), 'G': (5.93, [.4, 2.3, 2.45, 4.1, 4.25, 9.0, 9.15, 10.75, 10.9, 13.4]), 'U': (.75, [.4, 4.05, 4.2, 7.75, 7.9, 13.4])}[lv]; [d.dim(a, b, ys[0], 'x') for a, b in zip(ys[1], ys[1][1:]) if b - a > .3]
        xs = {'B': (13.0, [.4, 3.9, 4.05, 5.35, 5.65, 7.75, 8.05, 12.85]), 'G': (3.95, [5.64, 8.0, 8.15, 10.8]), 'U': (13.15, [.4, 5.4, 5.54, 7.55, 7.7, 10.8])}[lv]; [d.dim(a, b, xs[0], 'y') for a, b in zip(xs[1], xs[1][1:]) if b - a > .3]
        for tg, a, b in (('A', (6.0, 19.2 if lv == 'G' else 14.6), (6.0, -4.3 if lv == 'G' else -1.7)), ('B', (-2.0, 2.9), (14.75, 2.9))):
            d.line([a, b], 'A-ANNO', ACC, .13, [8, 2, 1, 2]); [d.poly(Point(p).buffer(.19), 'A-ANNO', '#ffffff', ACC, .18) or d.text(p[0], p[1] - .07, tg, 1.8, col=ACC, bold=True) for p in (a, b)]
    return d
# ------------------------------------------------------------------ projected elevations / sections with exact hidden-surface removal
TONE = dict(brick='#efe9dd', stone='#e6dfcf', plinth='#d9d3c6', cedar='#c79a6c', soffit='#d3ab7c', metal='#5a5e63', paint='#faf9f6', ceiling='#ffffff', concrete='#dddcd9', oak='#e6cfa8', stone_floor='#e2e0da', deck='#cfbfa8', paver='#e4e1db', paver_dark='#b5b5b3', glass='#dcebf1', grass='#dfe6d2', gravel='#dedad2')
def faces(view, cut=None):
    """view: unit axis we look along: ('y',+1) = looking north. returns [(depth, polygon(u,z), tone, element)] of viewer-facing faces"""
    ax, sg = view; ai = 'xy'.index(ax); ui = 1 - ai; out = []; us = (1 if (ax, sg) in (('y', 1), ('x', -1)) else -1)
    el = [(w['id'], w['mesh'], ['paint', w['mat'] or 'paint']) for w in H['walls']] + [(s['id'], s['mesh'], [s['mat']]) for s in H['solids'] if s['cat'] not in ('lawn', 'street', 'well', 'fence') and not s['id'].startswith(('S-DRIVE', 'S-GUEST', 'S-TERR', 'S-LINK', 'S-WALK'))]
    for id_, m, mats in el:
        gr = defaultdict(list); V = m['v']
        for f, t in zip(m['f'], m['t']):
            p = np.array([V[i] for i in f]); n = np.cross(p[1] - p[0], p[2] - p[0]); L = np.linalg.norm(n)
            if L < 1e-9: continue
            n = n / L
            if n[ai] * sg > -1e-3: continue
            dep = p[:, ai] * sg
            if cut is not None:
                k = cut * sg
                if dep.max() < k + 1e-6: continue
                if dep.min() < k - 1e-6:      # keep only the part of the face beyond the cutting plane
                    o_ = []
                    for i in range(len(p)):
                        a, b, da, db = p[i], p[(i + 1) % len(p)], dep[i] - k, dep[(i + 1) % len(p)] - k
                        if da >= 0: o_.append(a)
                        if da * db < 0: o_.append(a + (b - a) * da / (da - db))
                    if len(o_) < 3: continue
                    p = np.array(o_); dep = p[:, ai] * sg
            q = Polygon([(us * a[ui], a[2]) for a in p])
            if q.is_valid and q.area > 1e-6: gr[(tuple(np.round(n, 2)), round(float(p[0] @ n), 3), t)].append((q, dep.mean() if abs(n[ai]) > .9 else dep.min()))
        for (n, _, t), l in gr.items(): out.append((float(np.mean([x[1] for x in l])), unary_union([x[0] for x in l]), TONE.get(mats[min(t, len(mats) - 1)], '#eeeeee'), id_))
    for o in H['openings']:
        if o['axis'] == ax or o['kind'] == 'opening': continue
        w = WL[o['wall']]; x0, y0, x1, y1 = w['rect']; pos = ((y0 + y1) / 2 if ax == 'y' else (x0 + x1) / 2) * sg
        if cut is not None and pos < cut * sg: continue
        a, b = sorted((us * o['a0'], us * o['a1'])); st = o.get('style'); f = .06; gl = '#cfe0e8' if o['kind'] == 'window' or st in ('slider', 'glazed2') else TONE['cedar'] if st in ('garage', 'entry') else '#ead9bd'
        out.append((pos + .001, sbox(a, o['z0'], b, o['z1']), '#5a5e63' if o['kind'] == 'window' or st in ('slider', 'entry', 'garage') else '#ffffff', 'fr')); n = o.get('lites', 1) if o['kind'] == 'window' else 2 if st in ('slider', 'glazed2', 'double') else 1
        for i in range(n): out.append((pos, sbox(a + f + i * (b - a - f) / n, o['z0'] + (f if o['kind'] == 'window' else .02), a + (i + 1) * (b - a - f) / n, o['z1'] - f), gl, 'gl'))
    return sorted(out, key=lambda t: t[0])
def elevation(name, view, cut=None, d=None):
    d = d or D(name); occ = Polygon(); vis = []
    for dep, q, tone, id_ in faces(view, cut):
        v = q.difference(occ)
        if v.area > 1e-4 and not v.buffer(-.012).is_empty: vis.append((v, tone)); occ = unary_union([occ, q.buffer(1e-4)])
    for v, tone in vis: d.poly(v, 'A-ELEV', tone, INK, .11)
    if cut is None: d.poly(occ.buffer(0), 'A-ELEV-OUTL', None, INK, .3)
    return d, occ
def levels(d, x, side='r'):
    for n, z in (('Roof lantern', 9.58), ('Ridge', H['roof']['ridge']), ('Upper ceiling', 6.70), ('Upper floor', 4.0), ('Ground floor', .6), ('Grade', 0.0), ('Basement floor', -2.5)): d.line([(x, z), (x + 1.5, z)], 'A-ANNO', GR, .1); d.text(x + 1.5, z + .06, f'{n}  {z:+.2f}', 1.5, col=GR, al='r')
def section(name, axis, c, sg):
    d, _ = elevation(name, (axis, sg), c); ai = 'xy'.index(axis); us = (1 if (axis, sg) in (('y', 1), ('x', -1)) else -1); cutp = []
    def iv(poly): L = LineString([(c, -99), (c, 99)] if ai == 0 else [(-99, c), (99, c)]).intersection(poly); return [sorted((us * g.bounds[1 - ai], us * g.bounds[3 - ai])) for g in (getattr(L, 'geoms', [L])) if not g.is_empty and g.length > 1e-4]
    for w in H['walls']:
        zz = [(w['z0'], w['z1'])]
        for o in H['openings']:
            if o['wall'] == w['id'] and o['axis'] == axis and o['a0'] < c < o['a1']: zz = [q for a, b in zz for q in ((a, min(b, o['z0'])), (max(a, o['z1']), b)) if q[1] - q[0] > .01]; r = iv(sbox(*o['rect'])); [d.line([((a + b) / 2, o['z0']), ((a + b) / 2, o['z1'])], 'A-GLAZ', '#3b7ea1', .3) for a, b in r]
        [cutp.append(sbox(a, z0, b, z1)) for a, b in iv(sbox(*w['rect'])) for z0, z1 in zz]
    for s in H['solids']:
        if s['cat'] in ('lawn', 'street'): continue
        if s['t'] == 'ext': [cutp.append(sbox(a, s['z0'], b, s['z1'])) for a, b in iv(Polygon(s['poly'], s['holes']))]
        elif s['t'] == 'prof' and s['axis'] == 'x' and axis == 'x' and s['a0'] < c < s['a1']: cutp.append(Polygon([(us * y, z) for y, z in s['poly']]))
    e, ro = .9, H['roof']; top = lambda x, y: ro['z_eave'] + ro['slope'] * min(x + e, 13.8 + e - x, y + e, 11.2 + e - y); ln = H['lantern']; rng = np.linspace(-e, (11.2 if ai == 0 else 13.8) + e, 200); segs = [[], []]
    for v in rng:
        x, y = (c, v) if ai == 0 else (v, c)
        if ln[0] < x < ln[2] and ln[1] < y < ln[3]: continue
        segs[int(v > ln[1 - ai])].append((us * v, top(x, y)))
    for g in segs:
        if len(g) > 2: cutp.append(Polygon(g + [(a, max(6.79, z - .10)) for a, z in g[::-1]]).buffer(0))
    earth = sbox(-30, -4.2, 30, 0); void = unary_union([Polygon(H['foot'])] + [sbox(*w[1:5]) for w in H['wells']])
    occ = [sorted((us * a, us * b)) for a, b in [sorted((g.bounds[1 - ai], g.bounds[3 - ai])) for g in getattr(LineString([(c, -99), (c, 99)] if ai == 0 else [(-99, c), (99, c)]).intersection(void), 'geoms', [LineString([(c, -99), (c, 99)] if ai == 0 else [(-99, c), (99, c)]).intersection(void)])]]
    bas = unary_union([sbox(0, 0, 13.8, 11.2), sbox(8.75, 11.2, 13.8, 13.4), sbox(-1.7, 5.6, 0, 12.5)]); dig = [sbox(a, -2.70, b, 1) for a, b in iv(bas)] + [sbox(a, -1.85, b, 1) for w in H['wells'] for a, b in iv(sbox(*w[1:5]))]
    lo, hi = (min(us * -8, us * 24), max(us * -8, us * 24)) if ai == 0 else (min(us * -2.92, us * 15.37), max(us * -2.92, us * 15.37)); gnd = sbox(lo, -3.5, hi, 0).difference(unary_union(dig)); d.poly(gnd, 'A-GRND', '#e9e4da', '#b8ae9c', .13)
    d.poly(unary_union(cutp), 'A-WALL', '#3a3d41', INK, .25); L_ = LV
    for r in H['rooms']:
        for a, b in iv(Polygon(r['poly'])):
            if b - a > 1.0 and r['id'] not in ('G-VEST',): d.text((a + b) / 2, r['z'] + r['h'] * .52, r['name'], 1.7 if b - a > 2 else 1.2, bold=True); d.text((a + b) / 2, r['z'] + r['h'] * .52 - .22, f"clear {r['h']:.2f} m", 1.3, col=GR)
    return d
def sunpos(m, dd, h):
    import datetime as dt
    n = (dt.datetime(2027, m, dd) + dt.timedelta(hours=h - H['tz']) - dt.datetime(2000, 1, 1, 12)).total_seconds() / 86400; R = math.radians; L, g = R((280.46 + .9856474 * n) % 360), R((357.528 + .9856003 * n) % 360); lam = L + R(1.915 * math.sin(g) + .02 * math.sin(2 * g)); e = R(23.439); ra = math.atan2(math.cos(e) * math.sin(lam), math.cos(lam)); dec = math.asin(math.sin(e) * math.sin(lam)); ha = R(((18.697374558 + 24.06570982441908 * n) % 24) * 15 + H['lon']) - ra; la = R(H['lat']); al = math.asin(math.sin(la) * math.sin(dec) + math.cos(la) * math.cos(dec) * math.cos(ha)); return math.degrees(al), math.degrees(math.atan2(-math.sin(ha), math.tan(dec) * math.cos(la) - math.sin(la) * math.cos(ha))) % 360
def site():
    d = D('site-plan'); L = H['lot']; x0, y0, x1, y1 = L['x0'], L['y0'], L['x0'] + L['w'], L['y0'] + L['d']; d.poly(sbox(x0, y0, x1, y1), 'C-PROP', '#eef2e6', INK, .35); d.poly(sbox(x0 - 3, y1, x1 + 3, y1 + 1.6), 'C-ROAD', '#eeeeec', GR, .13); d.poly(sbox(x0 - 3, y1 + 1.6, x1 + 3, y1 + 4.2), 'C-ROAD', '#eef2e6', None); d.poly(sbox(x0 - 3, y1 + 4.2, x1 + 3, y1 + 7), 'C-ROAD', '#dcdcda', GR, .13); d.text((x0 + x1) / 2, y1 + 5.3, 'STREET (north, provisional)', 2.4, col=GR); d.text(3.35, y1 + .6, 'public sidewalk', 1.6, col=GR)
    for k, p in H['pave'].items(): d.poly(sbox(*p), 'C-PAVE', '#d5d2cc' if k == 'drive' else '#f5f1e8', GR, .13)
    for b in H['beds']: d.poly(sbox(*b[1:]), 'L-PLNT', '#c4d3ad', '#8fa577', .13)
    d.poly(sbox(*H['play']), 'L-SITE', '#f1e3c0', GR, .13)
    for s in H['solids']:
        if s['id'] in ('S-DECK', 'S-PORCH', 'S-GPAD', 'S-DST0', 'S-DST1'): d.poly(s['poly'], 'C-PAVE', '#e6d9c4', GR, .13)
        if s['cat'] == 'fence': d.poly(s['poly'], 'C-FENC', '#8a5a34', ACC, .2)
    for w in H['wells']: d.poly(sbox(*w[1:5]), 'C-WELL', '#cfd6cf', INK, .15)
    furniture(d, 'S', True)
    for s in H['solids']:
        if s['id'] in ('R-FRONT', 'R-GUEST', 'R-PATIO'): d.poly(Polygon(s['poly'], s['holes']), 'A-ROOF', '#c9cbcd' if s['id'] != 'R-PATIO' else None, INK, .2)
    e = .9; d.poly(sbox(-e, -e, 13.8 + e, 11.2 + e), 'A-ROOF', '#a9adb1', INK, .3); h = 6.5; ym = 5.6; [d.line(q, 'A-ROOF', INK, .15) for q in ([(-e, -e), (-e + h, ym)], [(-e, 12.1), (-e + h, ym)], [(14.7, -e), (14.7 - h, ym)], [(14.7, 12.1), (14.7 - h, ym)], [(-e + h, ym), (14.7 - h, ym)])]; l = H['lantern']; d.poly(sbox(l[0] - .55, l[1] - .55, l[2] + .55, l[3] + .55), 'A-ROOF', '#8d9196', INK, .25); d.line(H['foot'] + H['foot'][:1], 'A-WALL', '#ffffff', .15, [4, 2])
    for x, y, hh, k in H['trees']:
        if x0 - 2 < x < x1 + 2 and y0 - 2 < y < y1 + 5: d.poly(Point(x, y).buffer(hh * .28), 'L-PLNT', None, '#6f8a55', .2); d.poly(Point(x, y).buffer(.12), 'L-PLNT', '#6f8a55', None)
    for n, a, b, c, e_ in H['snow']: d.line([(a, b), (c, b), (c, e_), (a, e_), (a, b)], 'C-SNOW', '#3b7ea1', .2, [3, 2]); d.text((a + c) / 2, (b + e_) / 2, n if c - a > 2 else 'Snow', 1.6, col='#3b7ea1')
    for t, x, y in (('Private family garden', 6.4, -9.3), ('Play area', .15, -9.5), ('Terrace, fire bowl', 11.7, -7.35), ('Driveway, 2 visitor cars', 3.2, 21.0), ('Snow storage', 0, 0)): d.text(x, y, t, 1.8) if x or y else None
    d.text(7.95, 19.5, 'Front walk, 1:20', 1.6, rot=90); d.text(-1.5, 18.8, 'Fellowship path', 1.6, rot=90); d.text(5.2, 1.2, 'MAIN HOUSE ROOF', 2, col='#ffffff', bold=True); d.text(3.2, 14.6, 'Garage roof', 1.8)
    d.dims([x0, -1.7, 0, 13.8, x1], y0 - 1.3, 'x'); d.dim(x0, x1, y0 - 2.4, 'x'); d.dims([y0, 0, 11.2, 18.0, y1], x1 + 1.4, 'y'); d.dim(y0, y1, x1 + 2.8, 'y')
    for i, (x, y) in enumerate(((x0 + 2, y0 + 1.6), (x1 - 2.3, y0 + 2.4), (15.0, 15.5), (-2.6, 14.5))): d.line([(x, y), (x + (0 if i > 1 else 0), y + (1.4 if i < 2 else 1.6))], 'C-DRAN', '#3b7ea1', .25); d.line([(x - .15, y + (.25 if i < 0 else 0) + (1.15 if i > 1 else .25)), (x, y + (1.4 if i > 1 else 0)), (x + .15, y + (1.15 if i > 1 else .25))], 'C-DRAN', '#3b7ea1', .25); d.text(x + .2, y + .6, 'fall', 1.3, col='#3b7ea1', al='l')
    return d
def roofplan():
    d = D('roof-plan'); e = .9; h = 6.5; ym = 5.6
    for s in H['solids']:
        if s['id'] in ('R-FRONT', 'R-GUEST', 'R-PATIO') or s['cat'] == 'shade': d.poly(Polygon(s['poly'], s['holes']), 'A-ROOF', '#e2e3e4' if s['cat'] == 'roof' else '#d3ab7c', INK, .2)
    d.poly(sbox(-e, -e, 13.8 + e, 11.2 + e), 'A-ROOF', '#cfd2d4', INK, .35)
    for i in range(1, 35): x = -e + i * .45; k = min(x + e, 14.7 - x, h); d.line([(x, -e), (x, -e + k)], 'A-ROOF', '#a7abaf', .07); d.line([(x, 12.1), (x, 12.1 - k)], 'A-ROOF', '#a7abaf', .07)
    for i in range(1, 29): y = -e + i * .45; k = min(y + e, 12.1 - y); d.line([(-e, y), (-e + k, y)], 'A-ROOF', '#a7abaf', .07); d.line([(14.7, y), (14.7 - k, y)], 'A-ROOF', '#a7abaf', .07)
    [d.line(q, 'A-ROOF', INK, .25) for q in ([(-e, -e), (-e + h, ym)], [(-e, 12.1), (-e + h, ym)], [(14.7, -e), (14.7 - h, ym)], [(14.7, 12.1), (14.7 - h, ym)], [(-e + h, ym), (14.7 - h, ym)])]
    l = H['lantern']; d.poly(sbox(l[0] - .55, l[1] - .55, l[2] + .55, l[3] + .55), 'A-ROOF', '#aeb2b6', INK, .3); d.line([(l[0], l[1]), (l[2], l[1]), (l[2], l[3]), (l[0], l[3]), (l[0], l[1])], 'A-ROOF', INK, .15, [4, 2]); d.text(6.8, 6.75, 'Roof lantern', 2, bold=True); d.text(6.8, 6.45, 'glazed four sides', 1.5)
    d.line([(0, 0), (13.8, 0), (13.8, 11.2), (0, 11.2), (0, 0)], 'A-WALL', ACC, .18, [5, 3])
    for x, y, t in ((9.3, 1.6, '3:12, solar-ready south slope'), (3.4, 10.6, '3:12'), (.8, 5.5, '3:12'), (12.9, 5.5, '3:12'), (3, 14.6, 'Low roof, 2% to internal drains'), (6.6, -1.4, 'Patio roof with skylight'), (-1.0, 9, '2%')): d.text(x, y, t, 1.7)
    d.dims([-e, 0, 13.8, 14.7], -5.2, 'x'); d.dims([-e, 0, 11.2, 12.1], 15.8, 'y'); return d
# ------------------------------------------------------------------ sheets
PW, PH = 594 * MM, 420 * MM; pages = []
def sheet(c, no, title, scale=''):
    c.setPageSize((PW, PH)); c.setStrokeColor(HexColor(INK)); c.setLineWidth(.35 * MM); c.line(14 * MM, 22 * MM, PW - 14 * MM, 22 * MM); c.setFillColor(HexColor(INK)); c.setFont('Helvetica-Bold', 12); c.drawString(14 * MM, 14 * MM, 'THE ONUH RESIDENCE'); c.setFont('Helvetica', 8); c.setFillColor(HexColor(GR)); c.drawString(14 * MM, 9.5 * MM, 'Winnipeg, Manitoba. Concept design. Not for construction, permit or pricing. All matters subject to review by qualified Manitoba professionals.')
    c.setFillColor(HexColor(INK)); c.setFont('Helvetica', 12); c.drawRightString(PW - 34 * MM, 14 * MM, title); c.setFont('Helvetica', 8); c.setFillColor(HexColor(GR)); c.drawRightString(PW - 34 * MM, 9.5 * MM, (scale + '    ' if scale else '') + f"Model {H['built']}"); c.setFillColor(HexColor(ACC)); c.setFont('Helvetica-Bold', 16); c.drawRightString(PW - 14 * MM, 11 * MM, no); pages.append((no, title))
def bar(c, x, y, sc):
    c.setFont('Helvetica', 7); [(c.setFillColor(HexColor(INK if i % 2 == 0 else '#ffffff')), c.setStrokeColor(HexColor(INK)), c.setLineWidth(.4), c.rect(x + i * 1000 / sc * MM, y, 1000 / sc * MM, 1.6 * MM, fill=1)) for i in range(5)]; c.setFillColor(HexColor(INK)); [c.drawCentredString(x + i * 1000 / sc * MM, y + 2.6 * MM, str(i)) for i in range(0, 6)]; c.drawString(x + 5.3 * 1000 / sc * MM, y, 'm')
def north(c, x, y): c.setStrokeColor(HexColor(INK)); c.setLineWidth(.8); c.circle(x, y, 7 * MM); pa = c.beginPath(); pa.moveTo(x, y + 7 * MM); pa.lineTo(x - 2.5 * MM, y - 4 * MM); pa.lineTo(x, y - 2 * MM); pa.close(); c.setFillColor(HexColor(INK)); c.drawPath(pa, fill=1); c.setFont('Helvetica-Bold', 9); c.drawCentredString(x, y + 8.5 * MM, 'N'); c.setFont('Helvetica', 6); c.drawCentredString(x, y - 10 * MM, 'provisional')
def para(c, x, y, w, items, fs=9, gap=1.35, head=None):
    if head: c.setFont('Helvetica-Bold', fs + 2); c.setFillColor(HexColor(ACC)); c.drawString(x, y, head); y -= fs * 1.9
    for it in items:
        b = it.startswith('*'); it = it.lstrip('*'); fn = 'Helvetica-Bold' if b else 'Helvetica'; c.setFont(fn, fs); c.setFillColor(HexColor(INK)); ln = ''
        for wd in it.split():
            if pdfmetrics.stringWidth(ln + ' ' + wd, fn, fs) > w: c.drawString(x, y, ln); y -= fs * gap; ln = wd
            else: ln = (ln + ' ' + wd).strip()
        c.drawString(x, y, ln); y -= fs * gap * (1.0 if b else 1.35)
    return y
def table(c, x, y, cols, rows, fs=7, rh=1.65):
    c.setFont('Helvetica-Bold', fs); c.setFillColor(HexColor(ACC)); xx = x
    for h, w in cols: c.drawString(xx, y, h); xx += w * MM
    y -= fs * .6; c.setStrokeColor(HexColor(INK)); c.setLineWidth(.5); c.line(x, y, xx, y); y -= fs * 1.3; c.setFillColor(HexColor(INK)); c.setFont('Helvetica', fs)
    for r in rows:
        xx = x
        for v, (h, w) in zip(r, cols): c.drawString(xx, y, str(v)); xx += w * MM
        c.setStrokeColor(HexColor(LG)); c.setLineWidth(.2); c.line(x, y - fs * .45, xx, y - fs * .45); y -= fs * rh
    return y
def build():
    import docs_text as T
    c = canvas.Canvas(OUT + '/Onuh-Residence-Drawing-Set.pdf', pagesize=(PW, PH)); c.setTitle('The Onuh Residence - concept drawing set'); c.setAuthor('The Onuh Residence')
    pl = {(lv, col): plan(lv, col) for lv in 'BGU' for col in (False, True)}; st, rf = site(), roofplan(); bb = (-3.4, -6.2, 16.6, 19.6)
    for (lv, col), d in pl.items(): d.svg(bb if lv == 'G' else (-3.4, -3.4, 16.6, 15.2)); d.dxf(75)
    st.dxf(150); rf.dxf(75); st.svg((-7, -16.5, 20, 32), 150)
    EL = {}; 
    for n, v, tt in (('elevation-south', ('y', 1), 'South elevation (garden)'), ('elevation-north', ('y', -1), 'North elevation (street)'), ('elevation-east', ('x', -1), 'East elevation'), ('elevation-west', ('x', 1), 'West elevation (fellowship entrance side)')):
        d, occ = elevation(n, v); us = 1 if v in (('y', 1), ('x', -1)) else -1; rg = [-5, 17] if v[0] == 'y' else [-6, 22]; lo, hi = sorted((us * rg[0], us * rg[1])); d.poly(sbox(lo, -3.0, hi, 0), 'A-GRND', '#ffffff', None); d.line([(lo, 0), (hi, 0)], 'A-GRND', INK, .5); fd = [w['rect'] for w in H['walls'] if w['level'] == 'B' and w['type'] == 'EXT-FDN']; i = 0 if v[0] == 'y' else 1; a, b = sorted((us * min(r[i] for r in fd), us * max(r[i + 2] for r in fd))); d.line([(a, 0), (a, -2.7), (b, -2.7), (b, 0)], 'A-GRND', GR, .13, [5, 3]); d.text((a + b) / 2, -2.45, 'basement below grade', 1.5, col=GR); levels(d, hi - .4); EL[n] = (d, tt); d.dxf(75)
    SA, SB = section('section-A', 'x', 6.0, -1), section('section-B', 'y', 2.9, 1); levels(SA, 21.5); levels(SB, 15.6); SA.dxf(75); SB.dxf(75)
    SC = section('section-C', 'x', 11.6, -1); levels(SC, 21.5); SC.dxf(75)
    for d_, b_ in ((rf, (-3.4, -5.8, 16.8, 19)), (SA, (-9, -3.7, 24, 10.2)), (SB, (-4, -3.7, 17.4, 10.2)), (SC, (-9, -3.7, 24, 10.2)), (EL['elevation-south'][0], (-5.5, -2.9, 18.6, 10.2)), (EL['elevation-north'][0], (-17.5, -2.9, 7, 10.2)), (EL['elevation-east'][0], (-6.5, -2.9, 23.6, 10.2)), (EL['elevation-west'][0], (-22.5, -2.9, 8, 10.2))): d_.svg(b_)
    json.dump({k: getattr(T, k) for k in dir(T) if k.isupper()}, open(ROOT + '/output/data/docs.json', 'w', encoding='utf8'), ensure_ascii=False)
    # cover
    sheet(c, 'A-00', 'Cover'); im = ROOT + '/output/renders/01-front-day.jpg'
    if os.path.exists(im): c.drawImage(ImageReader(im), 14 * MM, 130 * MM, 455 * MM, 256 * MM)
    c.setFillColor(HexColor(INK)); c.setFont('Helvetica', 40); c.drawString(14 * MM, 104 * MM, 'The Onuh Residence'); c.setFont('Helvetica', 14); c.setFillColor(HexColor(GR)); c.drawString(14 * MM, 93 * MM, 'A family home with a music and ministry level. Winnipeg, Manitoba.'); a = H['areas']
    table(c, 14 * MM, 78 * MM, [('Finished area', 45), ('m²', 22), ('sq ft', 22)], [(k, f'{v:.1f}', f'{v*FT:,.0f}') for k, v in a.items()] + [('Total, excluding garage', f"{H['total']:.1f}", f"{H['total']*FT:,.0f}")], 10); cover_y = 384
    toc_pos = (482 * MM, 384 * MM)
    c.setFont('Helvetica-Bold', 11); c.setFillColor(HexColor(ACC)); c.drawString(toc_pos[0], toc_pos[1], 'Sheets')
    TOC = ['A-01 Site plan', 'A-02 Basement plan', 'A-03 Ground-floor plan', 'A-04 Upper-floor plan', 'A-05 Roof plan', 'A-06 South and north elevations', 'A-07 East and west elevations', 'A-08 Section A, stair and lantern', 'A-09 Section B and C', 'A-10 Furnished basement', 'A-11 Furnished ground floor', 'A-12 Furnished upper floor', 'A-13 Sun and daylight', 'A-14 Schedules', 'A-15 Materials, envelope, acoustics', 'A-16 Concept options, assumptions, questions']; c.setFillColor(HexColor(INK)); c.setFont('Helvetica', 9.5); [c.drawString(toc_pos[0], toc_pos[1] - (i + 1) * 15 - 4, t) for i, t in enumerate(TOC)]; c.showPage()
    sheet(c, 'A-01', 'Conceptual site plan', '1:125 at A2'); st.pdf(c, 150 * MM, 158 * MM, 125) ; bar(c, 20 * MM, 28 * MM, 125); north(c, 30 * MM, 380 * MM); para(c, 380 * MM, 380 * MM, 190 * MM, T.SITE, 10, head='Site strategy'); c.showPage()
    for no, lv, t in (('A-02', 'B', 'Basement plan'), ('A-03', 'G', 'Ground-floor plan'), ('A-04', 'U', 'Upper-floor plan')):
        sheet(c, no, t, '1:75 at A2'); pl[(lv, False)].pdf(c, 100 * MM, (110 if lv == 'G' else 130) * MM, 75); bar(c, 20 * MM, 28 * MM, 75); north(c, 30 * MM, 380 * MM); y = para(c, 400 * MM, 384 * MM, 175 * MM, T.PLAN[lv], 9.5, head='Notes')
        rows = [(r['name'], f"{r['dims'][0]:.2f} x {r['dims'][1]:.2f}", f"{ftin(r['dims'][0])} x {ftin(r['dims'][1])}", f"{r['area']:.1f}", f"{r['area']*FT:.0f}") for r in H['rooms'] if r['level'] == lv]; table(c, 400 * MM, y - 14, [('Room', 52), ('m', 30), ('ft-in', 38), ('m²', 16), ('sq ft', 16)], rows, 7.5); c.showPage()
    sheet(c, 'A-05', 'Roof plan', '1:75 at A2'); rf.pdf(c, 110 * MM, 115 * MM, 75); north(c, 30 * MM, 380 * MM); para(c, 400 * MM, 384 * MM, 175 * MM, T.ROOF, 9.5, head='Roof'); bar(c, 20 * MM, 28 * MM, 75); c.showPage()
    for no, a, b, t in (('A-06', 'elevation-south', 'elevation-north', 'South and north elevations'), ('A-07', 'elevation-east', 'elevation-west', 'East and west elevations')):
        sheet(c, no, t, '1:75 at A2')
        for n, oy in ((a, 248), (b, 74)): d, tt = EL[n]; us = -1 if n in ('elevation-north', 'elevation-west') else 1; ox = {'elevation-south': 200, 'elevation-north': 390, 'elevation-east': 180, 'elevation-west': 400}[n]; d.pdf(c, ox * MM, oy * MM, 75); c.setFont('Helvetica-Bold', 11); c.setFillColor(HexColor(INK)); c.drawString(20 * MM, (oy + 130) * MM, tt)
        bar(c, 20 * MM, 28 * MM, 75); c.showPage()
    sheet(c, 'A-08', 'Section A: stair, lantern and garage', '1:60 at A2'); SA.pdf(c, 175 * MM, 110 * MM, 60); para(c, 20 * MM, 388 * MM, 330 * MM, T.SECA, 9.5, head='Section A, looking west'); c.showPage()
    sheet(c, 'A-09', 'Section B: garden rooms.  Section C: study, studio and prayer room', '1:75 at A2'); SB.pdf(c, 200 * MM, 262 * MM, 75); SC.pdf(c, 180 * MM, 80 * MM, 75); c.setFont('Helvetica-Bold', 11); c.setFillColor(HexColor(INK)); c.drawString(20 * MM, 392 * MM, 'Section B, looking north'); c.drawString(20 * MM, 212 * MM, 'Section C, looking west'); c.showPage()
    for no, lv, t in (('A-10', 'B', 'Furnished basement'), ('A-11', 'G', 'Furnished ground floor'), ('A-12', 'U', 'Furnished upper floor')): sheet(c, no, t, '1:66 at A2' if lv == 'G' else '1:60 at A2'); pl[(lv, True)].pdf(c, 180 * MM, (105 if lv == 'G' else 90) * MM, 60 if lv != 'G' else 66); north(c, 30 * MM, 380 * MM); c.showPage()
    # solar
    sheet(c, 'A-13', 'Sun and daylight, conceptual analysis'); cx, cy, R = 120 * MM, 265 * MM, 85 * MM; c.setStrokeColor(HexColor(LG)); c.setLineWidth(.4); [c.circle(cx, cy, R * (90 - a) / 90) for a in (0, 20, 40, 60, 80)]; [c.line(cx, cy, cx + R * math.sin(math.radians(a)), cy + R * math.cos(math.radians(a))) for a in range(0, 360, 30)]; c.setFont('Helvetica-Bold', 9); c.setFillColor(HexColor(INK)); [c.drawCentredString(cx + (R + 12) * math.sin(math.radians(a)), cy + (R + 12) * math.cos(math.radians(a)) - 3, t) for a, t in ((0, 'N'), (90, 'E'), (180, 'S'), (270, 'W'))]
    pt = lambda al, az: (cx + R * (90 - al) / 90 * math.sin(math.radians(az)), cy + R * (90 - al) / 90 * math.cos(math.radians(az)))
    for (m, dd), col, nm in (((6, 21), '#c8641e', '21 June'), ((3, 21), '#6b8f3c', '21 March'), ((12, 21), '#2f6fa3', '21 December')):
        q = [(h / 10, *sunpos(m, dd, h / 10)) for h in range(30, 220)]; q = [z for z in q if z[1] > 0]; c.setStrokeColor(HexColor(col)); c.setLineWidth(1.8); pa = c.beginPath(); pa.moveTo(*pt(*q[0][1:])); [pa.lineTo(*pt(*z[1:])) for z in q[1:]]; c.drawPath(pa); c.setFillColor(HexColor(col)); c.setFont('Helvetica', 7)
        for z in q:
            if abs(z[0] - round(z[0])) < .01 and int(z[0]) % 3 == 0: p = pt(*z[1:]); c.circle(*p, 1.8, stroke=0, fill=1); c.drawString(p[0] + 4, p[1] + 2, f'{int(z[0])}:00')
        mx = max(q, key=lambda z: z[1]); c.setFont('Helvetica-Bold', 8); p = pt(*mx[1:]); c.drawString(p[0] + 6, p[1] - 9, f'{nm}, noon altitude {mx[1]:.0f}°')
    k = R * .012; c.setFillColor(HexColor('#4a4641')); c.rect(cx - 6.9 * k, cy - 5.6 * k, 13.8 * k, 11.2 * k, stroke=0, fill=1); para(c, 20 * MM, 160 * MM, 215 * MM, T.SUN, 9.5, head='Reading the diagram')
    rows = [(o['id'], o.get('note', 'Dining doors'), o['sun']['facing'], *[f"{o['sun'][s]:.1f}" for s in ('dec21_open', 'mar21_open', 'jun21_open', 'dec21_neigh', 'jun21_neigh')]) for o in H['openings'] if 'sun' in o]; y = table(c, 255 * MM, 388 * MM, [('Window', 18), ('Location', 58), ('Faces', 14), ('Dec 21', 16), ('Mar 21', 16), ('Jun 21', 16), ('Dec, neighb.', 24), ('Jun, neighb.', 24)], rows, 7.2); c.setFont('Helvetica', 7); c.setFillColor(HexColor(GR)); c.drawString(255 * MM, y - 2, 'Hours of direct sun, averaged over the glass, clear sky, trees ignored. "neighb." adds two assumed 8.5 m neighbouring houses.')
    rows = [(RM[k]['name'], f"{H['glazing'][k]:.1f}", f"{H['glazing'][k]/RM[k]['area']*100:.0f}%", v['open'], v['neigh']) for k, v in H['adf'].items() if RM[k]['use'] != 'garage']; table(c, 455 * MM, 388 * MM, [('Room', 46), ('Glass m²', 18), ('of floor', 16), ('ADF %', 14), ('ADF, neighb. %', 24)], rows, 7.2); c.showPage()
    # schedules
    sheet(c, 'A-14', 'Schedules'); rd = lambda n: list(csv.reader(open(f'{ROOT}/output/schedules/{n}', encoding='utf-8-sig')))
    w = rd('windows.csv')[1:]; table(c, 14 * MM, 392 * MM, [('Window', 16), ('Lv', 8), ('Location', 56), ('W', 14), ('H', 14), ('Sill', 14), ('Lites', 12), ('Faces', 14), ('Privacy', 16)], [r[:9] for r in w], 7.5); d_ = rd('doors.csv')[1:]; table(c, 190 * MM, 392 * MM, [('Door', 16), ('Lv', 8), ('From', 48), ('To', 48), ('W', 12), ('H', 12), ('Type', 22), ('Note', 24)], [r[:8] for r in d_], 7.5)
    r_ = rd('rooms.csv')[1:]; table(c, 395 * MM, 392 * MM, [('Room', 50), ('Level', 26), ('m²', 14), ('sq ft', 14), ('W', 12), ('L', 12), ('Ceil', 12), ('Floor', 18)], [(r[2], r[1], r[3], r[4], *r[5:9]) for r in r_], 7.5); c.showPage()
    sheet(c, 'A-15', 'Materials, building envelope, acoustic strategy'); y = para(c, 14 * MM, 390 * MM, 180 * MM, T.MATERIALS, 12, head='Preliminary materials'); para(c, 205 * MM, 390 * MM, 180 * MM, T.ENVELOPE, 12, head='Envelope and services (concept recommendations)'); para(c, 396 * MM, 390 * MM, 180 * MM, T.ACOUSTIC, 12, head='Acoustic strategy'); c.showPage()
    sheet(c, 'A-16', 'Concept options, assumptions, open questions'); para(c, 14 * MM, 390 * MM, 180 * MM, T.CONCEPTS, 12, head='Concepts considered'); para(c, 205 * MM, 390 * MM, 180 * MM, T.ASSUME, 12, head='Assumptions to confirm'); para(c, 396 * MM, 390 * MM, 180 * MM, T.QUESTIONS, 12, head='Questions for the City and professionals'); c.showPage(); c.save(); print(len(pages), 'sheets')
if __name__ == '__main__': build()
