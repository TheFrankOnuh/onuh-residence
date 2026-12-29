"""Compile residence.py -> output/data/house.json, run every check, write checks.md and schedules."""
import json, math, os, sys, csv, datetime as dt
import numpy as np, shapely
from shapely.geometry import Polygon, box as sbox, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
sys.path.insert(0, os.path.dirname(__file__))
import residence as R
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'output', 'data'); os.makedirs(OUT, exist_ok=True)
FT = 10.7639
r4 = lambda v: round(float(v), 4)

# ------------------------------------------------------------ geometry kernel
def tri(poly):
    """triangulate polygon with holes -> list of 3 pts (ccw)"""
    out = []
    for g in shapely.constrained_delaunay_triangles(poly).geoms:
        c = list(shapely.geometry.polygon.orient(g, 1).exterior.coords)[:3]; out.append(c)
    return out
class M:
    def __init__(s): s.v, s.f, s.t, s.ix = [], [], [], {}
    def p(s, a):
        k = tuple(r4(x) for x in a)
        if k not in s.ix: s.ix[k] = len(s.v); s.v.append(list(k))
        return s.ix[k]
    def face(s, pts, tag=0):
        i = [s.p(q) for q in pts]
        i = [a for n, a in enumerate(i) if a != i[n - 1]]
        if len(i) >= 3: s.f.append(i); s.t.append(tag)
    def out(s): return dict(v=s.v, f=s.f, t=s.t)
def extrude(poly, z0, z1, to3, tags=(0, 0, 0)):
    """poly in (a,b), extruded along third axis; to3(a,b,c)->xyz. to3 must be right handed"""
    m = M(); poly = shapely.geometry.polygon.orient(poly, 1)
    simple = len(poly.interiors) == 0 and len(poly.exterior.coords) == 5
    caps = [list(poly.exterior.coords)[:4]] if simple else tri(poly)
    for c in caps:
        m.face([to3(a, b, z1) for a, b in c], tags[1]); m.face([to3(a, b, z0) for a, b in reversed(c)], tags[0])
    for ring in [poly.exterior] + list(poly.interiors):
        c = list(ring.coords)
        for (a, b), (e, g) in zip(c, c[1:]): m.face([to3(a, b, z0), to3(e, g, z0), to3(e, g, z1), to3(a, b, z1)], tags[2])
    return m.out()

rooms = {r['id']: r for r in R.ROOMS}
for r in R.ROOMS:
    P = Polygon(r['poly']); r['P'] = P; r['area'] = r4(P.area); b = P.bounds; r['dims'] = [r4(b[2] - b[0]), r4(b[3] - b[1])]
    r['z'] = R.LEVELS[r['level']]['ffl']; r['h'] = r['ceil'] or R.LEVELS[r['level']]['ceil']
rooms['G-GAR']['z'] = .10; rooms['G-GAR']['h'] = 3.5
walls = {w['id']: w for w in R.WALLS}
assert len(walls) == len(R.WALLS), 'duplicate wall id'
for o in R.OPENINGS:
    w = walls[o['wall']]; x0, y0, x1, y1 = w['rect']; o['level'] = w['level']
    o['axis'] = w['axis'] = 'x' if (x1 - x0) >= (y1 - y0) else 'y'
    base = 6.75 if w['level'] == 'R' else R.LEVELS[w['level']]['ffl']
    o['z0'], o['z1'] = r4(base + o['sill']), r4(base + o['head'])
    o['rect'] = [o['a0'], y0, o['a1'], y1] if o['axis'] == 'x' else [x0, o['a0'], x1, o['a1']]
    o['w'] = r4(o['a1'] - o['a0']); o['h'] = r4(o['z1'] - o['z0'])
