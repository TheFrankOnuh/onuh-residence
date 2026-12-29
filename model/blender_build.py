"""house.json -> Blender scene (.blend) and GLB.  Run:  blender -b --factory-startup -P model/blender_build.py -- [--glb]"""
import bpy, bmesh, json, math, os, sys, random
from mathutils import Vector, Matrix
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H = json.load(open(ROOT + '/output/data/house.json'))
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; GLB = '--glb' in ARG
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; random.seed(4)
cols = {}
def coll(n):
    if n not in cols: cols[n] = bpy.data.collections.new(n); sc.collection.children.link(cols[n])
    return cols[n]
# ------------------------------------------------------------------ materials: (texture, tile m, tint, rough, metal, extra)
P = dict(
 paint=(None, 1, (.80, .775, .735), .75), ceiling=(None, 1, (.86, .85, .83), .85), brick=('brick', 2, None, None), stone=('stone', 2.4, None, None), plinth=('stone', 2.4, (.80, .80, .80), None),
 cedar=('cedar', 1.2, None, None), soffit=('soffit', 1.2, None, None), metal=(None, 1, (.045, .047, .05), .42, .6), seam=('seam', 1.8, None, .42, .5), oak=('oak', 2.4, None, None), tile=('tile', 1.2, None, None),
 carpet=('carpet', .6, (.80, .76, .70), None), concrete=('concrete', 3, None, None), stone_floor=('tile', 1.2, (.72, .70, .68), None), deck=('deck', 1.2, None, None), paver=('paver', 1.2, None, None), paver_dark=('paver_dark', 1.2, None, None),
 gravel=('S:gravel_floor_02', 1.5, None, None), grass=('grass', 1.6, None, None), asphalt=('S:asphalt_02', 3, None, None), snow=('S:snow_02', 3, None, None), walnut=('walnut', 1.1, None, None), oakv=('oakv', 1.1, None, None), acslat=('acslat', 1.2, None, None),
 cab=(None, 1, (.62, .585, .53), .45), cabdark=(None, 1, (.075, .085, .08), .45), quartz=('quartz', 1.8, None, None), black=(None, 1, (.02, .02, .021), .5), steel=(None, 1, (.62, .62, .61), .28, 1.0), brass=(None, 1, (.62, .43, .20), .3, 1.0),
 cream=('boucle', .35, (.83, .78, .70), None), grey=('weave', .30, (.42, .42, .41), None), green=('weave', .30, (.17, .22, .17), None), rust=('weave', .30, (.52, .24, .13), None), linen=('weave', .35, (.86, .84, .80), None), blue=('weave', .3, (.17, .25, .34), None), sand=('weave', .3, (.63, .54, .43), None),
 rugm=('carpet', .5, (.92, .87, .79), None), rugk=('carpet', .5, (.50, .60, .64), None), leather=('S:fabric_leather_02', .8, (.75, .62, .5), None), ceramic=(None, 1, (.87, .87, .86), .12), mirror=(None, 1, (.9, .9, .9), .02, 1.0), screen=(None, 1, (.012, .013, .016), .15),
 felt=('weave', .3, (.16, .165, .165), None), felt2=('weave', .3, (.50, .43, .34), None), paper=(None, 1, (.82, .80, .74), .8), curtain=('weave', .4, (.80, .76, .69), None), soil=(None, 1, (.05, .035, .025), .95), leaf=(None, 1, (.055, .12, .03), .6), bark=(None, 1, (.10, .075, .055), .9), hedge=(None, 1, (.04, .085, .025), .8),
 b1=(None, 1, (.45, .16, .10), .7), b2=(None, 1, (.10, .17, .25), .7), b3=(None, 1, (.62, .55, .40), .7), b4=(None, 1, (.12, .20, .14), .7), b5=(None, 1, (.30, .28, .26), .7), keys=(None, 1, (.85, .85, .83), .25), toy=(None, 1, (.72, .45, .12), .5))
GEN, SRC = ROOT + '/assets/tex/', ROOT + '/assets/src/'; MATS = {}
def img(path, data=False):
    i = bpy.data.images.load(path, check_existing=True)
    if data: i.colorspace_settings.name = 'Non-Color'
    if GLB and i.size[0] > 1024 and not i.get('sm'): i.scale(1024, 1024); i['sm'] = 1
    return i
