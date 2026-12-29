# furniture library.  every function draws into Part p in local coords, front = -y, origin centre/floor
KIND = {}
def K(*n):
    def d(fn):
        for i in n: KIND[i] = fn
        return fn
    return d
_mc = {}
def place_model(q, f, M, c):
    name, kw = q; pth = f'{ROOT}/assets/models/{name}/{name}.blend'
    if name not in _mc:
        with bpy.data.libraries.load(pth) as (a, b): b.objects = [o for o in a.objects if 'LOD' not in o and 'Sphere' not in o]
        t = bpy.data.collections.new('t'); sc.collection.children.link(t); obs = [o for o in b.objects if o]; [t.objects.link(o) for o in obs]; bpy.context.view_layer.update()
        _mc[name] = [(o.data, o.matrix_world.copy()) for o in obs if o.type == 'MESH' and not any(k in o.name for k in kw.get('skip', ('pebbles', 'dirt') if GLB else ()))]
        bpy.data.collections.remove(t)
        if GLB:
            for me, _ in _mc[name]:
                for m in me.materials:
                    for n in (m.node_tree.nodes if m and m.node_tree else []):
                        if n.type == 'TEX_IMAGE' and n.image and n.image.size[0] > 512 and not n.image.get('sm'): n.image.scale(512, 512); n.image['sm'] = 1
    T = M @ Matrix.Translation((kw.get('dx', 0), kw.get('dy', 0), kw.get('dz', 0))) @ Matrix.Rotation(math.radians(kw.get('rot', 0)), 4, 'Z') @ Matrix.Scale(kw.get('s', 1), 4)
    for i, (me, mw) in enumerate(_mc[name]):
        o = bpy.data.objects.new(f"Item {f['id']} {name} {i}", me); coll(c).objects.link(o); o.matrix_world = T @ mw; o['id'] = f['id']; o['cat'] = 'furniture'; o['lv'] = f['level']; o['kind'] = f['kind']
def fronts(p, x0, x1, z0, z1, y, n, m, rows=1, t=.02, g=.0025, pull='edge', hm='brass'):
    """n x rows flat fronts at face y (front -y side)"""
    w = (x1 - x0) / n; h = (z1 - z0) / rows
    for i in range(n):
        for j in range(rows):
            a, b, c, e = x0 + i * w + g, x0 + (i + 1) * w - g, z0 + j * h + g, z0 + (j + 1) * h - g; p.B(a, y, c, b, y + t, e, m, .002)
            if pull == 'bar' and h > .6: xx = (b - .045 if i % 2 == 0 else a + .045); p.B(xx - .006, y - .028, (c + e) / 2 - .16, xx + .006, y - .018, (c + e) / 2 + .16, hm, .002); [p.B(xx - .005, y - .02, (c + e) / 2 + q, xx + .005, y, (c + e) / 2 + q + .01, hm, 0) for q in (-.13, .12)]
            elif pull in ('bar', 'top') : p.B((a + b) / 2 - .08, y - .024, e - .05, (a + b) / 2 + .08, y - .014, e - .04, hm, .002); [p.B((a + b) / 2 + q, y - .016, e - .049, (a + b) / 2 + q + .008, y, e - .041, hm, 0) for q in (-.07, .062)]
def books(p, x0, x1, y0, y1, z, hmax, fill=.85):
    x = x0 + .01; mm = ['b1', 'b2', 'b3', 'b4', 'b5', 'paper', 'b5', 'b3', 'paper', 'b2']
    while x < x1 - .06:
        if random.random() > fill: x += random.uniform(.05, .22); continue
        t = random.uniform(.016, .045) * (2 if GLB else 1); h = random.uniform(.68, .94) * hmax; d = random.uniform(.62, .85) * (y1 - y0); p.B(x, y0 + .02, z, x + t, y0 + .02 + d, z + h, random.choice(mm), .002); x += t + .001
def legs(p, w, d, z0, z1, s, m, inset=.03, taper=.7):
    for sx in (-1, 1):
        for sy in (-1, 1): p.T((sx * (w / 2 - inset), sy * (d / 2 - inset), z1), (sx * (w / 2 - inset * .8), sy * (d / 2 - inset * .8), z0), s, m, 10, s * taper)

@K('kitchen_run')
def _(p, w, d, h, f):
    b = d / 2; y0 = -d / 2 + .02; T = .10; low = 'cab'
    p.B(-w / 2, y0 + .06, 0, w / 2, b, T, 'black', 0); p.B(-w / 2, y0 + .021, T, w / 2, b, h - .03, low, 0)
    n = max(2, round(w / .6)); a = -w / 2
    for i in range(n):
        x0, x1 = a + i * w / n, a + (i + 1) * w / n
        if (f['id'] == 'K-W' and i == n - 2) : p.B(x0 + .003, y0, T + .002, x1 - .003, y0 + .02, h - .035, 'cab', .002) ; continue
        fronts(p, x0, x1, T, h - .035, y0, 1, low, 3 if i % 3 == 1 else 1, pull='top')
    sx = -.0 if f['id'] == 'K-S' else (-w / 2 + 1.0)
    top = h
    if f.get('items') == 'sink':
        a0, a1, s0, s1 = sx - .40, sx + .40, -.17, .22
        for q in ((-w / 2, -d / 2, a0, b), (a1, -d / 2, w / 2, b), (a0, -d / 2, a1, s0), (a0, s1, a1, b)): p.B(q[0], q[1], h - .03, q[2], q[3], h, 'quartz', .002)
        p.B(a0, s0, h - .24, a1, s1, h - .23, 'steel', 0)
        for q in ((a0 - .01, s0, a0, s1), (a1, s0, a1 + .01, s1), (a0, s0 - .01, a1, s0), (a0, s1, a1, s1 + .01)): p.B(q[0], q[1], h - .24, q[2], q[3], h - .03, 'steel', 0)
        p.C(sx, .27, h, h + .30, .014, 'brass'); [p.T((sx, .27 - .11 * (1 - math.cos(t * math.pi / 6)), h + .30 + .11 * math.sin(t * math.pi / 6)), (sx, .27 - .11 * (1 - math.cos((t + 1) * math.pi / 6)), h + .30 + .11 * math.sin((t + 1) * math.pi / 6)), .011, 'brass') for t in range(6)]; p.C(sx, .05, h + .22, h + .30, .012, 'brass')
    else: p.B(-w / 2, -d / 2, h - .03, w / 2, b, h, 'quartz', .002)
    if f.get('items') == 'hob':
        cx = w / 2 - 1.45; p.B(cx - .40, -.24, h, cx + .40, .24, h + .006, 'screen', .002); [p.C(cx + u, v, h + .006, h + .007, r, 'black', n=28) for u, v, r in ((-.22, -.1, .09), (-.22, .12, .07), (.2, -.09, .07), (.2, .11, .1))]
        p.B(cx - .60, .09, 1.55, cx + .60, b, 2.99, 'paint', .004); p.B(cx - .60, -.02, 1.50, cx + .60, b, 1.60, 'oakv', .003); p.B(cx - .3, .02, 1.495, cx + .3, .28, 1.50, 'black', 0); p.B(cx - .60, b - .02, h, cx + .60, b, 1.5, 'quartz', 0)
        p.B(.9 - w / 2 + .5, .05, h, .9 - w / 2 + .9, .35, h + .015, 'walnut', .004); p.C(-w / 2 + .45, .15, h, h + .2, .05, 'ceramic'); 
        for q in range(4): p.T((-w / 2 + .45, .15, h + .1), (-w / 2 + .45 + .04 * math.cos(q * 1.7), .15 + .04 * math.sin(q * 1.7), h + .33), .006, 'walnut')
        return [('wooden_bowl_01', dict(dx=-w / 2 + 1.05, dy=.05, dz=h + .015))]
    if f.get('upper'):
        p.B(-w / 2, 0, 1.45, w / 2 - .6, b, 2.2, 'cab', 0); fronts(p, -w / 2, w / 2 - .6, 1.45, 2.2, -.02, 4, 'cab', 1, pull=''); p.B(-w / 2 + .05, .04, 1.445, w / 2 - .65, .08, 1.45, 'emis', 0); p.B(-w / 2, b - .015, h, w / 2 - .6, b, 1.45, 'quartz', 0)
        p.B(w / 2 - .6, -d / 2 + .02, 0, w / 2, b, 2.2, 'cab', 0); fronts(p, w / 2 - .6, w / 2, .1, 2.2, -d / 2, 1, 'cab', 1, pull='bar'); p.C(-.4, .05, h, h + .24, .08, 'steel'); p.B(-.05, .0, h, .35, .28, h + .32, 'steel', .02)