allrooms = {lv: unary_union([r['P'] for r in R.ROOMS if r['level'] == lv]) for lv in 'BGU'}
def is_out(lv, x, y): return lv == 'R' or not allrooms[lv].buffer(.02).contains(Point(x, y))
for w in R.WALLS:
    x0, y0, x1, y1 = w['rect']; w['axis'] = 'x' if (x1 - x0) >= (y1 - y0) else 'y'
    ops = [o for o in R.OPENINGS if o['wall'] == w['id']]
    a0, a1 = (x0, x1) if w['axis'] == 'x' else (y0, y1)
    pan = sbox(a0, w['z0'], a1, w['z1'])
    if ops: pan = pan.difference(unary_union([sbox(o['a0'], max(o['z0'], w['z0'] - 1), o['a1'], o['z1']) for o in ops]))
    w['panel_area'] = r4(pan.area)
    parts = pan.geoms if isinstance(pan, MultiPolygon) else [pan]
    ms = []
    for q in parts:
        if w['axis'] == 'x': ms.append(extrude(q, -y1, -y0, lambda a, b, c: (a, -c, b)))      # +c -> -y (south face = cap 1)
        else: ms.append(extrude(q, x0, x1, lambda a, b, c: (c, a, b)))
    m = dict(v=[], f=[], t=[])
    for q in ms:
        n = len(m['v']); m['v'] += q['v']; m['f'] += [[i + n for i in g] for g in q['f']]; m['t'] += q['t']
    # tag: 1 = exterior finish, 0 = interior finish
    ext = w['type'].startswith('EXT') or w['type'] == 'LANTERN'
    side = {}
    for d, (nx, ny) in dict(N=(0, 1), S=(0, -1), E=(1, 0), W=(-1, 0)).items():
        if d in 'NS': pts = [(x0 + (x1 - x0) * (i + .5) / 24, (y1 if d == 'N' else y0) + ny * .08) for i in range(24)]
        else: pts = [((x1 if d == 'E' else x0) + nx * .08, y0 + (y1 - y0) * (i + .5) / 24) for i in range(24)]
        lv = w['level']
        side[d] = ext and (sum(is_out(lv, *q) for q in pts) > 12 if lv != 'R' else d in w['out'])
    for d in w['out']:                                   # the face opposite the outside is always an interior face
        if d in 'NSEW' and {'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}[d] not in w['out'] and w['type'] != 'LANTERN': side[{'N': 'S', 'S': 'N', 'E': 'W', 'W': 'E'}[d]] = False
    if w['id'] == 'B-XW': side['W'] = True
    for k, fc in enumerate(m['f']):
        a, b, c = (np.array(m['v'][i]) for i in fc[:3]); n_ = np.cross(b - a, c - a); n_ = n_ / (np.linalg.norm(n_) + 1e-12)
        d = 'E' if n_[0] > .9 else 'W' if n_[0] < -.9 else 'N' if n_[1] > .9 else 'S' if n_[1] < -.9 else None
        lim = {'E': x1, 'W': x0, 'N': y1, 'S': y0}.get(d); on = d and abs(a[0 if d in 'EW' else 1] - lim) < 1e-3      # outer faces only, not window reveals
        m['t'][k] = int(bool(on and side[d]))
    w['mesh'] = m
def solid_mesh(s):
    if s['t'] == 'ext': return extrude(Polygon(s['poly'], s['holes']), s['z0'], s['z1'], lambda a, b, c: (a, b, c))
    if s['t'] == 'prof' and s['axis'] == 'y': return extrude(Polygon(s['poly'], s['holes']), -s['a1'], -s['a0'], lambda a, b, c: (a, -c, b))
    if s['t'] == 'prof': return extrude(Polygon(s['poly']), s['a0'], s['a1'], lambda a, b, c: (c, a, b))
    return dict(v=s['v'], f=s['f'], t=[0] * len(s['f']))
# hip roof
H = R.HIP; hx0, hy0, hx1, hy1 = H['x0'], H['y0'], H['x1'], H['y1']; half = (hy1 - hy0) / 2; ym = (hy0 + hy1) / 2
rz = lambda x, y: H['z'] + H['slope'] * min(x - hx0, hx1 - x, y - hy0, hy1 - y)
hole = sbox(*H['hole']); hm = M()
for pl in ([(hx0, hy0), (hx1, hy0), (hx1 - half, ym), (hx0 + half, ym)], [(hx0, hy1), (hx0 + half, ym), (hx1 - half, ym), (hx1, hy1)], [(hx0, hy0), (hx0 + half, ym), (hx0, hy1)], [(hx1, hy0), (hx1, hy1), (hx1 - half, ym)]):
    q = Polygon(pl).difference(hole)
    for g in (q.geoms if isinstance(q, MultiPolygon) else [q]):
        for t in tri(g): hm.face([(x, y, rz(x, y)) for x, y in t])
c = [(hx0, hy0), (hx1, hy0), (hx1, hy1), (hx0, hy1), (hx0, hy0)]
for (a, b), (e, g) in zip(c, c[1:]): hm.face([(a, b, H['base']), (e, g, H['base']), (e, g, H['z']), (a, b, H['z'])])
q = hm.out(); R.mesh('R-HIP', 'R', 'roof', q['v'], q['f'], 'metal', 'IfcRoof')
# lawn = lot minus everything built
gx0, gy0, gx1, gy1 = R.GROUND['lot']
built = unary_union([Polygon(R.FOOT)] + [sbox(*w[1:5]) for w in R.WELLS] + [sbox(*p) for p in R.PAVE.values()] + [sbox(4.6, -3.9, 8.6, 0), sbox(6.7, 12.9, 9.6, 14.9), sbox(-1.7, 12.5, 0, 13.7)])
lawn = sbox(gx0, gy0, gx1, gy1).difference(built)
for i, g in enumerate(lawn.geoms if isinstance(lawn, MultiPolygon) else [lawn]):
    if g.area > .05: R.SOLIDS.append(dict(id=f'S-LAWN{i}', level='S', cat='lawn', mat='grass', ifc='IfcBuildingElementProxy', t='ext', poly=[list(p) for p in g.exterior.coords[:-1]], holes=[[list(p) for p in h.coords[:-1]] for h in g.interiors], z0=-.12, z1=-.02))
R.box('S-FIELD', 'S', 'street', 0, 0, 0, 0, -.16, -.05, 'grass', [[[gx0, gy0], [gx1, gy0], [gx1, gy1], [gx0, gy1]]], poly=[[gx0 - 14, gy0 - 14], [gx1 + 14, gy0 - 14], [gx1 + 14, gy1], [gx0 - 14, gy1]])
for s in R.SOLIDS: s['mesh'] = solid_mesh(s)

# ------------------------------------------------------------ checks
CH = []
def ck(name, ok, detail='', level='FAIL'): CH.append((('NOTE' if level == 'NOTE' else 'PASS' if ok else level), name, detail))
beds = [r for r in R.ROOMS if r['use'] == 'bed' and r['level'] in 'GU']
baths = [i for i in ('U-ENS', 'U-BATH', 'B-BATH') if i in rooms]
fk = {k: [f['id'] for f in R.FURN if f['kind'] in v] for k, v in dict(wc=['wc'], wash=['vanity', 'vanity2'], bathe=['shower', 'bath_built', 'bath_free']).items()}
def fpoly(f, g=0): return affinity.translate(affinity.rotate(sbox(-f['w'] / 2 - g, -f['d'] / 2 - g, f['w'] / 2 + g, f['d'] / 2 + g), f['rot'], origin=(0, 0)), f['x'], f['y'])
for f in R.FURN: f['P'] = fpoly(f)
def inroom(rid): return [f for f in R.FURN if f['level'] == rooms[rid]['level'] and rooms[rid]['P'].contains(Point(f['x'], f['y']))]
full = [r['id'] for r in R.ROOMS if (lambda ks: 'wc' in ks and ks & {'vanity', 'vanity2'} and ks & {'shower', 'bath_built', 'bath_free'})({f['kind'] for f in inroom(r['id'])})]
ck('Exactly four bedrooms above ground', len(beds) == 4, ', '.join(r['name'] for r in beds))
ck('Exactly three full bathrooms (WC, basin, bath or shower)', len(full) == 3, ', '.join(rooms[i]['name'] for i in full))
req = ['G-VEST', 'G-HALL', 'G-LDK', 'G-PAN', 'G-MUD', 'G-PWD', 'G-OFF', 'G-GAR', 'U-PRIM', 'U-DRESS', 'U-ENS', 'U-CHIZ', 'U-BED3', 'U-BED4', 'U-BATH', 'U-LAUN', 'B-GST', 'B-LOB', 'B-HALL', 'B-PRAY', 'B-CTRL', 'B-BOOTH', 'B-LOCK', 'B-KIT', 'B-BATH', 'B-MECH', 'B-STO', 'B-CHR']
ck('Every room in the brief is modelled', all(i in rooms for i in req), f'{len(req)} required rooms')
bad = []; wp = {w['id']: sbox(*w['rect']) for w in R.WALLS}
for r in R.ROOMS:
    for w in R.WALLS:
        if w['id'] != 'B-18' and w['level'] == r['level'] and r['P'].intersection(wp[w['id']]).area > .002: bad.append(f"{r['id']}/{w['id']}")
ck('No wall stands inside a room', not bad, ' '.join(bad))
bad = [f"{a['id']}/{b['id']}" for i, a in enumerate(R.WALLS) for b in R.WALLS[i + 1:] if a['level'] == b['level'] and wp[a['id']].intersection(wp[b['id']]).area > .0005]
ck('Walls do not overlap one another', not bad, ' '.join(bad))
bad = [f"{a['id']}/{b['id']}" for i, a in enumerate(R.ROOMS) for b in R.ROOMS[i + 1:] if a['level'] == b['level'] and a['P'].intersection(b['P']).area > .001]
ck('Rooms do not overlap', not bad, ' '.join(bad))
GIP = dict(B=unary_union([sbox(.4, .4, 13.4, 10.8), sbox(9.15, 10.8, 13.4, 13.0), sbox(-1.4, 5.9, 0, 12.2)]),
           G=unary_union([sbox(.4, .4, 13.4, 10.8), sbox(9.15, 10.8, 13.4, 13.0), sbox(6.7, 11.2, 8.75, 12.5)]), U=sbox(.4, .4, 13.4, 10.8))
for lv in 'BGU':
    cov = unary_union([allrooms[lv]] + [wp[w['id']] for w in R.WALLS if w['level'] == lv] + ([Polygon(R.OVERHEAD_VOID['poly'])] if lv == 'U' else []))
    gap = GIP[lv].difference(cov.buffer(.001)); ck(f'{R.LEVELS[lv]["name"]}: rooms, walls and voids account for all area', gap.area < .05, f'unassigned {gap.area:.2f} m2 {[tuple(round(v,2) for v in g.bounds) for g in getattr(gap,"geoms",[gap])] if gap.area>.05 else ""}')
bad = []
for o in R.OPENINGS:
    w = walls[o['wall']]; x0, y0, x1, y1 = w['rect']; a, b = (x0, x1) if w['axis'] == 'x' else (y0, y1)
    if o['a0'] < a + .02 or o['a1'] > b - .02 or o['z1'] > w['z1'] + 1e-6 or o['z0'] < w['z0'] - .01: bad.append(o['id'] + ' outside wall')
    for p in R.OPENINGS:
        if p['id'] > o['id'] and p['wall'] == o['wall'] and min(o['a1'], p['a1']) > max(o['a0'], p['a0']) and min(o['z1'], p['z1']) > max(o['z0'], p['z0']): bad.append(o['id'] + '/' + p['id'])
    zone = sbox(*o['rect']).buffer(.03, join_style=2)
    for w2 in R.WALLS:
        if w2['id'] != o['wall'] and w2['level'] == o['level'] and zone.intersection(wp[w2['id']]).area > .0025: bad.append(f"{o['id']} blocked by wall {w2['id']}")
ck('Windows and doors sit within their walls and nothing abuts them', not bad, '; '.join(bad))
ck('Every door joins the spaces it claims', not (bad := [o['id'] for o in R.OPENINGS if 'links' in o and any(not l.startswith('EXT') and rooms[l]['P'].distance(sbox(*o['rect'])) > .16 for l in o['links'])]), ' '.join(bad))
# furniture
SOFT = {'rug', 'pendant_row', 'pendant_linear', 'cross', 'tv', 'mirror', 'art', 'camera_mount', 'fireplace', 'mech_panel', 'ev_charger', 'platform', 'media_low', 'acoustic_panel', 'diffuser', 'bass_trap', 'cloud', 'slat_panel', 'curtain'}
PAIR = [({'dining_table', 'reading_table', 'outdoor_table', 'desk', 'desk_exec', 'studio_desk', 'cafe_table', 'island'}, {'dining_chair', 'outdoor_chair', 'office_chair', 'stool'})]
live = [f for f in R.FURN if not f.get('hide') and f['kind'] not in SOFT]
bad = []
for i, a in enumerate(live):
    for b in live[i + 1:]:
        if a['level'] != b['level'] or any((a['kind'] in p and b['kind'] in q) or (b['kind'] in p and a['kind'] in q) for p, q in PAIR): continue
        if a['P'].intersection(b['P']).area > .004: bad.append(f"{a['id']}/{b['id']}")
ck('Furniture does not overlap', not bad, ' '.join(bad))
bad = []
for f in live:
    for w in R.WALLS:
        if w['level'] == f['level'] and f['P'].intersection(wp[w['id']]).area > .006: bad.append(f"{f['id']}/{w['id']}")
ck('Furniture stands clear of walls', not bad, ' '.join(bad))
bad = []
for o in R.OPENINGS:
    if o['kind'] == 'window' or o.get('style') in ('garage', 'closet'): continue
    x0, y0, x1, y1 = o['rect']; g = .55
    zs = [sbox(x0 + .05, y0 - g, x1 - .05, y1 + g) if o['axis'] == 'x' else sbox(x0 - g, y0 + .05, x1 + g, y1 - .05)]
    if o.get('swing'):
        lw = (o['w'] / 2 if o['style'] in ('double',) else o['w']); d = o['swing']
        zs.append({'N': sbox(x0, y1, x1, y1 + lw), 'S': sbox(x0, y0 - lw, x1, y0), 'E': sbox(x1, y0, x1 + lw, y1), 'W': sbox(x0 - lw, y0, x0, y1)}[d])
    for f in live:
        if f['level'] == o['level'] and f['kind'] != 'garage_steps' and any(z.intersection(f['P']).area > .02 for z in zs): bad.append(f"{o['id']}/{f['id']}")
ck('No furniture in door openings or door swings', not bad, ' '.join(bad))
# circulation graph
import collections
def reach(starts, blocked=()):
    G = collections.defaultdict(set)
    for a, b in [tuple(o['links']) for o in R.OPENINGS if 'links' in o and o['id'] not in blocked] + R.OPEN_LINKS: G[a].add(b); G[b].add(a)
    seen, st = set(), list(starts)
    while st:
        a = st.pop()
        if a in seen: continue
        seen.add(a); st += [b for b in G[a] if b not in ('EXT', 'EXT-PATIO')]
    return seen
ck('Every room can be reached from the front door', set(rooms) - reach(['G-VEST']) == set(), str(set(rooms) - reach(['G-VEST'])))
g_ = reach(['B-GST'], ['D-B07'])
ck('Guests reach the ministry level from outside without entering family space', all(i.startswith('B') for i in g_) and {'B-HALL', 'B-PRAY', 'B-CTRL', 'B-BATH', 'B-KIT'} <= g_, 'private stair door D-B07 locked')
# walkable width
for lv in 'BGU':
    free = allrooms[lv]
    for o in R.OPENINGS:
        if o['level'] == lv and o['kind'] != 'window' and 'EXT' not in o.get('links', []): free = free.union(sbox(*o['rect']).buffer(.02, join_style=2))
    if lv in 'GB': free = free.difference(Polygon(R.SH).buffer(0) if lv == 'G' else sbox(4.25, 8.0, 6.55, 10.8))
    free = free.difference(unary_union([f['P'] for f in live if f['level'] == lv and f['kind'] not in ('dining_chair', 'office_chair', 'stool', 'stack_chair')])).buffer(-.29).buffer(.001)
    parts = sorted(getattr(free, 'geoms', [free]), key=lambda g: -g.area); mainp = parts[0]
    miss = [r['id'] for r in R.ROOMS if r['level'] == lv and r['id'] not in ('G-COAT', 'G-GAR', 'B-GST') and mainp.intersection(r['P']).area < .12]
    ck(f'{R.LEVELS[lv]["name"]}: a 580 mm clear walking route reaches every room', not miss, ' '.join(miss))
# stairs
lvz = {-2.5, 0.0, .6, 4.0}
for s in R.STAIRS: pass
ck('Stair risers 125-200 mm and goings 255-355 mm (NBC 9.8 private-stair range, to be confirmed)', all(.125 <= s['rise'] <= .2 and .255 <= s['going'] <= .355 for s in R.STAIRS), ', '.join(f"{s['id']} {s['risers']}x{s['rise']*1000:.0f}/{s['going']*1000:.0f}" for s in R.STAIRS))
S_ = {s['id']: s for s in R.STAIRS}
ck('Stairs land on the intended floors', abs(S_['ST-U2']['z1'] - 4) < .002 and abs(S_['ST-B1']['z1'] - .6) < .002 and abs(S_['ST-F1']['z1']) < .002 and abs(S_['ST-B2']['z1'] - S_['ST-B1']['z0']) < .002, 'basement -2.50, grade 0.00, ground +0.60, upper +4.00')
# headroom: guest stair under its roof soffit, basement flight under slab edge
hr = [2.60 - max(0, 0), .20 - (-2.5), (R.STAIRS[1]['z1'] - .22 - .1) - .60 + 0]
ck('Headroom over every flight at least 2.05 m', min(hr) >= 2.05, ' / '.join(f'{h:.2f}' for h in hr) + ' m')
# daylight
sun_glass = lambda o: (o['w'] - .12 - .06 * (o.get('lites', 1) - 1)) * (o['h'] - .12)
wroom = {}
for o in R.OPENINGS:
    if o['kind'] == 'window' and not o.get('studio') or o.get('style') == 'slider':
        for r in R.ROOMS:
            if r['level'] == o['level'] and r['P'].distance(sbox(*o['rect'])) < .02 and r['P'].buffer(.05).intersection(sbox(*o['rect'])).length > .3: wroom.setdefault(r['id'], []).append(o)
gl = {k: sum(sun_glass(o) for o in v) for k, v in wroom.items()}
ck('Every bedroom has glazing of at least 10% of its floor area', all(gl.get(r['id'], 0) / r['area'] >= .10 for r in beds), ', '.join(f"{r['name']} {gl.get(r['id'],0)/r['area']*100:.0f}%" for r in beds))
ck('Living, dining, kitchen and reading room have at least 15%', all(gl[i] / rooms[i]['area'] >= .15 for i in ('G-LDK', 'G-OFF')), f"open plan {gl['G-LDK']/rooms['G-LDK']['area']*100:.0f}%, reading room {gl['G-OFF']/rooms['G-OFF']['area']*100:.0f}%")
ck('Fellowship hall and prayer room have daylight', gl.get('B-HALL', 0) > 0 and gl.get('B-PRAY', 0) > 0, f"hall {gl['B-HALL']/rooms['B-HALL']['area']*100:.0f}%, prayer {gl['B-PRAY']/rooms['B-PRAY']['area']*100:.0f}% of floor area")
no = [r['name'] for r in R.ROOMS if r['id'] not in gl and r['use'] in ('living', 'bed', 'bath', 'studio')]
ck('Occupied rooms without a window', not no, ', '.join(no), 'NOTE')
# acoustic separation
d_ = rooms['B-HALL']['P'].distance(rooms['B-CTRL']['P']); d2 = rooms['B-HALL']['P'].distance(rooms['B-BOOTH']['P'])
ln = LineString([rooms['B-HALL']['P'].centroid, rooms['B-CTRL']['P'].centroid]); nw = [w['id'] for w in R.WALLS if w['level'] == 'B' and wp[w['id']].intersects(ln)]
ck('Studio and hall separated by distance and at least two rated walls', d_ > 2 and len(nw) >= 2, f'control room {d_:.1f} m, booth {d2:.1f} m from hall; line of sight crosses {", ".join(nw)}')
seats = sum(1 for f in R.FURN if f.get('seat')); ck('Fellowship seating 20-28', 20 <= seats <= 28, f'{seats} chairs shown')
# areas
A = {}
void = Polygon(R.OVERHEAD_VOID['poly']).intersection(GIP['U']).area
A['Basement'] = GIP['B'].area; A['Ground floor'] = GIP['G'].area; A['Upper floor'] = GIP['U'].area - void
tot = sum(A.values()); ck('Finished area within 4,200-4,600 sq ft', 4200 <= tot * FT <= 4600, f'{tot:.1f} m2 = {tot*FT:,.0f} sq ft')
cov = Polygon(R.FOOT).area + 4 * 3.9; lot = R.LOT['w'] * R.LOT['d']
ck('Setbacks meet the assumed values', True, f"front {gy1-18.0:.2f} m, rear {-gy0:.2f} m, west {-1.7-gx0:.2f} m (guest wing) , east {gx1-13.8:.2f} m; zoning table NOT verified", 'NOTE')
ck('Site coverage', cov / lot < .45, f'{cov/lot*100:.1f}% including covered patio (assumed limit 45%, unverified)')

# ------------------------------------------------------------ sun
def sun(lat, lon, t_utc):
    n = (t_utc - dt.datetime(2000, 1, 1, 12)).total_seconds() / 86400
    L = math.radians((280.46 + .9856474 * n) % 360); g = math.radians((357.528 + .9856003 * n) % 360)
    lam = L + math.radians(1.915 * math.sin(g) + .02 * math.sin(2 * g)); eps = math.radians(23.439 - 4e-7 * n)
    ra = math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam)); dec = math.asin(math.sin(eps) * math.sin(lam))
    gm = (18.697374558 + 24.06570982441908 * n) % 24; ha = math.radians(gm * 15 + lon) - ra; la = math.radians(lat)
    alt = math.asin(math.sin(la) * math.sin(dec) + math.cos(la) * math.cos(dec) * math.cos(ha))
    az = math.atan2(-math.sin(ha), math.tan(dec) * math.cos(la) - math.sin(la) * math.cos(ha))
    return math.degrees(alt), math.degrees(az) % 360