def mat(n):
    if n in MATS: return MATS[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; MATS[n] = m
    if n in ('glass', 'glass_priv', 'glass_int'):
        if GLB:
            b.inputs['Base Color'].default_value = (.75, .85, .88, 1) if n != 'glass_priv' else (.9, .92, .92, 1); b.inputs['Alpha'].default_value = .18 if n != 'glass_priv' else .75; b.inputs['Roughness'].default_value = .03; m.surface_render_method = 'BLENDED'
            return m
        # architectural glass: light passes, reflections stay
        o = t.nodes['Material Output']; mx, tr, gl, lw = (t.nodes.new(k) for k in ('ShaderNodeMixShader', 'ShaderNodeBsdfTransparent', 'ShaderNodeBsdfGlossy', 'ShaderNodeFresnel'))
        tr.inputs[0].default_value = (.93, .96, .95, 1); gl.inputs['Roughness'].default_value = 0; lw.inputs[0].default_value = 1.35
        if n == 'glass_priv':
            df = t.nodes.new('ShaderNodeBsdfTranslucent'); df.inputs[0].default_value = (.92, .95, .95, 1); m2 = t.nodes.new('ShaderNodeMixShader'); m2.inputs[0].default_value = .85; t.links.new(tr.outputs[0], m2.inputs[1]); t.links.new(df.outputs[0], m2.inputs[2]); src_ = m2
        else: src_ = tr
        ge = t.nodes.new('ShaderNodeNewGeometry'); mu = t.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY_ADD'; mu.inputs[1].default_value = -1; mu.inputs[2].default_value = 1; t.links.new(ge.outputs['Backfacing'], mu.inputs[0]); m3 = t.nodes.new('ShaderNodeMath'); m3.operation = 'MULTIPLY'; t.links.new(lw.outputs[0], m3.inputs[0]); t.links.new(mu.outputs[0], m3.inputs[1])      # reflect at the front face only
        t.links.new(m3.outputs[0], mx.inputs[0]); t.links.new(src_.outputs[0], mx.inputs[1]); t.links.new(gl.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0]); return m
    if n.startswith('emis'):
        c = dict(emis=(1, .80, .58), emis_cool=(1, .93, .84), emis_fire=(1, .36, .08), emis_scr=(.35, .55, .8))[n]; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = dict(emis=6, emis_cool=6, emis_fire=9, emis_scr=.10)[n]; return m
    tex, tile, tint, rough, *mt = P[n]; b.inputs['Metallic'].default_value = mt[0] if mt else 0
    if rough is not None: b.inputs['Roughness'].default_value = rough
    if tex is None: b.inputs['Base Color'].default_value = (*tint, 1); return m
    d, tx = (SRC, tex[2:]) if tex.startswith('S:') else (GEN, tex); m['tile'] = tile
    c = t.nodes.new('ShaderNodeTexImage'); c.image = img(f'{d}{tx}_col.jpg')
    if tint:
        k = t.nodes.new('ShaderNodeMix'); k.data_type = 'RGBA'; k.blend_type = 'MULTIPLY'; k.inputs[0].default_value = 1; k.inputs[7].default_value = (*tint, 1); t.links.new(c.outputs[0], k.inputs[6]); t.links.new(k.outputs[2], b.inputs['Base Color'])
    else: t.links.new(c.outputs[0], b.inputs['Base Color'])
    nr = t.nodes.new('ShaderNodeTexImage'); nr.image = img(f'{d}{tx}_nor.jpg', True); nm = t.nodes.new('ShaderNodeNormalMap'); nm.inputs[0].default_value = .7; t.links.new(nr.outputs[0], nm.inputs[1]); t.links.new(nm.outputs[0], b.inputs['Normal'])
    if rough is None and not GLB: rg = t.nodes.new('ShaderNodeTexImage'); rg.image = img(f'{d}{tx}_rgh.jpg', True); t.links.new(rg.outputs[0], b.inputs['Roughness'])
    elif rough is None: b.inputs['Roughness'].default_value = dict(tile=.45, stone_floor=.5, oak=.45, quartz=.25, walnut=.45, oakv=.5).get(n, .85)
    if tx in ('boucle', 'weave', 'carpet'): b.inputs['Sheen Weight'].default_value = 0 if GLB else .25
    return m
def tile_of(n): return P[n][1] if n in P else 1
def uvmap(bm, mats, M=None):
    """true-scale box projection; pitched planes run up the slope"""
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal if M is None else (M.to_3x3() @ f.normal); s = tile_of(mats[f.material_index] if mats else '')
        for l in f.loops:
            p = l.vert.co if M is None else M @ l.vert.co; hl = max(math.hypot(n.x, n.y), 1e-6)
            if abs(n.z) > .995: u, v = p.y, p.x
            elif abs(n.z) > .5: tx, ty = -n.y / hl, n.x / hl; u = p.x * tx + p.y * ty; v = p.z / max(hl, .05)
            else: tx, ty = (-n.y / hl, n.x / hl); u = p.x * tx + p.y * ty; v = p.z
            if mats and mats[f.material_index] in ('grass', 'quartz', 'paver', 'tile'): u, v = (p.x, p.y) if abs(n.z) > .5 else (u, v)
            l[uv].uv = (u / s, v / s)