@K('tall_units')
def _(p, w, d, h, f):
    b = d / 2; y = -d / 2; p.B(-w / 2, y + .021, 0, w / 2, b, h, 'cab', 0)
    if f['id'] == 'K-T':
        fronts(p, -w / 2, -w / 2 + .95, .08, h, y, 2, 'cab', 1, pull='bar'); fronts(p, -w / 2 + .95, w / 2 - .62, .08, h, y, 1, 'cab', 1, pull='bar'); x0, x1 = w / 2 - .61, w / 2 - .01
        fronts(p, x0, x1, .08, .55, y, 1, 'cab', 1, pull='top'); fronts(p, x0, x1, 1.78, h, y, 1, 'cab', 1, pull='')
        for z in (.57, 1.18): p.B(x0, y - .002, z, x1, y + .02, z + .58, 'screen', .003); p.B(x0 + .05, y - .035, z + .47, x1 - .05, y - .02, z + .485, 'steel', .004); p.B(x0 + .05, y - .02, z + .47, x0 + .06, y, z + .485, 'steel', 0); p.B(x1 - .06, y - .02, z + .47, x1 - .05, y, z + .485, 'steel', 0)
    else: fronts(p, -w / 2, w / 2, .08, h, y, max(1, round(w / .5)), 'cab', 1, pull='bar')
@K('island')
def _(p, w, d, h, f):
    # long axis x; cook side is +y... stools on the -y side
    p.B(-w / 2 + .06, -d / 2 + .34, 0, w / 2 - .06, d / 2 - .06, .1, 'black', 0); p.B(-w / 2 + .04, -d / 2 + .32, .1, w / 2 - .04, d / 2 - .03, h - .05, 'oakv', 0)
    n = 4; ww = (w - .08) / n
    for i in range(n):
        for z0, z1 in ((.1, .36), (.36, .62), (.62, .86)): p.B(-w / 2 + .043 + i * ww, d / 2 - .03, z0 + .003, -w / 2 + .037 + (i + 1) * ww, d / 2 - .01, z1 - .003, 'oakv', .002)
    for i in range(int((w - .1) / .05)): p.B(-w / 2 + .05 + i * .05, -d / 2 + .30, .1, -w / 2 + .08 + i * .05, -d / 2 + .32, h - .05, 'oakv', 0)
    p.B(-w / 2, -d / 2, h - .05, w / 2, d / 2, h, 'quartz', .004)
    for s in (-1, 1): p.B(s * w / 2, -d / 2, 0, s * (w / 2 - .05), d / 2, h - .05, 'quartz', .003)
    return [('ceramic_vase_01', dict(dx=.55, dy=.1, dz=h, s=.8)), ('wooden_bowl_01', dict(dx=-.4, dy=.05, dz=h, s=1.15))]
@K('stool')
def _(p, w, d, h, f):
    p.Q(-.2, -.19, .63, .2, .19, .70, 'leather', .03, .01); p.shell([(.15, .72), (.19, .80), (.205, .92)], .40, .022, 'oakv', curve=.09)
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): p.T((a * .15, b * .14, .64), (a * .19, b * .19, 0), .013, 'black')
    for a, b, c, e in ((-1, -1, 1, -1), (-1, 1, 1, 1), (-1, -1, -1, 1), (1, -1, 1, 1)): p.T((a * .178, b * .174, .22), (c * .178, e * .174, .22), .008, 'black')
    for s in (-1, 1): p.T((s * .15, .15, .64), (s * .16, .19, .82), .01, 'black')
@K('pendant_row')
def _(p, w, d, h, f):
    for x in (-.72, 0, .72): p.C(x, 0, h, 3.0 - f['z'], .003, 'black', n=8); p.L([(.02, .26), (.035, .24), (.11, .10), (.15, 0), (.146, 0), (.105, .10), (.03, .235)], x, 0, 'black'); p.C(x, 0, .05, .06, .06, 'emis')
@K('pendant_linear')
def _(p, w, d, h, f):
    p.B(-w / 2, -.03, 0, w / 2, .03, .07, 'walnut', .006); p.B(-w / 2 + .03, -.018, -.004, w / 2 - .03, .018, .0, 'emis', 0); [p.C(s * w * .38, 0, .07, 3.0 - f['z'], .002, 'black', n=8) for s in (-1, 1)]
@K('dining_table')
def _(p, w, d, h, f):
    p.B(-w / 2, -d / 2, h - .035, w / 2, d / 2, h, 'walnut', .012)
    for s in (-1, 1): p.B(s * (w / 2 - .45) - .03, -.30, 0, s * (w / 2 - .45) + .03, .30, h - .035, 'walnut', .008); p.B(s * (w / 2 - .45) - .05, -.36, 0, s * (w / 2 - .45) + .05, .36, .05, 'walnut', .008)
    p.B(-w / 2 + .45, -.03, .25, w / 2 - .45, .03, .33, 'walnut', .006); return [('ceramic_vase_03', dict(dz=h, dx=.05)), ('wooden_bowl_01', dict(dz=h, dx=-.4))]
@K('reading_table')
def _(p, w, d, h, f):
    p.B(-w / 2, -d / 2, h - .035, w / 2, d / 2, h, 'walnut', .012); legs(p, w, d, 0, h - .035, .028, 'walnut', .09, .65); [p.B(-w / 2 + .1, s * (d / 2 - .09) - .01, h - .095, w / 2 - .1, s * (d / 2 - .09) + .01, h - .035, 'walnut', .003) for s in (-1, 1)]
    p.C(0, 0, h, h + .02, .09, 'brass', n=28); p.C(0, 0, h + .02, h + .34, .009, 'brass'); p.C(0, 0, h + .26, h + .46, .17, 'linen', .12, 32, cap=False); p.C(0, 0, h + .32, h + .39, .035, 'emis')
    for i, (a, b, t, m) in enumerate(((.25, .18, .035, 'b2'), (.23, .17, .03, 'b1'), (.20, .15, .028, 'b4'))): p.B(.30 + i * .012, -.12, h + (0, .035, .065)[i], .30 + i * .012 + a, -.12 + b, h + (0, .035, .065)[i] + t, m, .003)
    for x, y, s in ((-.42, -.27, 1), (.42, .28, -1)):                       # open books, one on each side
        for k in (-1, 1): p.B(x + min(0, k * .15), y - .11, h, x + max(0, k * .15), y + .11, h + .014, 'paper', .004)
        p.B(x - .16, y - .115, h, x + .16, y + .115, h + .004, 'b5' if s > 0 else 'b3', .001)
@K('window_seat')
def _(p, w, d, h, f):
    b = d / 2; p.B(-w / 2, -b + .02, .06, w / 2, b, h - .09, 'walnut', .003); p.B(-w / 2 + .02, -b + .06, 0, w / 2 - .02, b, .06, 'black', 0); fronts(p, -w / 2 + .01, w / 2 - .01, .07, h - .11, -b, 3, 'walnut', 1, pull='top'); p.B(-w / 2, -b - .01, h - .09, w / 2, b, h - .065, 'walnut', .004)
    p.Q(-w / 2 + .01, -b, h - .065, w / 2 - .01, b - .01, h + .015, 'sand', .035, .012)
    for x, m, t in ((-w / 2 + .27, 'rust', .16), (-w / 2 + .62, 'cream', -.1), (w / 2 - .28, 'green', -.18)): p.Q(-.21, -.06, -.20, .21, .06, .20, m, .06, .05, Matrix.Translation((x, b - .13, h + .20)) @ Matrix.Rotation(math.radians(-14), 4, 'X') @ Matrix.Rotation(t, 4, 'Z'))
@K('floor_cushion')
def _(p, w, d, h, f):
    r = w / 2; p.L([(0, 0), (r * .8, 0), (r * .96, h * .16), (r, h * .42), (r * .95, h * .7), (r * .78, h * .92), (r * .45, h), (0, h * .97)], 0, 0, 'toy', 40); p.B(-.13, -.10, h * .98, .13, .09, h * .98 + .02, 'blue', .003)
@K('dining_chair')
def _(p, w, d, h, f):
    m = 'cream' if f['level'] == 'G' else 'grey'; p.Q(-w / 2 + .01, -d / 2 + .02, .41, w / 2 - .01, d / 2 - .07, .48, m, .03, .012)
    p.shell([(d / 2 - .09, .55), (d / 2 - .05, .66), (d / 2 - .03, h)], w - .04, .03, m, curve=.10)
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)): p.T((a * (w / 2 - .06), b * (d / 2 - .09), .42), (a * (w / 2 - .03), b * (d / 2 - .03), 0), .017, 'oakv', 10, .011)
    for s in (-1, 1): p.T((s * (w / 2 - .05), d / 2 - .10, .40), (s * (w / 2 - .07), d / 2 - .06, .70), .013, 'oakv')