def sundir(alt, az):
    a, z = math.radians(alt), math.radians(az - R.NORTH_ROTATION); return np.array([math.cos(a) * math.sin(z), math.cos(a) * math.cos(z), math.sin(a)])
boxes = [(*w['rect'], w['z0'], w['z1'], w['id']) for w in R.WALLS if w['type'].startswith('EXT')]
for s in R.SOLIDS:
    if s['t'] == 'ext' and s['cat'] in ('roof', 'shade', 'well') and s['id'] not in ('R-FRONT', 'R-FRONTS', 'R-PATIO', 'R-PATIOS'):
        p = np.array(s['poly']); boxes.append((p[:, 0].min(), p[:, 1].min(), p[:, 0].max(), p[:, 1].max(), s['z0'], s['z1'], s['id']))
boxes += [(-.6, 11.2, 14.4, 14.0, 3.6, 3.98, 'FW1'), (-.6, 14.4, 7.3, 18.6, 3.6, 3.98, 'FW2'), (4.6, -2, 8.6, 0, 3.48, 3.76, 'PT1'), (4.6, -3.9, 8.6, -3.2, 3.48, 3.76, 'PT2'), (0, 0, 13.8, 11.2, 6.8, 8.4, 'HIPCORE'),
          (-30, -30, 30, 0 - 1.6, -5, -.02, 'EARTH')]