def finish(name, bm, mats, c, M=None, smooth=False, uvM=None, **props):
    uvmap(bm, mats, uvM); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for n in mats: me.materials.append(mat(n))
    o = bpy.data.objects.new(name, me); coll(c).objects.link(o)
    if M is not None: o.matrix_world = M
    for k, v in props.items(): o[k] = v
    return o
def frommesh(name, m, mats, c, **k):
    bm = bmesh.new(); vs = [bm.verts.new(v) for v in m['v']]
    for f, t in zip(m['f'], m['t']):
        try: q = bm.faces.new([vs[i] for i in f]); q.material_index = min(t, len(mats) - 1)
        except ValueError: pass
    bm.normal_update(); return finish(name, bm, mats, c, **k)
LV = dict(B='0 Basement', G='1 Ground', U='2 Upper', R='3 Roof', R1='3 Low roofs', S='4 Site')

# ------------------------------------------------------------------ part builder in local coordinates (front = -y)
class Part:
    def __init__(s): s.bm = bmesh.new(); s.mats = []
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def _add(s, vs, fs, m, smooth=False):
        v = [s.bm.verts.new(q) for q in vs]; i = s.mi(m); o = []
        for f in fs: q = s.bm.faces.new([v[a] for a in f]); q.material_index = i; q.smooth = smooth; o.append(q)
        return o
    def B(s, x0, y0, z0, x1, y1, z1, m, bv=.003, T=None):
        x0, x1 = sorted((x0, x1)); y0, y1 = sorted((y0, y1)); z0, z1 = sorted((z0, z1))
        vs = [Vector(q) for q in ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1))]
        if T: vs = [T @ v for v in vs]
        fs = s._add(vs, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m)
        bv = min(bv, .3 * min(x1 - x0, y1 - y0, z1 - z0))
        if bv > .0015 and not (GLB and bv < .008): bmesh.ops.bevel(s.bm, geom=list({e for f in fs for e in f.edges}), offset=bv, segments=1 if bv < .006 else 2, affect='EDGES', profile=.5, material=-1)
    def Q(s, x0, y0, z0, x1, y1, z1, m, r=.05, puff=.02, T=None):
        """upholstered cushion: rounded box with crowned faces"""
        n = 5 if GLB else 9; c = Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); h = Vector((abs(x1 - x0) / 2, abs(y1 - y0) / 2, abs(z1 - z0) / 2)); r = min(r, *(q * .98 for q in h)); ix = {}; vs = []
        def pt(a):
            k = tuple(round(q, 4) for q in a)
            if k not in ix:
                p = Vector((a[i] * h[i] for i in range(3))); q = Vector((max(-h[i] + r, min(h[i] - r, p[i])) for i in range(3))); d = p - q; p = q + d.normalized() * r if d.length > 1e-6 else p
                j = min(range(3), key=lambda i: h[i]); o = [i for i in range(3) if i != j]; p[j] += puff * a[j] * (1 - a[o[0]] ** 4) * (1 - a[o[1]] ** 4); p += c; ix[k] = len(vs); vs.append(T @ p if T else p)
            return ix[k]
        w = lambda i: math.copysign(abs(2 * i / n - 1) ** .7, 2 * i / n - 1); fs = []
        for ax in range(3):
            for sg in (-1, 1):
                for i in range(n):
                    for j in range(n):
                        def mk(a, b): q = [0, 0, 0]; q[ax] = sg; q[(ax + 1) % 3] = w(a); q[(ax + 2) % 3] = w(b); return pt(q)
                        f = [mk(i, j), mk(i + 1, j), mk(i + 1, j + 1), mk(i, j + 1)]; fs.append(f if sg > 0 else f[::-1])
        s._add(vs, [f for f in fs if len(set(f)) == 4], m, True)
    def C(s, x, y, z0, z1, r, m, r2=None, n=20, T=None, cap=True):
        n = max(min(n, 8), n // 2) if GLB else n; r2 = r if r2 is None else r2; vs = [Vector((x + q * math.cos(2 * math.pi * i / n), y + q * math.sin(2 * math.pi * i / n), z)) for q, z in ((r, z0), (r2, z1)) for i in range(n)]
        if T: vs = [T @ v for v in vs]
        s._add(vs, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], m, True)
        if cap: s._add([v.copy() for v in vs], [tuple(range(n))[::-1], tuple(range(n, 2 * n))], m)
    def T(s, a, b, r, m, n=10, r2=None):
        a, b = Vector(a), Vector(b); d = b - a; M = Matrix.Translation(a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); s.C(0, 0, 0, d.length, r, m, r2, n, M)
    def L(s, prof, x, y, m, n=28, T=None):
        """lathe: profile [(r,z)]"""
        n = 12 if GLB else n; vs = [Vector((x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), z)) for r, z in prof for i in range(n)]
        if T: vs = [T @ v for v in vs]
        s._add(vs, [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(prof) - 1) for i in range(n)], m, True)
    def shell(s, prof, w, th, m, x0=0, nseg=8, curve=.0):
        """curved seat shell: side profile [(y,z)] swept over width with a dish"""
        n = 5 if GLB else nseg; vs = []; k = len(prof)
        for sd in (0, 1):
            for i in range(n + 1):
                u = 2 * i / n - 1
                for y, z in prof: vs.append((x0 + u * w / 2, y - curve * u * u * (1 if z > .5 else 0), z + (curve * .5 * u * u if z <= .5 else 0) - sd * th))
        q = (n + 1) * k; fs = []
        for i in range(n):
            for j in range(k - 1): a, b = i * k + j, (i + 1) * k + j; fs += [(a, b, b + 1, a + 1), (q + a + 1, q + b + 1, q + b, q + a)]
        for i in range(n): fs += [((i + 1) * k, i * k, q + i * k, q + (i + 1) * k), (i * k + k - 1, (i + 1) * k + k - 1, q + (i + 1) * k + k - 1, q + i * k + k - 1)]
        for j in range(k - 1): fs += [(j, j + 1, q + j + 1, q + j), (n * k + j + 1, n * k + j, q + n * k + j, q + n * k + j + 1)]
        s._add(vs, fs, m, True)
    def done(s, name, c, M, **k): s.bm.normal_update(); return finish(name, s.bm, s.mats, c, M, uvM=k.pop('uvM', None), **k)
