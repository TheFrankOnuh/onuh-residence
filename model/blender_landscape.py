# trees with separate foliage (hidden in winter), hedges, planting beds, lawn tufts
def tree_mesh(seed, H_, leaves):
    rnd = random.Random(seed); b = Part(); L = Part(); tips = []
    def br(a, d, ln, r, lv):
        n = 3 if lv < 2 else 2; pts = [a]; dr = d.copy()
        for i in range(n): dr = (dr + Vector((rnd.uniform(-.16, .16), rnd.uniform(-.16, .16), .05 if lv else 0))).normalized(); q = pts[-1] + dr * ln / n; b.T(pts[-1], q, r * (1 - .3 * i / n), 'bark', (6 if lv < 2 else 3) if GLB else 8 if lv < 2 else 5, r * (1 - .3 * (i + 1) / n)); pts.append(q)
        if lv >= 4: tips.append((pts[-1], dr)); tips.append((pts[1], dr)); return
        k = [6, 4, 4, 3][lv]
        for j in range(k):
            t = 1 if j < 1 else rnd.uniform(.45, 1); s = pts[-1] if t == 1 else pts[1 + int(t > .75)]; an = j * 2.4 + rnd.uniform(-.4, .4); sp = [.62, .75, .85, .9][lv]; sd = Vector((math.cos(an), math.sin(an), 0)); nd = (dr * (1 if j else 1.6) + sd * sp + Vector((0, 0, .18))).normalized(); br(s, nd, ln * rnd.uniform(.58, .76), r * (.62 if j == 0 else .48), lv + 1)
    br(Vector((0, 0, -.1)), Vector((0, 0, 1)), H_ * .33, H_ * .018, 0)
    for (q, d) in tips:
        for _ in range(leaves):
            c = q + Vector((rnd.gauss(0, .16), rnd.gauss(0, .16), rnd.gauss(0, .13))) * (H_ / 7); u = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.7, .3))).normalized(); v = u.cross(Vector((rnd.uniform(-.4, .4), rnd.uniform(-.4, .4), 1))).normalized(); s = rnd.uniform(.032, .055) * (H_ / 7) * (3.4 if GLB else 1)
            L._add([c, c + u * s + v * s * .42, c + u * s * 2, c + u * s - v * s * .42], [(0, 1, 2, 3)], 'leaf%d' % (rnd.random() < .4))
    return b, L
for i, c in enumerate(((.085, .16, .035), (.13, .21, .045))):
    m = bpy.data.materials.new(f'leaf{i}'); m.use_nodes = True; MATS[f'leaf{i}'] = m; P[f'leaf{i}'] = (None, 1, c, .55); t = m.node_tree; bs = t.nodes['Principled BSDF']; bs.inputs['Base Color'].default_value = (*c, 1); bs.inputs['Roughness'].default_value = .55
    if not GLB: tl = t.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value = (c[0] * 1.6, c[1] * 1.6, c[2], 1); mx = t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .4; t.links.new(bs.outputs[0], mx.inputs[1]); t.links.new(tl.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], t.nodes['Material Output'].inputs[0])
    else: m.use_backface_culling = False
TM = []
for sd in (3, 11, 23): b, l = tree_mesh(sd, 7, 3 if GLB else 30); TM.append((b.done('TreeTrunk%d' % sd, 'tmp', Matrix()), l.done('TreeLeaves%d' % sd, 'tmp', Matrix())))
for i, (x, y, h, k) in enumerate(H['trees']):
    a, l = TM[i % 3]; M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(i * 1.9, 4, 'Z') @ Matrix.Scale(h / 7, 4)
    for s, c, ct in ((a, LV['S'], 'tree'), (l, '4 Site foliage', 'foliage')): o = bpy.data.objects.new(f'{ct} {i}', s.data); coll(c).objects.link(o); o.matrix_world = M; o['cat'] = ct; o['lv'] = 'S'