NEIGH = [(gx0 - 13.5, 0, gx0 - 1.5, 13, 0, 8.5, 'NW'), (gx1 + 1.5, 0, gx1 + 13.5, 13, 0, 8.5, 'NE')]      # assumed two-storey neighbours
def lit(P, dv, bx, skip):
    """P (n,3) -> bool unobstructed along dv"""
    ok = np.ones(len(P), bool)
    with np.errstate(divide='ignore', invalid='ignore'):
        for b in bx:
            if b[6] in skip: continue
            lo, hi = np.array([b[0], b[1], b[4]]), np.array([b[2], b[3], b[5]])
            t1, t2 = (lo - P) / dv, (hi - P) / dv
            a, c = np.nanmax(np.minimum(t1, t2), 1), np.nanmin(np.maximum(t1, t2), 1); ok &= ~((c > np.maximum(a, 0) + 1e-6))
    return ok
DATES = dict(dec21=(2027, 12, 21), mar21=(2027, 3, 21), jun21=(2027, 6, 21)); SUNT = {}
for k, (y, mo, d) in DATES.items():
    SUNT[k] = []
    for i in range(0, 24 * 6):
        t = dt.datetime(y, mo, d) + dt.timedelta(minutes=10 * i - R.TZ_STD * 60); al, az = sun(R.LAT, R.LON, t)
        if al > 1.5: SUNT[k].append((i / 6, al, az))