@K('sofa', 'outdoor_sofa')
def _(p, w, d, h, f):
    o = f['kind'] == 'outdoor_sofa'; m = 'sand' if o else {'V-S': 'cream', 'PR-S': 'green', 'ST-SO': 'rust'}.get(f['id'], 'grey'); fr = 'deck' if o else 'oakv'; a = .16; y0, y1 = -d / 2, d / 2
    if o: legs(p, w, d, 0, .28, .03, 'metal', .06, 1); p.B(-w / 2, y0, .24, w / 2, y1, .29, 'deck', .006)
    else: legs(p, w, d, 0, .14, .022, 'walnut', .10); p.B(-w / 2 + .02, y0 + .03, .13, w / 2 - .02, y1 - .02, .30, m, .03)
    for s in (-1, 1): p.Q(s * w / 2, y0 + .02, .16 if not o else .29, s * (w / 2 - a), y1 - .02, .60, m, .06, .015)
    p.Q(-w / 2 + a * .6, y1 - .22, .2 if not o else .29, w / 2 - a * .6, y1, h - .02, m, .07, .01); n = 3 if w > 2.3 else 2; cw = (w - 2 * a) / n
    for i in range(n):
        x = -w / 2 + a + i * cw; p.Q(x + .004, y0 - .0, .29, x + cw - .004, y1 - .22, .46, m, .05, .025); p.Q(x + .01, y1 - .40, .45, x + cw - .01, y1 - .19, h + .05, m, .08, .035, rx(-9, y1 - .25, .45))
    cu = {'V-S': ('rust', 'sand'), 'PR-S': ('cream', 'sand')}.get(f['id'], ('sand', 'grey'))
    for s, k in ((-1, 0), (1, 1)): p.Q(-.23, -.07, -.22, .23, .07, .22, cu[k], .07, .05, Matrix.Translation((s * (w / 2 - a - .27), y1 - .47, .66)) @ Matrix.Rotation(math.radians(-20), 4, 'X') @ Matrix.Rotation(s * .15, 4, 'Z'))
@K('rug')
def _(p, w, d, h, f):
    m = 'rugk' if f.get('kid') else 'rugm'; p.B(-w / 2, -d / 2, .001, w / 2, d / 2, .014, m, .005)
    if f['id'] in ('V-R', 'PB-R', 'PR-R'): [p.B(-w / 2 + q, -d / 2 + q, .0135, w / 2 - q, -d / 2 + q + .012, .0145, 'sand', 0) or p.B(-w / 2 + q, d / 2 - q - .012, .0135, w / 2 - q, d / 2 - q, .0145, 'sand', 0) for q in (.10, .15)]
@K('coffee_table')
def _(p, w, d, h, f):
    if w > 1: return [('modern_coffee_table_01', {}), ('ceramic_vase_01', dict(dx=.3, dz=.39, s=.6))]
    p.C(0, 0, h - .04, h, w / 2, 'walnut', n=48); p.C(0, 0, 0, h - .04, w / 2 * .45, 'walnut', w / 2 * .32, 40); p.B(-.12, -.09, h, .12, .09, h + .035, 'b5', .003); p.B(-.115, -.085, h + .004, .125, .085, h + .031, 'paper', 0)
@K('armchair')
def _(p, w, d, h, f):
    if f['id'][:2] in ('V-', 'B3'): return [('modern_arm_chair_01', dict(s=.86))]
    m = {'PB': 'cream', 'PR': 'sand'}.get(f['id'][:2], 'cream'); legs(p, w, d, 0, .2, .018, 'walnut', .12); p.Q(-w / 2 + .05, -d / 2 + .02, .19, w / 2 - .05, d / 2 - .06, .44, m, .09, .02)
    p.shell([(-d / 2 + .10, .30), (-d / 2 + .10, .301)], .01, .001, m); n = 9 if GLB else 15; vs = []; th = .10
    for sd in (0, 1):                                                                       # tub back
        for i in range(n + 1):
            a = math.pi * (-.08 + 1.16 * i / n); r = (w / 2 - sd * th); hh = .56 + (h - .56) * math.sin(max(0, min(math.pi, a))) ** 1.2
            for z, e in ((.22, .0), (.40, .02), (hh - .03, .0), (hh, -.035)): vs.append((math.cos(a) * (r + (e if not sd else -e)), -.03 + math.sin(a) * (r - .02 + (e if not sd else -e)), z))
    q = (n + 1) * 4; fs = []
    for i in range(n):
        for j in range(3): a, b = i * 4 + j, (i + 1) * 4 + j; fs += [(a, b, b + 1, a + 1), (q + a + 1, q + b + 1, q + b, q + a)]
        fs += [(i * 4 + 3, (i + 1) * 4 + 3, q + (i + 1) * 4 + 3, q + i * 4 + 3)]
    fs += [(j, j + 1, q + j + 1, q + j) for j in range(3)] + [(n * 4 + j + 1, n * 4 + j, q + n * 4 + j, q + n * 4 + j + 1) for j in range(3)]; p._add(vs, fs, m, True)
@K('lounge_chair')
def _(p, w, d, h, f): return [('mid_century_lounge_chair', dict(s=.86))]
@K('fireplace')
def _(p, w, d, h, f):
    p.B(-w / 2 - .03, .0, -.03, w / 2 + .03, .012, h + .03, 'metal', .003); p.B(-w / 2, -.004, 0, w / 2, .0, h, 'screen', 0)
    p.B(-w / 2 + .04, -.012, .02, w / 2 - .04, -.004, .05, 'emis_fire', 0)
    for i in range(26): x = -w / 2 + .08 + i * (w - .16) / 25; t = random.uniform(.05, .17); vs = [(x - .02, -.006, .05), (x + .02, -.006, .05), (x + random.uniform(-.015, .015), -.006, .05 + t)]; p._add(vs, [(0, 1, 2)], 'emis_fire')
    p.B(-1.25, -.05, .55 + h - .45, 1.25, .0, .60 + h - .45, 'walnut', .004)
@K('tv')
def _(p, w, d, h, f): p.B(-w / 2, -d / 2, 0, w / 2, d / 2, h, 'black', .004); p.B(-w / 2 + .01, -d / 2 - .002, .01, w / 2 - .01, -d / 2, h - .01, 'screen', 0)
@K('plant')
def _(p, w, d, h, f):
    p.L([(0, 0), (.15, 0), (.20, .05), (.23, .38), (.21, .38), (.19, .30), (0, .30)], 0, 0, 'ceramic'); p.C(0, 0, .30, .31, .19, 'soil', n=20)
    for i in range(11):
        a = i * 2.4; lean = random.uniform(.1, .32); top = random.uniform(.75, 1.0) * h; b = (math.cos(a) * lean, math.sin(a) * lean, top); p.T((.03 * math.cos(a), .03 * math.sin(a), .3), b, .006, 'bark', 6)
        for k in range(3 if i % 2 else 2):                                                    # broad fiddle leaves
            t = 1 - k * .24; c = Vector((b[0] * t, b[1] * t, .3 + (top - .3) * t)); aa = a + k * 2.1; u = Vector((math.cos(aa), math.sin(aa), random.uniform(.1, .7))).normalized(); v = u.cross(Vector((0, 0, 1))).normalized(); L = random.uniform(.22, .32); wv = L * .36; dn = Vector((0, 0, -1))
            rib = [c + u * L * s + dn * (.25 * L * s * s) for s in (0, .25, .55, .82, 1)]; ww = [.01, .75, 1, .62, .02]; vs = []
            for q, z in zip(rib, ww): vs += [q - v * wv * z + Vector((0, 0, .02 * z)), q, q + v * wv * z + Vector((0, 0, .02 * z))]
            p._add(vs, [(j * 3 + s, j * 3 + s + 1, j * 3 + s + 4, j * 3 + s + 3) for j in range(4) for s in (0, 1)], 'leaf', True)
@K('floor_lamp')
def _(p, w, d, h, f): p.C(0, 0, 0, .025, .14, 'black', n=28); p.C(0, 0, .02, h - .1, .01, 'brass'); p.C(0, 0, h - .34, h, .20, 'linen', .16, 32, cap=False); p.C(0, 0, h - .22, h - .12, .04, 'emis')
@K('media_low', 'credenza', 'dresser', 'nightstand', 'side_table', 'console', 'bench')
def _(p, w, d, h, f):
    k = f['kind']
    if k == 'dresser': return [('modern_wooden_cabinet', dict(s=w / 2.44)), ('ceramic_vase_03', dict(dx=.5, dz=.68 * w / 2.44, s=.8))]
    if k == 'bench': legs(p, w, d, 0, h - .1, .016, 'walnut', .08); p.B(-w / 2, -d / 2, h - .13, w / 2, d / 2, h - .10, 'walnut', .005); p.Q(-w / 2, -d / 2, h - .10, w / 2, d / 2, h, 'sand', .035, .012); return
    if k == 'side_table': p.C(0, 0, h - .025, h, w / 2, 'walnut', n=36); p.C(0, 0, .02, h - .025, .02, 'black'); p.C(0, 0, 0, .02, w / 2 * .7, 'black', n=30); p.B(-.09, -.07, h, .09, .07, h + .03, 'b2', .002); return
    if k == 'console': legs(p, w, d, 0, h - .03, .014, 'black', .03, 1); p.B(-w / 2, -d / 2, h - .04, w / 2, d / 2, h, 'walnut', .005); p.B(-w / 2 + .03, -d / 2 + .03, .18, w / 2 - .03, d / 2 - .03, .20, 'walnut', .003); return [('ceramic_vase_01', dict(dx=-.3, dz=h, s=.8)), ('wicker_basket_02', dict(dx=.2, dz=.2, s=.9))]
    z0 = .1 if k != 'media_low' else .0; m = 'walnut' if k in ('nightstand', 'credenza') else 'oakv'; p.B(-w / 2, -d / 2 + .02, z0, w / 2, d / 2, h, m, .004); fronts(p, -w / 2 + .01, w / 2 - .01, z0 + .01, h - .02, -d / 2, max(1, round(w / .55)), m, 2 if k == 'nightstand' else 1, pull='top')
    if z0: legs(p, w, d, 0, z0, .012, 'black', .05, 1)
    if k == 'nightstand': p.C(.02, .03, h, h + .015, .07, 'brass'); p.C(.02, .03, h + .01, h + .22, .008, 'brass'); p.C(.02, .03, h + .18, h + .36, .12, 'linen', .09, 24, cap=False); p.C(.02, .03, h + .22, h + .29, .03, 'emis'); p.B(-.17, -.12, h, -.03, .06, h + .03, 'b1', .002)
    if k == 'credenza': p.B(-.6, -.12, h, -.2, .15, h + .20, 'cabdark', .01); p.B(-.55, -.1, h + .20, -.25, .1, h + .205, 'paper', 0); return [('ceramic_vase_01', dict(dx=.55, dz=h, s=.75))]