for a, l in TM: bpy.data.objects.remove(a); bpy.data.objects.remove(l)
sc.collection.children.unlink(cols['tmp']); del cols['tmp']
# shrubs: rounded leaf masses, grasses
def shrub(seed, r, h, n):
    rnd = random.Random(seed); L = Part()
    for _ in range(n):
        a, e = rnd.uniform(0, 6.283), math.asin(rnd.uniform(-.1, 1)); q = rnd.uniform(.72, 1); c = Vector((math.cos(a) * math.cos(e) * r * q, math.sin(a) * math.cos(e) * r * q, h * .5 + math.sin(e) * h * .5 * q)); u = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-.2, 1))).normalized(); v = u.cross(Vector((.3, .1, 1))).normalized(); s = rnd.uniform(.018, .034) * (3 if GLB else 1); L._add([c, c + u * s + v * s * .5, c + u * s * 2.2, c + u * s - v * s * .5], [(0, 1, 2, 3)], 'hedge' if rnd.random() < .6 else 'leaf0')
    return L.done('Shrub%d' % seed, '4 Site foliage', Matrix(), cat='foliage', lv='S').data
def tuft(seed, h, sp, n, m='grassb'):
    rnd = random.Random(seed); L = Part()
    for _ in range(n): a = rnd.uniform(0, 6.283); r = rnd.uniform(0, sp); b = Vector((math.cos(a) * r * .5, math.sin(a) * r * .5, 0)); hh = h * rnd.uniform(.6, 1); ln = Vector((math.cos(a), math.sin(a), 0)) * hh * rnd.uniform(.1, .7); w = Vector((-math.sin(a), math.cos(a), 0)) * h * .016; L._add([b - w, b + w, b + ln * .4 + w * .8 + Vector((0, 0, hh * .6)), b + ln * .4 - w * .8 + Vector((0, 0, hh * .6)), b + ln + Vector((0, 0, hh))], [(0, 1, 2, 3), (3, 2, 4)], m)
    return L
P['grassb'] = (None, 1, (.10, .17, .035), .6); P['fescue'] = (None, 1, (.33, .30, .16), .7)
SM = [shrub(1, .38, .62, 500 if GLB else 5200), shrub(2, .30, .5, 400 if GLB else 4200)]; [bpy.data.objects.remove(o) for o in list(coll('4 Site foliage').objects) if o.name.startswith('Shrub')]
FT = tuft(5, .75, .14, 40 if GLB else 170, 'fescue').done('Fescue', '4 Site foliage', Matrix()); ft = FT.data; bpy.data.objects.remove(FT); k = 0
def put(me, x, y, z, s, rot, cat='foliage', c='4 Site foliage'):
    global k; o = bpy.data.objects.new(f'planting {k}', me); k += 1; coll(c).objects.link(o); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Scale(s, 4); o['cat'] = cat; o['lv'] = 'S'
for id_, x0, y0, x1, y1 in H['beds']:
    p = Part(); p.B(x0, y0, -.02, x1, y1, .05, 'soil', 0); p.done('Bed ' + id_, LV['S'], Matrix(), id=id_, cat='bed', lv='S'); w, d = x1 - x0, y1 - y0; st = .62; nx, ny = max(1, int(w / st)), max(1, int(d / st))
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + (i + .5) * w / nx + random.uniform(-.06, .06), y0 + (j + .5) * d / ny + random.uniform(-.06, .06); q = (i + j) % 3
            if id_ in ('BD-2', 'BD-3'): put(ft, x, y, .04, random.uniform(.75, 1.0), random.random() * 6)
            elif q == 0 or id_ == 'BD-1' and j == ny - 1: put(ft, x, y, .04, random.uniform(.7, 1.05), random.random() * 6)
            else: put(SM[q - 1], x, y, .02, random.uniform(.85, 1.2) * (1.5 if id_ == 'BD-4' else 1), random.random() * 6)
for id_, x0, y0, x1, y1, sd in H['wells']:
    if sd == 'S': p = Part(); p.B(x0 + .22, y0 + .2, -.86, x1 - .22, y0 + .56, -.84, 'soil', 0); p.done('Well soil ' + id_, LV['S'], Matrix(), cat='bed', lv='S'); [put(ft if i % 2 else SM[1], x0 + .45 + i * .5, y0 + .38, -.86, .62, i) for i in range(int((x1 - x0 - .6) / .5))]