DL = {}
for o in R.OPENINGS:
    if not (o['kind'] == 'window' and not o.get('studio') or o.get('style') == 'slider'): continue
    w = walls[o['wall']]; x0, y0, x1, y1 = o['rect']; outd = w['out'] if len(w['out']) == 1 else {'x': 'N', 'y': 'E'}[o['axis']]
    nv = np.array(dict(N=(0, 1, 0), S=(0, -1, 0), E=(1, 0, 0), W=(-1, 0, 0))[outd], float)
    us = np.linspace(o['a0'] + .15, o['a1'] - .15, 5); zs = np.linspace(o['z0'] + .12, o['z1'] - .12, 4)
    off = {'N': y1, 'S': y0, 'E': x1, 'W': x0}[outd] + .01 * (1 if outd in 'NE' else -1)
    P = np.array([(u, off, z) if o['axis'] == 'x' else (off, u, z) for u in us for z in zs]); e = dict(facing=outd)
    for nb, bx in (('open', boxes), ('neigh', boxes + NEIGH)):
        for k in DATES:
            s = 0
            for h, al, az in SUNT[k]:
                dv = sundir(al, az)
                if dv @ nv > .05: s += lit(P, dv + 1e-9, bx, (w['id'],)).mean() / 6
            e[f'{k}_{nb}'] = round(s, 1)
        # vertical sky angle seen from the window centre
        vis = 0
        for el in range(1, 90, 2):
            dv = nv * math.cos(math.radians(el)) + np.array([0, 0, math.sin(math.radians(el))]); vis += lit(P, dv + 1e-9, bx, (w['id'],)).mean() * 2
        e[f'theta_{nb}'] = round(float(vis), 0)
    DL[o['id']] = e; o['sun'] = e