@K('mirror')
def _(p, w, d, h, f):
    if h >= w: p.C(0, 0, 0, .02, w / 2, 'brass', n=48, T=Matrix.Translation((0, d / 2, h / 2)) @ Matrix.Rotation(math.pi / 2, 4, 'X')); p.C(0, 0, .02, .022, w / 2 - .012, 'mirror', n=48, T=Matrix.Translation((0, d / 2, h / 2)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
    else: p.B(-w / 2, 0, 0, w / 2, d / 2, h, 'walnut', .003); p.B(-w / 2 + .015, -.002, .015, w / 2 - .015, 0, h - .015, 'mirror', 0)
@K('lockers')
def _(p, w, d, h, f):
    n = 4; t = .022; ww = w / n; p.B(-w / 2, d / 2 - .015, 0, w / 2, d / 2, h, 'oakv', 0)
    for i in range(n + 1): x = -w / 2 + i * (w - t) / n; p.B(x, -d / 2 + .1, 0, x + t, d / 2 - .015, h, 'cab', .002)
    p.B(-w / 2, -d / 2, .40, w / 2, d / 2, .45, 'oakv', .005); p.Q(-w / 2, -d / 2, .45, w / 2, d / 2 - .1, .50, 'grey', .02, .005); p.B(-w / 2, -d / 2 + .1, 1.85, w / 2, d / 2, 1.87, 'cab', 0); p.B(-w / 2, -d / 2 + .1, h - .02, w / 2, d / 2, h, 'cab', 0); fronts(p, -w / 2, w / 2, 1.87, h, -d / 2 + .08, n, 'cab', 1, pull='')
    for i in range(n):
        cx = -w / 2 + (i + .5) * ww; [p.T((cx + s * .12, d / 2 - .015, 1.6), (cx + s * .12, d / 2 - .09, 1.63), .008, 'brass', 8) for s in (-1, 1)]
        if i in (0, 2): p.Q(cx - .22, d / 2 - .19, .75, cx + .02, d / 2 - .06, 1.60, ('blue', 'rust')[i // 2], .06, .02)
        p.B(cx - .18, -.1, 0, cx - .05, .16, .10, 'leather', .03); p.B(cx + .03, -.1, 0, cx + .16, .16, .10, 'b5', .03)
@K('shelves')
def _(p, w, d, h, f):
    if f['level'] == 'G' and f['id'][0] in 'PA' or f['id'] == 'ST-R':
        m = 'oakv' if f['id'][0] != 'S' else 'black'; n = max(2, round(w / .8)); [p.B(-w / 2 + i * (w - .02) / n, -d / 2, 0, -w / 2 + i * (w - .02) / n + .02, d / 2, h, m, .001) for i in range(n + 1)]
    else: m = 'steel'; n = 2; [p.B(s * w / 2 - .02 * s - .02, y - .02, 0, s * w / 2 - .02 * s + .02, y + .02, h, 'black', 0) for s in (-1, 1) for y in (-d / 2 + .02, d / 2 - .02)]
    lv = 5
    for j in range(lv + 1):
        z = .08 + j * (h - .1) / lv; p.B(-w / 2, -d / 2, z, w / 2, d / 2, z + .02, m, .001)
        if j == lv: break
        x = -w / 2 + .08
        while x < w / 2 - .2:
            t = random.uniform(.10, .30); hh = random.uniform(.12, .30); r = random.random()
            if f['id'][0] == 'P' and r < .55: rr = min(t / 2, d / 2 - .04, .06); p.C(x + rr, 0, z + .02, z + .02 + hh * .75, rr, random.choice(['ceramic', 'paper', 'b3', 'glass_int' if not GLB else 'ceramic']), n=16); x += 2 * rr + .03
            else: p.B(x, -d / 2 + .03, z + .02, x + t, d / 2 - .04, z + .02 + hh, random.choice(['sand', 'paper', 'cabdark', 'b5', 'cab'] if f['id'][0] != 'S' else ['black', 'cabdark', 'b5', 'steel']), .004); x += t + .04
@K('vanity', 'vanity2')
def _(p, w, d, h, f):
    b = d / 2; p.B(-w / 2, -b + .02, .32, w / 2, b, h - .03, 'walnut', .003); fronts(p, -w / 2 + .005, w / 2 - .005, .33, h - .035, -b, 2 if w > 1 else 1, 'walnut', 2, pull='top'); p.B(-w / 2 - .005, -b - .005, h - .03, w / 2 + .005, b, h, 'quartz', .003); p.B(-w / 2, b - .012, h, w / 2, b, h + .10, 'quartz', 0)
    xs = (-w / 4, w / 4) if f['kind'] == 'vanity2' else (0,)
    for x in xs: p.L([(.17, .0), (.205, .10), (.215, .115), (.205, .115), (.16, .02), (0, .015)], x, -.02, 'ceramic', T=Matrix.Translation((0, 0, h))); p.C(x, b - .06, h, h + .24, .012, 'brass'); p.T((x, b - .06, h + .235), (x, b - .2, h + .235), .011, 'brass'); p.T((x, b - .2, h + .238), (x, b - .2, h + .20), .010, 'brass')
    p.B(-w / 2 + .03, b - .025, 1.15, w / 2 - .03, b, 2.05, 'mirror', 0); p.B(-w / 2 + .02, b - .02, 1.14, w / 2 - .02, b, 2.06, 'brass', 0); p.B(-w / 2 + .05, b - .06, 2.10, w / 2 - .05, b - .02, 2.13, 'emis_cool', 0)
@K('wc')
def _(p, w, d, h, f):
    b = d / 2; T = lambda s: Matrix.Translation((0, -.10, 0)) @ Matrix.Diagonal((1, 1.35, 1, 1)); p.L([(.0, 0), (.115, 0), (.115, .05), (.13, .25), (.185, .37), (.19, .40), (.15, .40), (.12, .30), (0, .24)], 0, 0, 'ceramic', T=T(1)); p.L([(.195, .40), (.20, .415), (.19, .43), (0, .435)], 0, 0, 'ceramic', T=T(1)); p.B(-.16, .02, 0, .16, b, .39, 'ceramic', .03); p.B(-.19, b - .17, .38, .19, b, .78, 'ceramic', .025); p.B(-.2, b - .18, .78, .2, b, .805, 'ceramic', .01); p.C(0, b - .09, .805, .812, .025, 'steel')
@K('desk_exec')
def _(p, w, d, h, f):
    # user sits on the +y side?  rot 90 -> front faces east; user sits west, i.e. at local +y
    p.B(-w / 2, -d / 2, h - .04, w / 2, d / 2, h, 'walnut', .008); p.B(-w / 2 + .08, -d / 2 + .08, .06, -w / 2 + .62, d / 2 - .06, h - .04, 'walnut', .004); p.B(w / 2 - .12, -d / 2 + .1, 0, w / 2 - .08, d / 2 - .1, h - .04, 'black', .004); p.B(-w / 2 + .1, -d / 2 + .1, 0, -w / 2 + .6, d / 2 - .1, .06, 'black', 0)
    for j in range(3): p.B(-w / 2 + .085, d / 2 - .06, .08 + j * .2, -w / 2 + .615, d / 2 - .045, .27 + j * .2, 'walnut', .003)
    p.B(-w / 2 + .62, -d / 2 + .12, .30, w / 2 - .12, -d / 2 + .14, h - .04, 'walnut', .003)
    p.B(-.45, -.27, h + .14, .45, -.25, h + .55, 'black', .006); p.B(-.44, -.25, h + .15, .44, -.249, h + .54, 'emis_scr', 0); p.C(0, -.26, h, h + .2, .018, 'black'); p.B(-.14, -.34, h, .14, -.16, h + .01, 'black', .004)
    p.B(-.22, .08, h, .22, .21, h + .015, 'paper', .004); p.B(.3, .1, h, .36, .19, h + .025, 'black', .012); p.B(-.95, -.2, h, -.68, .02, h + .05, 'b4', .003); p.B(-.93, -.18, h + .05, -.70, .01, h + .085, 'b1', .003); p.B(.6, .0, h, .82, .3, h + .004, 'paper', 0)
    lamp(p, .85, -.25, h)
def lamp(p, x, y, z): p.C(x, y, z, z + .015, .08, 'black', n=24); p.T((x, y, z + .01), (x + .04, y + .05, z + .36), .007, 'brass'); p.T((x + .04, y + .05, z + .36), (x - .18, y + .12, z + .48), .006, 'brass'); p.C(x - .18, y + .12, z + .40, z + .48, .07, 'black', .03, 20, cap=False); p.C(x - .18, y + .12, z + .415, z + .42, .045, 'emis')
@K('office_chair')
def _(p, w, d, h, f):
    m = 'leather' if f['level'] == 'G' else 'grey'
    for i in range(5): a = i * 2 * math.pi / 5; e = (math.cos(a) * .29, math.sin(a) * .29); p.T((0, 0, .11), (e[0], e[1], .07), .02, 'black', 8, .013); p.C(e[0], e[1], 0, .055, .027, 'black', n=10)
    p.C(0, 0, .1, .42, .024, 'steel'); p.Q(-.25, -.25, .42, .25, .22, .52, m, .04, .015); p.Q(-.23, .19, .58, .23, .27, h + .02, m, .04, .02, rx(-8, .22, .55)); p.B(-.03, .2, .44, .03, .27, .75, 'black', .006)
    for s in (-1, 1): p.B(s * .27 - .015, -.02, .45, s * .27 + .015, .02, .67, 'black', .004); p.B(s * .27 - .03, -.14, .67, s * .27 + .03, .12, .70, 'black', .01)
@K('bookcase', 'bookcase_low', 'toy_shelf')
def _(p, w, d, h, f):
    m = 'walnut' if f['level'] == 'G' else 'oakv'; t = .028; n = max(1, round(w / .75)); b = d / 2; low = f['kind'] != 'bookcase'; cab = 0 if low else .62; p.B(-w / 2, b - .012, 0, w / 2, b, h, m, 0)
    if cab: p.B(-w / 2 + t, -d / 2 + .03, .08, w / 2 - t, b - .012, cab, m, 0); fronts(p, -w / 2 + t, w / 2 - t, .08, cab, -d / 2 + .005, n * 2, m, 1, pull='top'); p.B(-w / 2, -d / 2 - .01, cab, w / 2, b, cab + t, m, .003)
    for i in range(n + 1): x = -w / 2 + i * (w - t) / n; p.B(x, -d / 2, 0, x + t, b - .012, h, m, .002)
    lv = 5 if not low else (3 if h < 1 else 3); z0 = cab + (t if cab else .05); st = (h - z0 - t) / lv
    for j in range(lv + 1): p.B(-w / 2, -d / 2 + .004, z0 + j * st - (t if j == 0 else 0), w / 2, b - .012, z0 + j * st + (0 if j == 0 else t * .0) + (t if j else 0), m, .002)
    for j in range(lv):
        z = z0 + j * st + (t if j else 0)
        for i in range(n):
            x0 = -w / 2 + i * (w - t) / n + t; x1 = -w / 2 + (i + 1) * (w - t) / n
            if f['kind'] == 'toy_shelf' and j < 2: [p.B(x0 + .02 + k * .3, -d / 2 + .03, z, x0 + .29 + k * .3, b - .03, z + st * .72, ('sand', 'toy', 'blue')[(i + k + j) % 3], .012) for k in range(int((x1 - x0) / .3))]
            else: books(p, x0, x1, -d / 2 + .03, b, z, min(st - t - .02, .30), .8)
    if not low: [p.B(-w / 2 + t, -d / 2 + .02, z0 + (j + 1) * st - .006, w / 2 - t, -d / 2 + .03, z0 + (j + 1) * st, 'emis', 0) for j in range(1, lv, 2)]
@K('file_cabinets', 'linen', 'wardrobe', 'equip_cabinet', 'mech_unit', 'laundry_run')
def _(p, w, d, h, f):
    k = f['kind']; b = d / 2
    if k == 'laundry_run':
        p.B(-w / 2, -b, h - .03, w / 2, b, h, 'quartz', .003)
        for i, x in enumerate((-.75, -.12)): p.B(x - .3, -b + .02, .02, x + .3, b, h - .035, 'ceramic', .012); p.C(0, 0, 0, .02, .21, 'steel', n=36, T=Matrix.Translation((x, -b + .02, .42)) @ Matrix.Rotation(math.pi / 2, 4, 'X')); p.C(0, 0, .02, .026, .165, 'screen', n=36, T=Matrix.Translation((x, -b + .02, .42)) @ Matrix.Rotation(math.pi / 2, 4, 'X')); p.B(x - .27, -b + .015, h - .14, x + .27, -b + .02, h - .06, 'steel', 0)
        p.B(.2, -b + .021, .1, w / 2, b, h - .03, 'cab', 0); fronts(p, .2, w / 2, .1, h - .035, -b, 2, 'cab', 1, pull='bar'); p.B(.35, -.1, h, .75, .2, h + .12, 'linen', .03); return [('wicker_basket_02', dict(dx=-.5, dz=h, s=1.2))]
    if k == 'mech_unit': p.B(-w / 2, -b, .05, w / 2, b, h, 'cab', .01); p.B(-w / 2 + .05, -b - .005, h * .55, w / 2 - .05, -b, h - .1, 'steel', .003); p.B(-w * .3, -b * .6, h, w * .3, b * .6, 2.6, 'steel', .003); return
    if k == 'equip_cabinet':
        p.B(-w / 2, -b + .02, .04, w / 2, b, h, 'black', .005)
        for j, q in enumerate((.12, .09, .09, .045, .18, .09, .09)): z = .12 + sum((.12, .09, .09, .045, .18, .09, .09)[:j]) + j * .015; p.B(-w / 2 + .04, -b, z, w / 2 - .04, -b + .02, z + q, ('screen', 'steel', 'cabdark', 'b1', 'screen', 'steel', 'black')[j], .003); [p.C(0, 0, 0, .015, .011, 'steel', n=10, T=Matrix.Translation((-.15 + r * .06, -b, z + q / 2)) @ Matrix.Rotation(math.pi / 2, 4, 'X')) for r in range(5)] if q > .08 else None
        return
    m = 'cab' if k != 'file_cabinets' else 'oakv'; p.B(-w / 2, -b + .021, 0, w / 2, b, h, m, 0); fronts(p, -w / 2, w / 2, .08, h, -b, max(1, round(w / .55)), m, 3 if k == 'file_cabinets' else 1, pull='bar')
@K('wardrobe_open')
def _(p, w, d, h, f):
    b = d / 2; t = .022; p.B(-w / 2, b - .012, 0, w / 2, b, h, 'oakv', 0); n = max(1, round(w / .7))
    for i in range(n + 1): x = -w / 2 + i * (w - t) / n; p.B(x, -b, 0, x + t, b - .012, h, 'oakv', .001)
    for z in (.06, h - .36, h - t): p.B(-w / 2, -b, z, w / 2, b, z + t, 'oakv', .001)
    p.B(-w / 2 + .03, -b + .02, h - .367, w / 2 - .03, -b + .03, h - .36, 'emis', 0)
    for i in range(n):
        x0 = -w / 2 + i * (w - t) / n + t; x1 = -w / 2 + (i + 1) * (w - t) / n; p.T((x0, 0, h - .46), (x1, 0, h - .46), .012, 'brass', 8); x = x0 + .04
        while x < x1 - .05: L = random.uniform(.75, 1.15); q = random.uniform(.025, .05) * (1.8 if GLB else 1); p.B(x, -.22, h - .50 - L, x + q, .20, h - .50, random.choice(['b5', 'linen', 'blue', 'sand', 'cream', 'b2', 'rust', 'grey']), .01); x += q + .012
        for s in range(2): p.B(x0 + .05 + s * .28, -.15, .082, x0 + .28 + s * .28, .12, .22, random.choice(['sand', 'paper', 'cabdark']), .006)
@K('ev_charger')
def _(p, w, d, h, f): p.B(-w / 2, -d / 2, 0, w / 2, d / 2, h, 'ceramic', .03); p.C(0, -d / 2 - .01, .3, .34, .02, 'emis_scr'); p.T((0, -d / 2, .05), (.1, -d / 2 - .04, -.5), .012, 'black')
@K('garage_steps')
def _(p, w, d, h, f): [p.B(-w / 2, -d / 2, 0, w / 2, -d / 2 + (3 - i) * .30, (i + 1) * h / 3 - (.0 if i < 2 else 0), 'concrete', .005) for i in range(3)]
@K('bed')
def _(p, w, d, h, f):
    # head at +y
    m = {'PB': 'cream', 'CH': 'blue', 'B3': 'sand', 'B4': 'green'}[f['id'][:2]]; b = d / 2; p.B(-w / 2 - .04, -b, .10, w / 2 + .04, b - .08, .30, 'oakv', .012); legs(p, w, d, 0, .10, .025, 'walnut', .12, 1)
    p.Q(-w / 2, -b + .03, .28, w / 2, b - .10, .54, 'linen', .05, .01)
    if f['id'][:2] == 'PB':
        hw = w / 2 + .72; n = 9
        for i in range(n): p.Q(-hw + i * 2 * hw / n + .003, b - .09, .05, -hw + (i + 1) * 2 * hw / n - .003, b, h + .1, m, .03, .012)
    else: p.Q(-w / 2 - .04, b - .10, .10, w / 2 + .04, b, h, m, .045, .012)
    n = 14 if not GLB else 6; dy0, dy1 = -b - .0, b - .72; vs, fs = [], []; W_ = w / 2 + .05                       # duvet with soft folds and drape
    cx = [-W_, -W_ - .005, -W_ + .03] + [-W_ + .10 + i * (2 * W_ - .20) / n for i in range(n + 1)] + [W_ - .03, W_ + .005, W_]; cz = [.24, .44, .56] + [.60] * (n + 1) + [.56, .44, .24]; k = len(cx); r = 12 if GLB else 40
    for j in range(r + 1):
        v = j / r; y = dy0 + (dy1 - dy0) * v
        for i in range(k): q = math.sin(i * 1.7 + j * .33) * .006 + math.sin(j * .7 + i * .6) * .006 + math.sin(i * .9 - j * .21) * .008; e = -.05 * max(0, 1 - v * 12) ** 2 + (.012 if v > .9 else 0); vs.append((cx[i] + (q if i < 3 or i > k - 4 else 0), y, cz[i] + (q if 3 <= i <= k - 4 else 0) + e))
    for j in range(r):
        for i in range(k - 1): a = j * k + i; fs.append((a, a + 1, a + k + 1, a + k))
    p._add(vs, fs, 'linen', True); fr = [(cx[i], dy0, cz[i] - .05) for i in range(k)] + [(cx[i], dy0 + .01, .24) for i in range(k)]; p._add(fr, [(k + i, k + i + 1, i + 1, i) for i in range(k - 1)], 'linen', True)
    th = {'PB': 'rust', 'CH': 'rust', 'B3': 'grey', 'B4': 'sand'}[f['id'][:2]]; v2 = [(x * 1.006, y, z + .012) for x, y, z in vs[int(r * .10) * k:(int(r * .42) + 1) * k]]; rr = len(v2) // k; p._add(v2, [(j * k + i, j * k + i + 1, (j + 1) * k + i + 1, (j + 1) * k + i) for j in range(rr - 1) for i in range(k - 1)], th, True)
    np_ = 2 if w > 1.4 else 1
    for lay, (mm, dy, sz, an) in enumerate((('linen', -.36, 1, -52), (m if m != 'cream' else 'sand', -.52, .82, -46))):
        for i in range(np_): x = (i - (np_ - 1) / 2) * w / 2 * (1 if np_ == 2 else 0); hw = (w / np_ / 2 - .05) * sz; p.Q(-hw, -.075, -.23 * sz, hw, .075, .23 * sz, mm, .07, .055, Matrix.Translation((x, b + dy + .1, .72)) @ Matrix.Rotation(math.radians(an + 20), 4, 'X'))
@K('shower')
def _(p, w, d, h, f):
    b = d / 2; p.B(-w / 2, -b, 0, w / 2, b, .02, 'tile', 0); p.B(-w / 2, b - .012, 0, w / 2, b, 2.68, 'stone', 0)
    s = -1 if f['id'] == 'EN-S' else 0
    if s: p.B(-w / 2, -b, 0, -w / 2 + .012, b, 2.68, 'stone', 0); p.B(w / 2 - .01, -b, .02, w / 2, b, h, 'glass_int', 0); p.B(w / 2 - .02, -b, 0, w / 2 + .01, b, .03, 'metal', 0)
    p.B(-w / 2, -b, .02, w / 2 - .7, -b + .01, h, 'glass_int', 0); p.B(-w / 2, -b - .01, 0, w / 2 - .7, -b + .02, .03, 'metal', 0); p.B(-w / 2, -b - .005, h - .02, w / 2 - .7, -b + .015, h, 'metal', 0)
    x = -.1; p.T((x, b - .012, 2.1), (x, b - .40, 2.1), .012, 'brass'); p.C(x, b - .40, 2.06, 2.085, .13, 'brass', n=32); p.C(x + .3, b - .05, .9, 1.7, .01, 'brass'); p.B(x + .27, b - .04, 1.05, x + .33, b - .01, 1.2, 'brass', .005); p.B(-w / 2 + .012, b - .35, .45, -w / 2 + .5, b - .012, .5, 'stone', .003)
@K('bath_free')
def _(p, w, d, h, f):
    T = Matrix.Diagonal((w / 2, d / 2, 1, 1)); p.L([(0, .0), (.70, 0), (.80, .05), (.93, .35), (1.0, h - .01), (.985, h), (.93, h), (.90, h - .05), (.80, .20), (.60, .12), (0, .11)], 0, 0, 'ceramic', 48, T); p.C(-w / 2 - .12, .35, 0, .95, .016, 'brass'); p.T((-w / 2 - .12, .35, .94), (-w / 2 + .10, .35, .94), .013, 'brass'); p.C(-w / 2 + .10, .35, .88, .945, .013, 'brass'); p.B(-w / 2 - .02, -.35, h, w / 2 + .02, -.18, h + .02, 'walnut', .004)
@K('bath_built')
def _(p, w, d, h, f):
    x, y = w / 2, d / 2; p.B(-x, -y, 0, x, -y + .05, h, 'tile', .003)
    for q in ((-x, -y, x, -y + .09), (-x, y - .07, x, y), (-x, -y, -x + .1, y), (x - .1, -y, x, y)): p.B(q[0], q[1], h - .04, q[2], q[3], h, 'ceramic', .012)
    p.Q(-x + .08, -y + .07, .10, x - .08, y - .05, .16, 'ceramic', .03, 0)
    for q in ((-x + .06, -y + .07, x - .06, -y + .09), (-x + .06, y - .07, x - .06, y - .05), (-x + .08, -y + .08, -x + .10, y - .05), (x - .10, -y + .08, x - .08, y - .05)): p.B(q[0], q[1], .1, q[2], q[3], h - .02, 'ceramic', 0)
    p.B(-x, y - .01, h, x, y, 1.30, 'tile', 0); p.B(-x, -y + .02, h, -x + .8, -y + .03, h + 1.45, 'glass_int', 0); p.T((-x + .02, 0, h + .12), (-x + .18, 0, h + .12), .016, 'brass'); p.C(-x + .1, .1, 1.1, 2.05, .009, 'brass'); p.C(-x + .2, .1, 2.02, 2.04, .1, 'brass')
@K('desk')
def _(p, w, d, h, f):
    p.B(-w / 2, -d / 2, h - .03, w / 2, d / 2, h, 'oakv', .005); legs(p, w, d, 0, h - .03, .018, 'black', .05, 1); p.B(-w / 2 + .05, -d / 2 + .03, h - .13, -w / 2 + .5, d / 2 - .03, h - .03, 'oakv', .003); lamp(p, w / 2 - .2, .1, h); p.B(-.3, -.05, h, 0, .15, h + .025, 'b2', .003); [p.B(-w / 2 + .06 + i * .035, .05, h, -w / 2 + .09 + i * .035, .22, h + .2 + .02 * (i % 3), ('b1', 'b3', 'b4', 'paper')[i % 4], .002) for i in range(5)]
@K('art')
def _(p, w, d, h, f):
    p.B(-w / 2, -d / 2, 0, w / 2, d / 2, h, 'oakv', .003); p.B(-w / 2 + .03, -d / 2 - .002, .03, w / 2 - .03, -d / 2, h - .03, 'paper', 0)
    for i, (a, b, m) in enumerate(((.12, .30, 'b3'), (.30, .40, 'rust'), (.40, .47, 'b2'))): p.B(-w / 2 + .12, -d / 2 - .003 - i * .0005, a * h, w / 2 - .12, -d / 2 - .002, b * h, m, 0)
    p.C(0, 0, 0, .001, .09, 'toy', n=30, T=Matrix.Translation((w * .16, -d / 2 - .002, h * .66)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
@K('platform')
def _(p, w, d, h, f): p.B(-w / 2, -d / 2, 0, w / 2, d / 2, h, 'oakv', .006); p.B(-w / 2 + .02, -d / 2 + .004, .02, w / 2 - .02, -d / 2 - .001, .035, 'emis', 0)
@K('cross')
def _(p, w, d, h, f):
    t = .085 * w / .78 + .01; b = d / 2; p.B(-t / 2, -b, 0, t / 2, b - .01, h, 'walnut', .003); p.B(-w / 2, -b, h * .64, w / 2, b - .01, h * .64 + t, 'walnut', .003)
    if w > .5: p.B(-t * .3, b - .01, .02, t * .3, b, h - .02, 'emis', 0); p.B(-w / 2 + .02, b - .01, h * .64 + t * .25, w / 2 - .02, b, h * .64 + t * .75, 'emis', 0)
@K('lectern')
def _(p, w, d, h, f): p.B(-.16, -.1, 0, .16, .1, h - .10, 'walnut', .006); p.B(-w / 2 + .05, -d / 2 + .04, 0, w / 2 - .05, d / 2 - .04, .03, 'walnut', .006); p.B(-w / 2, -d / 2, -.02, w / 2, d / 2, .015, 'walnut', .005, Matrix.Translation((0, 0, h - .07)) @ Matrix.Rotation(math.radians(-14), 4, 'X')); p.B(-.17, -.12, .015, .17, .12, .045, 'black', .004, Matrix.Translation((0, 0, h - .07)) @ Matrix.Rotation(math.radians(-14), 4, 'X')); p.B(-.16, -.115, .045, .16, .115, .05, 'paper', .0, Matrix.Translation((0, 0, h - .07)) @ Matrix.Rotation(math.radians(-14), 4, 'X'))
@K('keyboard')
def _(p, w, d, h, f):
    z = .78; b = d / 2; p.B(-w / 2, -b, z, w / 2, b, z + .085, 'black', .012); n = 45 if not GLB else 22; k0, k1 = -w / 2 + .10, w / 2 - .02; kw = (k1 - k0) / n      # player sits at +y? keys face the player (front)
    for i in range(n): p.B(k0 + i * kw + .0006, -b + .012, z + .075, k0 + (i + 1) * kw - .0006, -b + .155, z + .094, 'keys', .001)
    for i in range(n):
        if i % 7 not in (2, 6): p.B(k0 + (i + 1) * kw - kw * .28, -b + .06, z + .094, k0 + (i + 1) * kw + kw * .28, -b + .155, z + .104, 'black', .001)
    p.B(-.12, .02, z + .085, .10, .11, z + .088, 'emis_scr', 0); [p.C(-w / 2 + .14 + i * .045, .06, z + .085, z + .10, .011, 'steel', n=12) for i in range(4)]; [p.B(.16 + i * .035, .04, z + .085, .185 + i * .035, .06, z + .09, ('b1', 'cab')[i % 2], 0) for i in range(8)]
    for s in (-1, 1): p.T((s * w * .36, -.16, 0), (-s * w * .02, .16, z), .014, 'black', 8); p.T((s * w * .36, .16, 0), (-s * w * .02, -.16, z), .014, 'black', 8)
@K('stack_chair', 'outdoor_chair')
def _(p, w, d, h, f):
    o = f['kind'] == 'outdoor_chair'; m = 'sand'; fr = 'black' if o else 'oakv'
    if o: p.shell([(-d / 2 + .03, .44), (0, .43), (d / 2 - .12, .425), (d / 2 - .05, .50), (d / 2 - .02, .65), (d / 2, h)], w - .06, .012, 'black', curve=.03); p.Q(-w / 2 + .05, -d / 2 + .04, .44, w / 2 - .05, d / 2 - .12, .49, 'linen', .02, .006)
    else: p.Q(-w / 2 + .02, -d / 2 + .03, .425, w / 2 - .02, d / 2 - .09, .485, m, .025, .012); p.Q(-w / 2 + .03, d / 2 - .09, .56, w / 2 - .03, d / 2 - .045, h + .01, m, .02, .012, rx(-8, d / 2 - .06, .55))
    for s in (-1, 1): x = s * (w / 2 - .02); p.T((x, -d / 2 + .06, .44), (x, -d / 2 + .03, 0), .0125, fr); p.T((x, d / 2 - .10, 0), (x, d / 2 - .09, .44), .0125, fr); p.T((x, d / 2 - .09, .44), (x, d / 2 - .015, h - .03), .0125, fr); p.T((x, -d / 2 + .06, .43), (x, d / 2 - .09, .43), .011, fr)
    for y in (-d / 2 + .06, d / 2 - .09): p.T((-w / 2 + .02, y, .425), (w / 2 - .02, y, .425), .010, fr)
@K('chair_stack')
def _(p, w, d, h, f):
    for x in (-.22, .22):
        for i in range(5): z = i * .09; p.Q(x - .2, -.2, .42 + z, x + .2, .16, .47 + z, 'sand', .02, .005); [p.T((x + s * .2, -.2, 0 if i == 0 else .4 + z), (x + s * .2, -.2, .44 + z), .012, 'oakv', 6) for s in (-1, 1)]; p.Q(x - .19, .16, .58 + z, x + .19, .20, .84 + z, 'sand', .02, .005); [p.T((x + s * .2, .18, 0 if i == 0 else .4 + z), (x + s * .2, .2, .84 + z), .012, 'oakv', 6) for s in (-1, 1)]
@K('camera_mount')
def _(p, w, d, h, f): p.B(-.04, .06, .1, .04, .1, .2, 'black', .004); p.T((0, .08, .15), (0, -.03, .15), .012, 'black'); p.B(-.075, -.09, .10, .075, .01, .21, 'black', .012); p.C(0, 0, 0, .10, .04, 'screen', n=24, T=Matrix.Translation((0, -.09, .155)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
@K('coat_wall')
def _(p, w, d, h, f):
    b = d / 2; p.B(-w / 2, b - .02, 0, w / 2, b, h, 'acslat', 0); p.B(-w / 2, -b, .40, w / 2, b - .02, .44, 'oakv', .004); p.B(-w / 2, -b + .05, 1.80, w / 2, b - .02, 1.83, 'oakv', .003); p.T((-w / 2, 0, 1.72), (w / 2, 0, 1.72), .012, 'black'); p.B(-w / 2, -b + .03, .14, w / 2, b - .02, .16, 'oakv', .002)
    for i in range(6): x = -w / 2 + .15 + i * .22; p.Q(x, -.13, .85, x + .10, .13, 1.66, random.choice(['b5', 'blue', 'rust', 'grey', 'sand']), .04, .01)
    [p.B(-w / 2 + .08 + i * .3, -.12, z, -w / 2 + .20 + i * .3, .12, z + .09, random.choice(['b5', 'leather', 'black']), .03) for i in range(5) for z in (0.0, .16)]
@K('mic_stand')
def _(p, w, d, h, f):
    p.C(0, 0, 0, .02, .16, 'black', n=32); p.C(0, 0, 0, 1.35, .010, 'black'); p.T((0, .0, 1.35), (0, .16, 1.45), .008, 'black'); p.C(0, 0, 0, .09, .027, 'black', n=20, T=Matrix.Translation((0, .14, 1.45)) @ Matrix.Rotation(math.radians(-90), 4, 'X')); p.C(0, 0, .09, .16, .030, 'felt', .026, 20, Matrix.Translation((0, .14, 1.45)) @ Matrix.Rotation(math.radians(-90), 4, 'X'))
    p.C(0, 0, 0, .006, .085, 'black', n=36, T=Matrix.Translation((0, .37, 1.46)) @ Matrix.Rotation(math.pi / 2, 4, 'X')); p.T((0, .02, 1.30), (.05, .36, 1.38), .004, 'black', 6); p.T((0, .16, 1.42), (.02, .02, .8), .004, 'black', 6)
@K('metal_stool')
def _(p, w, d, h, f): p.C(0, 0, h - .05, h, .17, 'leather', n=32); [p.T((.12 * math.cos(a), .12 * math.sin(a), h - .05), (.18 * math.cos(a), .18 * math.sin(a), 0), .011, 'black') for a in (.8, 2.37, 3.94, 5.5)]
@K('music_stand')
def _(p, w, d, h, f): p.C(0, 0, .15, h, .009, 'black'); [p.T((0, 0, .25), (.2 * math.cos(a), .2 * math.sin(a), 0), .008, 'black', 8) for a in (0, 2.1, 4.2)]; T = Matrix.Translation((0, 0, h)) @ Matrix.Rotation(math.radians(20), 4, 'X'); p.B(-.23, -.006, -.12, .23, .006, .2, 'black', .003, T); p.B(-.15, .006, -.1, .15, .009, .16, 'paper', 0, T)
@K('studio_desk')
def _(p, w, d, h, f):
    # rot 180: front (-y) faces north toward the engineer
    p.B(-w / 2, -d / 2, h - .035, w / 2, d / 2, h, 'walnut', .006); [p.B(s * w / 2, -d / 2 + .05, 0, s * (w / 2 - .035), d / 2 - .03, h - .035, 'walnut', .004) for s in (-1, 1)]; p.B(-.85, .10, h + .10, .85, d / 2 - .02, h + .13, 'walnut', .004); [p.B(x - .015, .12, h, x + .015, d / 2 - .04, h + .1, 'black', 0) for x in (-.8, 0, .8)]
    for s in (-1, 1):
        T = Matrix.Translation((s * .72, .22, h + .13)) @ Matrix.Rotation(s * math.radians(-26), 4, 'Z'); p.B(-.125, -.13, .0, .125, .13, .39, 'black', .008, T); C = lambda r, z, m, y, t: p.C(0, 0, 0, t, r, m, n=32, T=T @ Matrix.Translation((0, y, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X')); C(.095, .135, 'cabdark', -.13, .004); C(.082, .135, 'keys', -.133, .004); C(.028, .135, 'keys', -.136, .012); C(.05, .30, 'black', -.13, .006); C(.018, .30, 'steel', -.134, .006)
        T2 = Matrix.Translation((s * .29, .20, h + .15)) @ Matrix.Rotation(s * math.radians(-8), 4, 'Z'); p.B(-.275, -.012, .03, .275, .012, .37, 'black', .005, T2); p.B(-.268, -.014, .037, .268, -.012, .363, 'emis_scr', 0, T2)
        for k in range(5): p.B(-.23, -.0155, .07 + k * .055, -.23 + .1 + .3 * abs(math.sin(k * 2.1 + s)), -.0145, .105 + k * .055, ('toy', 'b4', 'b2', 'b1', 'b3')[k], 0, T2)
    p.B(-.24, .14, h + .002, .24, .36, h + .046, 'b1', .003); [p.C(0, 0, 0, .012, .009, 'black', n=12, T=Matrix.Translation((-.2 + i * .045, .14, h + .024)) @ Matrix.Rotation(math.pi / 2, 4, 'X')) for i in range(9)]
    p.B(-.24, -.28, h, .20, -.14, h + .015, 'black', .004); p.B(.27, -.27, h, .33, -.17, h + .03, 'black', .012); p.B(-.75, -.32, h, -.45, -.10, h + .03, 'black', .005)
    for i in range(6): p.C(-.71 + i * .045, -.16, h + .03, h + .045, .010, 'steel', n=10)
@K('tripod_camera')
def _(p, w, d, h, f): p.C(0, 0, .7, h - .13, .014, 'black'); [p.T((0, 0, 1.0), (.33 * math.cos(a), .33 * math.sin(a), 0), .013, 'black', 8) for a in (.5, 2.6, 4.7)]; p.B(-.07, -.05, h - .12, .07, .03, h - .02, 'black', .012); p.B(-.03, -.03, h - .02, .03, .02, h + .01, 'black', .008); p.C(0, 0, 0, .10, .036, 'screen', n=28, T=Matrix.Translation((0, -.05, h - .07)) @ Matrix.Rotation(math.pi / 2, 4, 'X'))
@K('softbox')
def _(p, w, d, h, f): p.C(0, 0, .5, h - .25, .012, 'black'); [p.T((0, 0, .7), (.35 * math.cos(a), .35 * math.sin(a), 0), .011, 'black', 8) for a in (.3, 2.4, 4.5)]; T = Matrix.Translation((0, 0, h - .2)) @ Matrix.Rotation(math.radians(18), 4, 'X'); p.B(-.27, -.16, -.27, .27, -.15, .27, 'emis_cool', 0, T); p.B(-.28, -.15, -.28, .28, -.12, .28, 'black', .004, T); p.B(-.10, -.12, -.10, .10, .08, .10, 'black', .02, T)
@K('cafe_table')
def _(p, w, d, h, f): p.C(0, 0, h - .03, h, w / 2, 'walnut', n=40); p.C(0, 0, .02, h - .03, .03, 'black'); p.C(0, 0, 0, .02, .2, 'black', n=30); return [('ceramic_vase_03', dict(dz=h, s=.6))]
@K('water_tank')
def _(p, w, d, h, f): p.C(0, 0, .08, h, w / 2 - .01, 'cab', n=36); p.C(0, 0, h, h + .03, w / 2 - .04, 'cabdark', n=36); [p.C(x, 0, h, 2.6, .014, 'brass') for x in (-.12, .12)]
@K('mech_panel')
def _(p, w, d, h, f): p.B(-w / 2, -d / 2, 0, w / 2, d / 2, h, 'cabdark', .005); p.B(-w / 2 + .1, -d / 2 - .01, .1, w / 2 - .1, -d / 2, h - .1, 'b5', .003)
@K('outdoor_table')
def _(p, w, d, h, f): p.B(-w / 2, -d / 2, h - .035, w / 2, d / 2, h, 'deck', .006); [p.B(sx * (w / 2 - .06) - .025, sy * (d / 2 - .06) - .025, 0, sx * (w / 2 - .06) + .025, sy * (d / 2 - .06) + .025, h - .035, 'black', .003) for sx in (-1, 1) for sy in (-1, 1)]; return [('wooden_bowl_01', dict(dz=h))]
@K('outdoor_arm')
def _(p, w, d, h, f):
    [p.T((sx * (w / 2 - .02), sy * (d / 2 - .06), 0), (sx * (w / 2 - .02), sy * (d / 2 - .06), .58), .018, 'deck', 8) for sx in (-1, 1) for sy in (-1, 1)]; [p.B(s * w / 2 - s * .06, -d / 2, .57, s * w / 2, d / 2, .60, 'deck', .006) for s in (-1, 1)]; p.B(-w / 2 + .03, -d / 2 + .05, .25, w / 2 - .03, d / 2 - .05, .28, 'deck', .004); p.Q(-w / 2 + .07, -d / 2, .28, w / 2 - .07, d / 2 - .15, .42, 'sand', .04, .02); p.Q(-w / 2 + .07, d / 2 - .22, .40, w / 2 - .07, d / 2 - .06, h + .06, 'sand', .05, .03, rx(-12, d / 2 - .15, .4))
@K('fire_bowl')
def _(p, w, d, h, f): p.L([(0, 0), (.28, 0), (.44, .22), (.475, h - .02), (.47, h), (.42, h), (.40, h - .08), (0, h - .10)], 0, 0, 'metal', 48); [p.T((.22 * math.cos(a), .22 * math.sin(a), h - .07), (-.18 * math.cos(a + .5), -.18 * math.sin(a + .5), h + .03), .04, 'bark', 9) for a in (0, 1.1, 2.3)]; p.C(0, 0, h - .10, h - .06, .2, 'emis_fire', n=16) if not GLB else None
@K('play_frame')
def _(p, w, d, h, f):
    m = 'soffit'
    for x in (-w / 2, -w / 2 + 1.2):
        for y in (-.6, .6): p.B(x - .045, y - .045, 0, x + .045, y + .045, h, m, .006)
    p.B(-w / 2 - .04, -.64, 1.15, -w / 2 + 1.24, .64, 1.20, m, .004); [p.B(-w / 2 - .04 + 0 * i, y - .02, 1.3 + i * .16, -w / 2 + 1.24, y + .02, 1.4 + i * .16, m, .003) for y in (-.6, .6) for i in range(3)]; p.B(-w / 2 + .1, -.68, 0, -w / 2 + .14, -.62, 1.2, m, 0); [p.T((-w / 2 + .1, -.65 - (1.15 - z) * .35, z), (-w / 2 + .75, -.65 - (1.15 - z) * .35, z), .018, m, 8) for z in (.25, .5, .75, 1.0)]; [p.T((x, -.65, 1.18), (x, -1.07, 0), .025, m, 8) for x in (-w / 2 + .1, -w / 2 + .75)]
    p.B(-w / 2 + 1.2, -.05, h - .1, w / 2, .05, h, m, .006); [p.T((w / 2, s * .02, h - .05), (w / 2 + .05, s * .8, 0), .045, m, 10) for s in (-1, 1)]
    for x in (.05, .95): [p.T((x + s * .2, 0, h - .1), (x + s * .2, 0, .5), .006, 'black', 6) for s in (-1, 1)]; p.B(x - .23, -.09, .46, x + .23, .09, .5, 'black', .01)
    roof = [(-w / 2 - .15, -.75, h - .1), (-w / 2 + 1.35, -.75, h - .1), (-w / 2 + 1.35, 0, h + .35), (-w / 2 - .15, 0, h + .35), (-w / 2 + 1.35, .75, h - .1), (-w / 2 - .15, .75, h - .1)]; p._add(roof, [(0, 1, 2, 3), (3, 2, 4, 5)], 'metal'); p._add([(x, y, z - .02) for x, y, z in roof], [(3, 2, 1, 0), (5, 4, 2, 3)], 'metal')
@K('acoustic_panel')
def _(p, w, d, h, f): p.Q(-w / 2, -d / 2 + .0, 0, w / 2, d / 2 - .02, h, 'green' if f['id'] == 'AT-11' else 'felt2', .02, .0); p.B(-w / 2 + .1, d / 2 - .02, .1, w / 2 - .1, d / 2, h - .1, 'black', 0)
@K('diffuser')
def _(p, w, d, h, f):
    s = [0, 1, 4, 2, 2, 4, 1]; n = int(w / .075); p.B(-w / 2, d / 2 - .015, 0, w / 2, d / 2, h, 'oakv', 0); [p.B(-w / 2 + i * w / n, d / 2 - .015 - .035 - s[i % 7] * .03, 0, -w / 2 + (i + .92) * w / n, d / 2 - .015, h, 'oakv', .001) for i in range(n)]
@K('bass_trap')
def _(p, w, d, h, f): p.B(-w / 2, -d / 2, 0, w / 2, d / 2, h, 'felt', .012)
@K('cloud')
def _(p, w, d, h, f): p.B(-w / 2, -d / 2, 0, w / 2, d / 2, h * .8, 'felt2', .012); [p.C(x * w * .4, y * d * .4, h * .8, .25, .003, 'black', n=6) for x in (-1, 1) for y in (-1, 1)]; p.B(-w / 2 + .08, -d / 2 - .001, h * .3, w / 2 - .08, -d / 2 + .01, h * .5, 'emis', 0)
@K('slat_panel')
def _(p, w, d, h, f): n = int(w / .045); p.B(-w / 2, d / 2 - .02, 0, w / 2, d / 2, h, 'felt', 0); [p.B(-w / 2 + i * w / n, -d / 2 + .01, 0, -w / 2 + i * w / n + .027, d / 2 - .02, h, 'oakv', 0) for i in range(n)]
@K('curtain')
def _(p, w, d, h, f):
    n = 50 if not GLB else 18; vs = []
    for i in range(n + 1): x = -w / 2 + w * i / n; y = math.sin(i / n * math.pi * 2 * 5.5) * .04; vs += [(x, y, .01), (x, y * .8, h)]
    p._add(vs, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(n)], 'curtain', True)