def rx(a, y=0, z=0): return Matrix.Translation((0, y, z)) @ Matrix.Rotation(math.radians(a), 4, 'X') @ Matrix.Translation((0, -y, -z))

exec(compile(open(ROOT + '/model/blender_furniture.py', encoding='utf8').read(), 'blender_furniture.py', 'exec'))

# ================================================================== BUILDING
for w in H['walls']:
    lv = w['level']; ext = w['mat'] or 'paint'
    inn = 'paint' if w['type'] != 'EXT-GAR' else 'concrete'
    if w['id'].startswith('B-F'): inn = 'paint'
    frommesh('Wall ' + w['id'], w['mesh'], [inn, ext], LV[lv], id=w['id'], cat='wall', lv=lv)
for s in H['solids']:
    m = s['mat']
    if s['id'] == 'R-HIP': m = 'seam'
    if s['cat'] == 'lawn' or m == 'grass': c = LV['S']
    else: c = LV[s['level']]
    ms = [m]; me = s['mesh']
    if s['id'] in ('R-FRONT', 'R-GUEST', 'R-PATIO'): pass
    o = frommesh('%s %s' % (s['cat'].title(), s['id']), me, ms, c, id=s['id'], cat=s['cat'], lv=s['level'])
def poly_floor(name, poly, z0, z1, m, c, **k):
    bm = bmesh.new(); vt = [bm.verts.new((x, y, z1)) for x, y in poly]; f = bm.faces.new(vt); f.normal_update()
    if f.normal.z < 0: f.normal_flip()
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, z1 - z0), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)]); 
    for v in bm.verts: v.co.z -= (z1 - z0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.normal_update(); return finish(name, bm, [m], c, **k)
from collections import defaultdict
for r in H['rooms']:
    if r['id'] in ('G-HALL', 'B-GST', 'B-STR', 'G-GAR'): continue
    poly_floor('Floor ' + r['id'], r['poly'], r['z'] - .02, r['z'], r['floor'], LV[r['level']], id=r['id'], cat='finish', lv=r['level'])
poly_floor('Floor G-HALL', [[4.25, 5.64], [9, 5.64], [9, 10.8], [6.55, 10.8], [6.55, 7.1], [4.25, 7.1]], .58, .6, 'oak', LV['G'], id='G-HALL', cat='finish', lv='G')
poly_floor('Floor B-STR', [[4.25, 7.1], [6.55, 7.1], [6.55, 10.8], [4.25, 10.8]], -2.52, -2.5, 'oak', LV['B'], id='B-STR', cat='finish', lv='B')
poly_floor('Floor B-GST', [[-1.4, 5.9], [0, 5.9], [0, 7.2], [-1.4, 7.2]], -2.52, -2.5, 'stone_floor', LV['B'], id='B-GST', cat='finish', lv='B')
RM = {r['id']: r for r in H['rooms']}
for o in H['openings']:
    if o['kind'] != 'window' and o['level'] in 'BG' + 'U' and o.get('style') != 'garage':
        l = [q for q in o['links'] if q in RM]; z = o['z0']
        x0, y0, x1, y1 = o['rect']
        if o['id'] == 'D-G02' or o['id'] == 'D-B01': continue
        poly_floor('Threshold ' + o['id'], [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], z - .02, z, RM[l[0]]['floor'], LV[o['level']], cat='finish', lv=o['level'])
    if o['kind'] == 'window' and o['level'] != 'R' and o['level'] in 'GU': # deep internal sill
        pass
# ------------------------------------------------------------------ windows and doors
WL = {w['id']: w for w in H['walls']}
def frame_axes(o):
    """matrix with local x along the wall, y through it (outside = +y), z up; origin at a0, wall centre"""
    x0, y0, x1, y1 = o['rect']; w = WL[o['wall']]; out = (w['out'] or ' ')[0]
    if o['axis'] == 'x':
        t = y1 - y0; M = Matrix.Translation((x0, (y0 + y1) / 2, 0)); 
        if out == 'S': M = Matrix.Translation((x1, (y0 + y1) / 2, 0)) @ Matrix.Rotation(math.pi, 4, 'Z')
    else:
        t = x1 - x0; M = Matrix.Translation(((x0 + x1) / 2, y1, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'Z')
        if out == 'W': M = Matrix.Translation(((x0 + x1) / 2, y0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'Z')
    return M, t
for o in H['openings']:
    M, t = frame_axes(o); W_, z0, z1 = o['w'], o['z0'], o['z1']; c = LV[o['level']]; st = o.get('style'); p = Part(); g = Part(); pr = dict(id=o['id'], cat='opening', lv=o['level'])
    ext = WL[o['wall']]['type'].startswith('EXT') or o['level'] == 'R'; f = .055; y = t / 2 - .16 if ext and t > .2 else 0
    if o['kind'] == 'opening':
        continue
    def pane(P_, xa, xb, za, zb, y_, m): P_.B(xa, y_ - .008, za, xb, y_ + .008, zb, m, 0)
    if o['kind'] == 'window':
        d = .045; fm = 'metal' if not o.get('studio') else 'black'
        p.B(0, y - d, z0, f, y + d, z1, fm); p.B(W_ - f, y - d, z0, W_, y + d, z1, fm); p.B(f, y - d, z0, W_ - f, y + d, z0 + f, fm); p.B(f, y - d, z1 - f, W_ - f, y + d, z1, fm)
        n = o.get('lites', 1); gl = 'glass_priv' if o.get('privacy') else 'glass'
        for i in range(1, n): xx = W_ * i / n; p.B(xx - .03, y - d, z0 + f, xx + .03, y + d, z1 - f, fm)
        pane(g, f, W_ - f, z0 + f, z1 - f, y, gl)
        if o.get('studio'): pane(g, f, W_ - f, z0 + f, z1 - f, .1, gl)
        if ext and o['level'] != 'R':
            for q in ((0, z0, .012, z1), (W_ - .012, z0, W_, z1), (.012, z1 - .012, W_ - .012, z1)): p.B(q[0], y + d, q[1], q[2], t / 2 + .032, q[3], 'metal', 0)
            p.B(-.0, y + d, z0 - .0, W_, t / 2 + .04, z0 + .025, 'metal')                  # outer sill
            p.B(.0, -t / 2 - .02, z0 - .0, W_, y - d, z0 + .022, 'oakv')                   # timber stool
        g.done('Glass ' + o['id'], c, M, **pr)
    elif st == 'slider':
        d = .05; p.B(0, y - .08, z0, f, y + .08, z1, 'metal'); p.B(W_ - f, y - .08, z0, W_, y + .08, z1, 'metal'); p.B(f, y - .08, z1 - f, W_ - f, y + .08, z1, 'metal'); p.B(f, y - .08, z0, W_ - f, y + .08, z0 + .02, 'metal')
        h = W_ / 2
        for k, (a, b, yy) in enumerate(((f, h + .03, y + .035), (h - .03, W_ - f, y - .035))):
            q = Part() if k == 1 else p; q2 = Part() if k == 1 else g
            q.B(a, yy - .025, z0 + .02, a + .06, yy + .025, z1 - f, 'metal'); q.B(b - .06, yy - .025, z0 + .02, b, yy + .025, z1 - f, 'metal'); q.B(a + .06, yy - .025, z0 + .02, b - .06, yy + .025, z0 + .09, 'metal'); q.B(a + .06, yy - .025, z1 - f - .06, b - .06, yy + .025, z1 - f, 'metal')
            pane(q2, a + .06, b - .06, z0 + .09, z1 - f - .06, yy, 'glass')
            if k == 1:
                dv = -(h - f - .02); v = M.to_3x3() @ Vector((dv, 0, 0)); q.done('DOOR ' + o['id'], c, M, door='slide', sx=v.x, sy=v.y, **pr); q2.done('DOOR glass ' + o['id'], c, M, door='slide', sx=v.x, sy=v.y, **pr)
        g.done('Glass ' + o['id'], c, M, **pr)
    elif st == 'garage':
        n = 5; hh = (z1 - z0) / n
        for i in range(n): p.B(.02, y - .02, z0 + i * hh + .004, W_ - .02, y + .02, z0 + (i + 1) * hh - .004, 'cedar', .004)
        p.B(-.0, y - .06, z0, .02, y + .06, z1, 'metal'); p.B(W_ - .02, y - .06, z0, W_, y + .06, z1, 'metal')
    elif st == 'entry':
        lw = o['leaf']; fm = 'metal'; d = .06; p.B(0, y - d, z0, f, y + d, z1, fm); p.B(W_ - f, y - d, z0, W_, y + d, z1, fm); p.B(f, y - d, z1 - f, W_ - f, y + d, z1, fm); top = z1 - f
        if z1 - z0 > 2.3 or W_ > 1.5:
            pass
        if W_ - lw > .35:
            p.B(f + lw, y - d, z0, f * 2 + lw, y + d, top, fm); p.B(2 * f + lw, y - d, z0, W_ - f, y + d, z0 + .06, fm); pane(g, 2 * f + lw, W_ - f, z0 + .06, top, y, 'glass'); g.done('Glass ' + o['id'], c, M, **pr); lx = f + lw
        else: lx = W_ - f; g.bm.free()
        q = Part(); q.B(0, -.03, z0 + .01, lx - f - .006, .03, top - .005, o.get('mat', 'walnut'), .004); q.B(lx - f - .16, .045, z0 + .55, lx - f - .13, .07, z0 + 1.85, 'brass', .004); 
        for zz in (.65, 1.75): q.B(lx - f - .155, .03, z0 + zz, lx - f - .135, .05, z0 + zz + .02, 'brass', 0)
        q.done('DOOR ' + o['id'], c, M @ Matrix.Translation((f + .003, y, 0)), door='swing', ang=-1.5, **pr)
    else:                                                                                  # interior leaves
        cs, ct = .012, .07; tt = t / 2 + cs
        for yy in (-tt, tt - cs):                                                            # casings
            p.B(-ct, yy, z0, 0, yy + cs, z1 + ct, 'ceiling', .002); p.B(W_, yy, z0, W_ + ct, yy + cs, z1 + ct, 'ceiling', .002); p.B(0, yy, z1, W_, yy + cs, z1 + ct, 'ceiling', .002)
        p.B(0, -t / 2, z0, .02, t / 2, z1, 'ceiling', 0); p.B(W_ - .02, -t / 2, z0, W_, t / 2, z1, 'ceiling', 0); p.B(.02, -t / 2, z1 - .02, W_ - .02, t / 2, z1, 'ceiling', 0)
        lm = dict(studio='felt', fire='cabdark').get(st, 'oakv'); xa, xb, zt = .022, W_ - .022, z1 - .023; th = .035 if st == 'studio' else .022
        def handle(q, x, dr):
            for sy in (-1, 1): q.C(0, 0, 0, .012, .026, 'brass', T=Matrix.Translation((x, sy * th, z0 + 1.02)) @ Matrix.Rotation(-sy * math.pi / 2, 4, 'X')); q.B(x - (.12 if dr > 0 else 0), sy * (th + .035) - .008, z0 + 1.01, x + (0 if dr > 0 else .12), sy * (th + .035) + .008, z0 + 1.03, 'brass', .004); q.B(x - .008, sy * th, z0 + 1.012, x + .008, sy * (th + .035), z0 + 1.028, 'brass', 0)
        def leaf(xa, xb, hinge, ang, nm):
            q = Part(); L = xb - xa
            if hinge == 0: q.B(0, -th, z0 + .008, L, th, zt, lm, .003); handle(q, L - .07, 1); MM = M @ Matrix.Translation((xa, 0, 0))
            else: q.B(-L, -th, z0 + .008, 0, th, zt, lm, .003); handle(q, -L + .07, -1); MM = M @ Matrix.Translation((xb, 0, 0)); 
            q.done('DOOR ' + nm, c, MM, door='swing', ang=ang, **pr)
        sw = o.get('swing'); v = {'N': (0, 1), 'S': (0, -1), 'E': (1, 0), 'W': (-1, 0)}.get(sw, (0, 1)); ly = (M.to_3x3().inverted() @ Vector((v[0], v[1], 0))).y; sg = 1 if ly > 0 else -1
        hinge_hi = o.get('hinge', 0); wx = (M.to_3x3() @ Vector((1, 0, 0))); lowfirst = (wx.x + wx.y) > 0; hi = hinge_hi if lowfirst else 1 - hinge_hi
        if st == 'double': mid = W_ / 2; leaf(xa, mid - .002, 0, sg * 1.5, o['id'] + 'a'); leaf(mid + .002, xb, 1, -sg * 1.5, o['id'] + 'b')
        elif st == 'glazed2':
            for a, b, h_ in ((xa, W_ / 2 - .002, 0), (W_ / 2 + .002, xb, 1)):
                q, q2 = Part(), Part(); L = b - a; s_ = 1 if h_ == 0 else -1; X = lambda u: s_ * u
                q.B(X(0), -.02, z0 + .01, X(.06), .02, zt, 'metal'); q.B(X(L - .06), -.02, z0 + .01, X(L), .02, zt, 'metal'); q.B(X(.06), -.02, z0 + .01, X(L - .06), .02, z0 + .1, 'metal'); q.B(X(.06), -.02, zt - .06, X(L - .06), .02, zt, 'metal'); q.B(X(L - .1), .03, z0 + .8, X(L - .08), .05, z0 + 1.4, 'brass'); pane(q2, X(.06), X(L - .06), z0 + .1, zt - .06, 0, 'glass')
                MM = M @ Matrix.Translation((a if h_ == 0 else b, 0, 0)); q.done('DOOR ' + o['id'] + 'ab'[h_], c, MM, door='swing', ang=-1.5 * s_, **pr); q2.done('DOOR glass ' + o['id'] + 'ab'[h_], c, MM, door='swing', ang=-1.5 * s_, **pr)
        elif st == 'closet':
            for k, (a, b) in enumerate(((xa, W_ / 2 + .02), (W_ / 2 - .02, xb))): p.B(a, -.03 + k * .035, z0 + .01, b, -.005 + k * .035, zt, 'oakv', .003)
        elif st == 'pocket':
            q = Part(); q.B(xa, -.018, z0 + .008, xb, .018, zt, lm, .003); [q.B(xb - .09, sy * .018, z0 + .92, xb - .07, sy * .026, z0 + 1.12, 'brass', .002) for sy in (-1, 1)]; v = M.to_3x3() @ Vector((-(W_ - .1), 0, 0)); q.done('DOOR ' + o['id'], c, M, door='slide', sx=v.x, sy=v.y, **pr)
        else: leaf(xa, xb, hi, sg * 1.5 * (1 if hi == 0 else -1), o['id'])
    if p.mats: p.done('Frame ' + o['id'], c, M, **pr)
    else: p.bm.free()
# skirting boards
for r in H['rooms']:
    if r['id'] in ('G-GAR', 'B-MECH', 'B-GST', 'B-STR', 'G-COAT'): continue
    pts = r['poly']; p = Part(); n = len(pts); area = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); pts = pts if area > 0 else pts[::-1]
    blk = [o['rect'] for o in H['openings'] if o['level'] == r['level'] and (o['kind'] != 'window' or o['sill'] < .1)]
    for i in range(n):
        (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % n]; L = math.hypot(xb - xa, yb - ya); dx, dy = (xb - xa) / L, (yb - ya) / L; nx, ny = -dy, dx
        # keep only where a wall stands behind
        run = None; k = int(L / .05) + 1
        for j in range(k + 1):
            u = min(L, j * L / k); q = (xa + dx * (min(max(u, .01), L - .01)) - nx * .05, ya + dy * (min(max(u, .01), L - .01)) - ny * .05)
            ok = any(w['level'] == r['level'] and w['rect'][0] - .001 <= q[0] <= w['rect'][2] + .001 and w['rect'][1] - .001 <= q[1] <= w['rect'][3] + .001 for w in H['walls']) and not any(b[0] - .07 <= q[0] <= b[2] + .07 and b[1] - .07 <= q[1] <= b[3] + .07 for b in blk)
            if ok and run is None: run = u
            if (not ok or j == k) and run is not None:
                e = u
                if e - run > .06:
                    a = (xa + dx * run, ya + dy * run); b = (xa + dx * e, ya + dy * e); p.B(a[0], a[1], r['z'], b[0] + nx * .014, b[1] + ny * .014, r['z'] + .11, 'ceiling', .003)
                run = None
    if p.mats: p.done('Skirting ' + r['id'], LV[r['level']], Matrix(), cat='trim', lv=r['level'])
# glass guards and handrails
for id_, lv, x0, y0, x1, y1, za, zb in H['guards']:
    g, p = Part(), Part(); L = math.hypot(x1 - x0, y1 - y0); M = Matrix.Translation((x0, y0, 0)) @ Matrix.Rotation(math.atan2(y1 - y0, x1 - x0), 4, 'Z'); n = 1 if abs(za - zb) < .01 else 1
    vs = [(0, -.006, za), (L, -.006, zb), (L, -.006, zb + 1.03), (0, -.006, za + 1.03), (0, .006, za), (L, .006, zb), (L, .006, zb + 1.03), (0, .006, za + 1.03)]
    g._add([Vector(v) for v in vs], [(0, 1, 2, 3), (7, 6, 5, 4), (3, 2, 6, 7), (4, 5, 1, 0), (1, 5, 6, 2), (0, 3, 7, 4)], 'glass_int' ); g.done('Glass guard ' + id_, LV[lv], M, id=id_, cat='guard', lv=lv)
    p.T((0, 0, za + 1.05), (L, 0, zb + 1.05), .022, 'walnut', 14); p.done('Handrail ' + id_, LV[lv], M, id=id_, cat='guard', lv=lv)
p = Part(); 
for (a, b) in (((4.31, 7.2, .60 + .95), (4.31, 9.5, -1.0 + .82)), ((-1.33, 7.0, -2.5 + 1.02), (-1.33, 10.9, .95)), ((-.07, 7.0, -2.5 + 1.02), (-.07, 10.9, .95))): p.T(a, b, .02, 'walnut', 12)
p.done('Handrails lower', LV['B'], Matrix(), cat='guard', lv='B')
# recessed lights
for lv in 'BGU':
    p = Part()
    for rid, x, y, z in H['lights']:
        if RM[rid]['level'] == lv: p.C(x, y, z - .006, z + .002, .055, 'ceiling', n=20); p.C(x, y, z - .008, z - .002, .040, 'emis', n=20)
    p.done('Downlights ' + lv, LV[lv], Matrix(), cat='light', lv=lv)
# soffit and garden lights (visible lamps; render script adds matching light sources)
p = Part(); EXTL = []
for x, y, z in [(1.6, 18.3, 3.6), (4.9, 18.3, 3.6), (7.7, 13.9, 3.6), (8.9, 14.4, 3.6), (10.6, 13.7, 3.6), (12.4, 13.7, 3.6), (5.0, -3.5, 3.48), (8.2, -3.5, 3.48), (6.6, -1.0, 3.48), (6.6, -3.55, 3.48), (-.85, 13.1, 2.60), (2, -.5, 6.75), (6.9, -.5, 6.75), (12, -.5, 6.75), (2, 11.7, 6.75), (12, 11.7, 6.75), (7, 11.7, 6.75)]: p.C(x, y, z - .006, z + .002, .05, 'emis', n=16); EXTL.append((x, y, z))
p.done('Soffit lights', LV['R1'], Matrix(), cat='light', lv='R1')
for i, (x, y) in enumerate([(6.75, 20), (6.75, 22.5), (8.8, 18.6), (8.8, 21.3), (-.6, 15.2), (-.6, 18.2), (-.6, 21.2), (9.0, -7.2), (14.4, -7.2), (4.2, -5.6)]):
    p = Part(); p.B(-.05, -.05, 0, .05, .05, .55, 'metal', .004); p.B(-.052, -.052, .46, .052, .052, .52, 'emis', 0); p.done(f'Bollard {i}', LV['S'], Matrix.Translation((x, y, 0)), cat='light', lv='S'); EXTL.append((x, y, .49))
sc['ext_lights'] = json.dumps(EXTL)
# ------------------------------------------------------------------ furniture
for f in H['furniture']:
    if f.get('hide'): continue
    z = RM_z = {'S': 0}.get(f['level'], None)
    z = H['levels'][f['level']]['ffl'] if z is None else 0
    M = Matrix.Translation((f['x'], f['y'], z + f['z'])) @ Matrix.Rotation(math.radians(f['rot']), 4, 'Z'); fn = KIND.get(f['kind'])
    if not fn: print('MISSING kind', f['kind']); continue
    p = Part(); r = fn(p, f['w'], f['d'], f['h'], f); c = LV[f['level']] + ' furniture'
    if p.mats: p.done('Item ' + f['id'], c, M, id=f['id'], kind=f['kind'], cat='furniture', lv=f['level'])
    else: p.bm.free()
    for q in r or []: place_model(q, f, M, c)
# ------------------------------------------------------------------ landscape
exec(compile(open(ROOT + '/model/blender_landscape.py', encoding='utf8').read(), 'blender_landscape.py', 'exec'))
print('objects', len(bpy.data.objects), 'tris', sum(len(o.data.loop_triangles) or sum(len(p.vertices) - 2 for p in o.data.polygons) for o in bpy.data.objects if o.type == 'MESH') // 1000, 'k')
if GLB: exec(compile(open(ROOT + '/model/blender_glb.py', encoding='utf8').read(), 'blender_glb.py', 'exec'))
else:
    os.makedirs(ROOT + '/output/blender', exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=ROOT + '/output/blender/onuh-residence.blend', compress=True); bpy.ops.file.make_paths_relative(); bpy.ops.wm.save_mainfile(compress=True)