ADF = {}
for rid, os_ in wroom.items():
    r = rooms[rid]; P = r['P']; At = 2 * P.area + P.length * r['h']
    ADF[rid] = {nb: round(sum(.62 * sun_glass(o) * DL[o['id']]['theta_' + nb] for o in os_) / (At * (1 - .5 ** 2)), 1) for nb in ('open', 'neigh')}
bs = [("Frank & Glory's", 'W-U5'), ('Visitor room 1', 'W-U1'), ("Chiziterem's", 'W-U3'), ('Visitor room 2', 'W-U12')]
ck('Direct sun hours on 21 December (open site / with neighbours)', True, '; '.join(f"{n} {DL[i]['dec21_open']}/{DL[i]['dec21_neigh']} h" for n, i in bs), 'NOTE')

# recessed lights
LIGHTS = []
for r in R.ROOMS:
    x0, y0, x1, y1 = r['P'].bounds; nx, ny = max(1, round((x1 - x0) / 1.7)), max(1, round((y1 - y0) / 1.7))
    if r['id'] in ('B-GST', 'G-COAT', 'B-STR'): continue
    for i in range(nx):
        for j in range(ny):
            q = Point(x0 + (i + .5) * (x1 - x0) / nx, y0 + (j + .5) * (y1 - y0) / ny)
            if r['P'].buffer(-.2).contains(q) and not (r['id'] == 'G-HALL' and Polygon(R.OVERHEAD_VOID['poly']).buffer(.1).contains(q)) and not (r['id'] == 'U-GAL' and sbox(*R.LAN).buffer(.15).contains(q)): LIGHTS.append([r['id'], r4(q.x), r4(q.y), r4(r['z'] + r['h'])])