# play sand
a = H['play']; p = Part(); p.B(a[0], a[1], -.02, a[2], a[3], .03, 'gravel', 0); [p.B(*q, 'deck', .004) for q in ((a[0] - .08, a[1] - .08, -.02, a[2] + .08, a[1], .14), (a[0] - .08, a[3], -.02, a[2] + .08, a[3] + .08, .14), (a[0] - .08, a[1], -.02, a[0], a[3], .14), (a[2], a[1], -.02, a[2] + .08, a[3], .14))]; p.done('Play area', LV['S'], Matrix(), cat='play', lv='S')
if not GLB:                                                                              # distant context, render only
    lx, ly = H['lot']['x0'] + 9, H['lot']['y0'] + 18; me_ = bpy.data.meshes.new('Horizon ground'); me_.from_pydata([(lx + r_ * math.cos(i * math.pi / 32), ly + r_ * math.sin(i * math.pi / 32), -.3) for r_ in (22, 500) for i in range(64)], [], [(i, 64 + i, 64 + (i + 1) % 64, (i + 1) % 64) for i in range(64)]); g_ = bpy.data.objects.new('Horizon ground', me_); coll('4 Site').objects.link(g_); g_.data.materials.append(mat('hedge'))   # a ring: open at the lot so it never cuts the basement; g_['cat'] = 'context'
    src_t = [(o.data, o.name[:4]) for o in list(coll('4 Site').objects) + list(coll('4 Site foliage').objects) if o.name in [f'tree {i}' for i in range(3)] + [f'foliage {i}' for i in range(3)]]
    tr_ = [d for d, n in src_t if n == 'tree']; fo_ = [d for d, n in src_t if n == 'foli']
    for i in range(170):
        an_ = random.uniform(0, 6.283); R_ = random.uniform(48, 95); x, y = lx + math.cos(an_) * R_, ly + math.sin(an_) * R_ * .95; M = Matrix.Translation((x, y, -.3)) @ Matrix.Rotation(an_ * 9, 4, 'Z') @ Matrix.Scale(random.uniform(1.2, 1.9), 4)
        if 25 < y < 40: continue
        for d, c in ((tr_[i % 3], '4 Site'), (fo_[i % 3], '4 Site foliage')): o = bpy.data.objects.new(f'far {i}', d); coll(c).objects.link(o); o.matrix_world = M; o['cat'] = 'context'
if not GLB:                                                                              # lawn blades, instanced on vertices
    lx0, ly0, w, d = H['lot']['x0'], H['lot']['y0'], H['lot']['w'], H['lot']['d']; block = [(-2.1, 5.2, 14.1, 18.3), (-1.4, .8, 0, 4.6), (.5, -1.7, 4.55, 0), (4.5, -4.7, 8.7, 0), (9.2, -1.5, 13, 0), (13.7, .8, 14.9, 3.2), (0, 0, 13.8, 13.4)] + list(H['pave'].values()) + [tuple(b[1:]) for b in H['beds']] + [tuple(a)]
    pts = [[] for _ in range(5)]
    for _ in range(150000):
        x, y = lx0 + random.random() * w, ly0 + random.random() * d
        if not any(b[0] - .03 < x < b[2] + .03 and b[1] - .03 < y < b[3] + .03 for b in block): pts[random.randrange(5)].append((x, y, -.022))
    for _ in range(16000):
        x, y = lx0 - 4 + random.random() * (w + 8), ly0 + d + 1.65 + random.random() * 2.5; pts[random.randrange(5)].append((x, y, -.03))
    for i, q in enumerate(pts):
        me = bpy.data.meshes.new(f'lawnpts{i}'); me.from_pydata(q, [], []); e = bpy.data.objects.new(f'Lawn blades {i}', me); coll('4 Site grass').objects.link(e); t = tuft(40 + i, .055, .075, 26).done(f'Blade {i}', '4 Site grass', Matrix.Rotation(i * 1.3, 4, 'Z')); t.parent = e; e.instance_type = 'VERTS'