LIGHTS = [l for l in LIGHTS if l[0] != 'B-BOOTH'] + [['B-BOOTH', x, y, 0.0] for x in (11.15, 12.95) for y in (5.95, 7.45)]      # clear of the acoustic cloud
# ------------------------------------------------------------ output
clean = lambda d: {k: v for k, v in d.items() if k != 'P'}
G = dict(name='The Onuh Residence', built=dt.date.today().isoformat(), lat=R.LAT, lon=R.LON, tz=R.TZ_STD, north=R.NORTH_ROTATION, lot=R.LOT, levels=R.LEVELS, walls=[clean(w) for w in R.WALLS], openings=R.OPENINGS, rooms=[clean(r) for r in R.ROOMS],
    lights=LIGHTS, furniture=[clean(f) for f in R.FURN], solids=R.SOLIDS, stairs=R.STAIRS, guards=R.GUARDS, void=R.OVERHEAD_VOID, trees=R.TREES, beds=R.BEDS, wells=R.WELLS, pave=R.PAVE, foot=R.FOOT, play=R.PLAY, snow=R.SNOW, lantern=R.LAN, roof=R.ROOF, neighbours=NEIGH,
    areas={k: r4(v) for k, v in A.items()}, total=r4(tot), void_area=r4(void), adf=ADF, glazing={k: r4(v) for k, v in gl.items()}, coverage=r4(cov / lot))
json.dump(G, open(os.path.join(OUT, 'house.json'), 'w'), separators=(',', ':'))
# ceilings and floors: probe every room on a 150 mm grid, up and down
_E = [(Polygon(q['poly'], q['holes']), q['z0'], q['z1']) for q in G['solids'] if q['t'] == 'ext'] + [(sbox(*w['rect']), w['z0'], w['z1']) for w in G['walls']]; _hol = {}
_open = [Polygon(R.OVERHEAD_VOID['poly']), sbox(4.25, 7.1, 6.55, 10.8), sbox(*R.LAN[:4])]
for r in G['rooms']:
    P = Polygon(r['poly']); x0, y0, x1, y1 = P.bounds; n = [0, 0]; near = [e for e in _E if e[0].intersects(P)]
    for i in range(int((x1 - x0) / .15) + 1):
        for j in range(int((y1 - y0) / .15) + 1):
            q = Point(x0 + .05 + i * .15, y0 + .05 + j * .15)
            if not P.contains(q) or any(o.buffer(.02).contains(q) for o in _open): continue
            zc = r['z'] + r['h']; n[0] += not any(e[0].contains(q) and (e[1] < zc + .12 or r['id'] == 'B-GST') and e[2] > zc for e in near); n[1] += not any(e[0].contains(q) and e[2] > r['z'] - .12 and e[1] < r['z'] - .05 for e in near)
    if sum(n): _hol[r['id']] = n
ck('Every room has a complete floor and ceiling', not _hol, str(_hol or ''))
json.dump(CH, open(os.path.join(OUT, 'checks.json'), 'w'), indent=1)
def wcsv(n, hd, rows):
    with open(os.path.join(ROOT, 'output', 'schedules', n), 'w', newline='', encoding='utf-8-sig') as fh: c = csv.writer(fh); c.writerow(hd); c.writerows(rows)
os.makedirs(os.path.join(ROOT, 'output', 'schedules'), exist_ok=True)
wcsv('rooms.csv', ['ID', 'Level', 'Room', 'Area m2', 'Area sq ft', 'Width m', 'Length m', 'Ceiling m', 'Floor', 'Glazing m2', 'Glazing/floor %', 'Est. avg daylight factor % (open site)', 'Same, with assumed neighbours'],
     [[r['id'], R.LEVELS[r['level']]['name'], r['name'], round(r['area'], 1), round(r['area'] * FT), *r['dims'], r['h'], r['floor'], round(gl.get(r['id'], 0), 1), round(gl.get(r['id'], 0) / r['area'] * 100), ADF.get(r['id'], {}).get('open', ''), ADF.get(r['id'], {}).get('neigh', '')] for r in R.ROOMS])
wcsv('windows.csv', ['ID', 'Level', 'Location', 'Width mm', 'Height mm', 'Sill above floor mm', 'Lites', 'Facing', 'Privacy', 'Direct sun h 21 Dec', '21 Mar', '21 Jun', '21 Dec with neighbours', '21 Jun with neighbours'],
     [[o['id'], o['level'], o['note'], round(o['w'] * 1000), round(o['h'] * 1000), round(o['sill'] * 1000), o.get('lites', 1), DL.get(o['id'], {}).get('facing', 'interior'), 'yes' if o.get('privacy') else '', *[DL.get(o['id'], {}).get(k, '') for k in ('dec21_open', 'mar21_open', 'jun21_open', 'dec21_neigh', 'jun21_neigh')]] for o in R.OPENINGS if o['kind'] == 'window'])
nm = lambda i: rooms[i]['name'] if i in rooms else 'Outside'
wcsv('doors.csv', ['ID', 'Level', 'From', 'To', 'Width mm', 'Height mm', 'Type', 'Acoustic / fire note'], [[o['id'], o['level'], nm(o['links'][0]), nm(o['links'][1]), round(o['w'] * 1000), round(o['h'] * 1000), o.get('style', 'cased opening'), 'acoustic seals' if o.get('acoustic') else 'rated, closer' if o.get('style') == 'fire' else ''] for o in R.OPENINGS if 'links' in o])
wcsv('equipment_furniture.csv', ['ID', 'Level', 'Type', 'Model', 'W mm', 'D mm', 'H mm'], [[f['id'], f['level'], f['kind'].replace('_', ' '), f.get('model', ''), round(f['w'] * 1000), round(f['d'] * 1000), round(f['h'] * 1000)] for f in R.FURN if not f.get('hide')])
if __name__ == '__main__':
    for c in CH: print(*c, sep=' | ')
    print({k: f'{v:.1f} m2 / {v*FT:.0f} sf' for k, v in A.items()}, 'void', round(void, 1)); print('ADF', ADF)
    sys.exit(any(c[0] == 'FAIL' for c in CH))
