"""Exec'd by blender_build.py --glb.
 1  output/glb/onuh-residence.glb : textured, one node per building element, for any glTF viewer
 2  app/build/model.glb + lm_*.jpg : merged for the browser, with Cycles-baked sky light and lamp light (r, g = cube root of irradiance; 1 = open sky)"""
import time, bmesh, numpy as np
from mathutils import Vector
from collections import defaultdict
T0 = time.time(); say = lambda *a: print('@@ GLB', *a, round(time.time() - T0), 's', flush=True); FAST = '--fast' in ARG; VERTS = '--verts' in ARG; ONLY = ARG[ARG.index('--levels') + 1] if '--levels' in ARG else ''      # --verts: reuse the wall light maps already in app/build and redo only fittings and furniture. --levels G: bake only those floors; then run tools/splice_uv.py old new G
os.makedirs(ROOT + '/output/glb', exist_ok=True); os.makedirs(ROOT + '/app/build', exist_ok=True)
def export(path, **k): bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', export_extras=True, export_yup=True, export_image_format='JPEG', export_image_quality=78, export_animations=False, export_skins=False, export_morph=False, **k)
if not (FAST or VERTS): export(ROOT + '/output/glb/onuh-residence.glb', export_vertex_color='NONE'); say('full export', round(os.path.getsize(ROOT + '/output/glb/onuh-residence.glb') / 1e6, 1), 'MB')
# ------------------------------------------------------------------ group
vl = bpy.context.view_layer; G_ = defaultdict(list); FI = {f['id']: f for f in H['furniture']}; first_chair = next(f['id'] for f in H['furniture'] if f['kind'] == 'stack_chair')
def key(o):
    n, c, lv = o.name, o.get('cat', ''), o.get('lv', 'S'); id_ = o.get('id', '')
    if n.startswith('DOOR'): return ('DOOR', n)
    if n.startswith('Item'): return ('ITEM', id_)
    if id_ in ('U-CEIL',): lv = 'R'
    if id_ == 'B-CEILS': lv = 'G'
    if c == 'tree': return ('TREE', n)
    if n.startswith('Glass'): return ('GLASS', lv)
    if c in ('foliage', 'tree', 'bed'): return (c.upper(), 'S')
    if c in ('opening', 'trim', 'guard', 'light'): return ('FIT', lv)
    return ('ARCH', lv)
for o in [o for o in sc.objects if o.type == 'MESH']: G_[key(o)].append(o)
def join(name, obs, M=None, **props):
    me = bpy.data.meshes.new(name); me.uv_layers.new(name='UVMap'); a = bpy.data.objects.new(name, me); sc.collection.objects.link(a); a.matrix_world = M or Matrix(); bpy.ops.object.select_all(action='DESELECT')
    for o in obs:
        if o.data.users > 1: o.data = o.data.copy()
        if o.data.uv_layers and o.data.uv_layers.active: o.data.uv_layers.active.name = 'UVMap'
        o.hide_set(False); o.select_set(True)
    a.select_set(True); vl.objects.active = a; bpy.ops.object.join()
    for k, v in props.items(): a[k] = v
    return a
for c in cols.values(): c.hide_viewport = False
def cut_long(o, step=.4):                                # thin trims store light on vertices, so give them some between their buried ends
    if o.data.users > 1: o.data = o.data.copy()
    bm = bmesh.new(); bm.from_mesh(o.data); P_ = [v.co for v in bm.verts]
    if P_:
        lo, hi = [min(p[i] for p in P_) for i in range(3)], [max(p[i] for p in P_) for i in range(3)]; ax = max(range(3), key=lambda i: hi[i] - lo[i]); L = hi[ax] - lo[ax]
        if L > .3 and len(bm.verts) < 200:
            n = max(1, round((L - .16) / step))
            for t in [.08 + (L - .16) * i / n for i in range(n + 1)]: co, no = Vector((0, 0, 0)), Vector((0, 0, 0)); co[ax] = lo[ax] + t; no[ax] = 1; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no)
    bm.to_mesh(o.data); bm.free()
for (g, k), obs in G_.items():
    if g == 'FIT': [cut_long(o) for o in obs if o.get('cat') == 'trim']
OUT_ = {}
for (g, k), obs in G_.items():
    if g == 'ITEM':
        f = FI[k]
        if f['kind'] == 'stack_chair' and k != first_chair: [bpy.data.objects.remove(o) for o in obs]; continue
        z = (H['levels'][f['level']]['ffl'] if f['level'] in H['levels'] else 0) + f['z']; OUT_[(g, k)] = join('ITEM ' + k, obs, Matrix.Translation((f['x'], f['y'], z)) @ Matrix.Rotation(math.radians(f['rot']), 4, 'Z'), g=g, id=k, kind=f['kind'], lv=f['level'])
    elif g == 'DOOR': o = obs[0]; o['g'] = g; o.data = o.data.copy(); OUT_[(g, k)] = o
    elif g == 'TREE': o = obs[0]; o['g'] = g; OUT_[(g, k)] = o
    else: OUT_[(g, k)] = join(f'{g} {k}', obs, g=g, lv=k)
bpy.ops.outliner.orphans_purge(do_recursive=True); tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
say('objects', len(OUT_), 'tris k', {g: round(sum(tri(o) for (a, _), o in OUT_.items() if a == g) / 1000) for g in ('ARCH', 'FIT', 'GLASS', 'DOOR', 'ITEM', 'TREE', 'FOLIAGE', 'BED')}); print(sorted(((tri(o), o.name) for o in OUT_.values()), reverse=True)[:14])
# ------------------------------------------------------------------ bake set-up
r = sc.render; r.engine = 'CYCLES'; cy = sc.cycles; pf = bpy.context.preferences.addons['cycles'].preferences
try: pf.compute_device_type = 'ONEAPI'; pf.get_devices(); [setattr(d, 'use', d.type == 'ONEAPI') for d in pf.devices]; cy.device = 'GPU'
except Exception as e: print('CPU fallback', e)
cy.use_denoising = False; cy.diffuse_bounces = 6; cy.max_bounces = 8; cy.transparent_max_bounces = 24; cy.sample_clamp_indirect = 4; cy.use_adaptive_sampling = False; cy.caustics_reflective = cy.caustics_refractive = False; r.use_persistent_data = True
EM = {}
for m in bpy.data.materials:
    if not m.node_tree: continue
    t = m.node_tree; b = next((n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if not b: continue
    for l in list(t.links):
        if l.to_node == b and l.to_socket.name in ('Metallic', 'Alpha', 'Normal'): m['keep'] = 1; t.links.remove(l) if m.name in P or m.name.startswith(('glass', 'emis')) else None
    m['met'] = b.inputs['Metallic'].default_value; b.inputs['Metallic'].default_value = 0
    if m.name.startswith('emis'): EM[m.name] = b.inputs['Emission Strength'].default_value
    if m.name.startswith('glass'):
        tr = t.nodes.new('ShaderNodeBsdfTransparent' if m.name != 'glass_priv' else 'ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = (.86, .89, .88, 1); t.links.new(tr.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
wd = bpy.data.worlds.new('W'); sc.world = wd; wd.use_nodes = True; bg = wd.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 1, 1, 1)
LA = []
def lamps(on):
    for o in LA: bpy.data.objects.remove(o)
    LA.clear(); bg.inputs[1].default_value = 0 if on else 1
    for n, s in EM.items(): next(q for q in bpy.data.materials[n].node_tree.nodes if q.type == 'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value = s * .4 if on and n != 'emis_fire' else 0
    if not on: return
    def add(kind, loc, e, **q):
        l = bpy.data.lights.new('l', kind); l.energy = e; [setattr(l, a, b) for a, b in q.items()]; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc; LA.append(o)
    for rid, x, y, z in H['lights']: add('SPOT', (x, y, z - .02), 26, spot_size=1.9, spot_blend=.8, shadow_soft_size=.05)
    for x, y, z in json.loads(sc['ext_lights']): add('SPOT' if z > 1 else 'POINT', (x, y, z - (.03 if z > 1 else -.12)), 45 if z > 5 else 30 if z > 1 else 6, shadow_soft_size=.05, **(dict(spot_size=1.7, spot_blend=.7) if z > 1 else {}))
    for x, y, z, e in ((7.0, 6.9, 9.2, 60), (6.9, 7.9, 8.0, 30), (9.05, 4.55, 2.0, 10), (13.1, 10.65, 2.0, 8), (8.16, 1.05, 4.75, 5), (8.16, 3.65, 4.75, 5), (3.05, 2.58, 2.32, 9), (3.05, 3.3, 2.32, 9), (3.05, 4.02, 2.32, 9), (6.65, 2.9, 2.15, 14), (9.4, .75, -1.1, 6), (-.7, 9.5, 2.3, 18), (-.7, 12, 2.3, 10)): add('POINT', (x, y, z), e, shadow_soft_size=.08)
def bake(o, target, spp): cy.samples = spp; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); vl.objects.active = o; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target=target, margin=6, use_clear=True)
# one merged stand-in for everything that stores light on its vertices
VS = [o for (g, _), o in OUT_.items() if g in ('FIT', 'DOOR', 'ITEM')]; cp = []
for i, o in enumerate(VS):
    n = len(o.data.vertices)
    q = o.copy(); q.data = o.data.copy(); sc.collection.objects.link(q); cp.append(q)
    for nm, v in (('oid', np.full(n, i, np.int32)), ('vid', np.arange(n, dtype=np.int32))): a = q.data.attributes.new(nm, 'INT', 'POINT'); a.data.foreach_set('value', v)
for a in list(bpy.data.objects): pass
MV = join('STANDIN', cp); at = MV.data.attributes; nv = len(MV.data.vertices); oid, vid = np.zeros(nv, np.int32), np.zeros(nv, np.int32); at['oid'].data.foreach_get('value', oid); at['vid'].data.foreach_get('value', vid); [setattr(o, 'hide_render', True) for o in VS]
if MV.data.color_attributes: [MV.data.color_attributes.remove(c) for c in list(MV.data.color_attributes)]
CA = MV.data.color_attributes.new('bk', 'FLOAT_COLOR', 'POINT'); MV.data.color_attributes.active_color = CA; say('stand-in', nv, 'verts')
ARCH = [o for (g, _), o in OUT_.items() if g == 'ARCH']; SZ = {'B': 2048, 'G': 2048, 'U': 2048}; IM = {}
for o in ARCH:
    k = o['lv']; s = SZ.get(k, 1024) // (4 if FAST else 1); uv = o.data.uv_layers.new(name='LM'); o.data.uv_layers.active = uv; o.data.uv_layers['UVMap'].active_render = True; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); vl.objects.active = o
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=4 / s, area_weight=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); IM[k] = s
say('unwrapped', IM)
VR = {}; enc = lambda a: np.clip(a, 0, 1) ** (1 / 3)
for ps, on in (('sky', False), ('lamp', True)):
    lamps(on)
    for o in ARCH:
        if VERTS: break
        k, s = o['lv'], IM[o['lv']]
        if ONLY and k not in ONLY.split(','): continue
        im = bpy.data.images.new(f'{ps}{k}', s, s, float_buffer=True, is_data=True); nodes = []
        for m in {q.material for q in o.material_slots if q.material}: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n; nodes.append((m, n))
        bake(o, 'IMAGE_TEXTURES', 16 if FAST else 420 if k in 'BGU' else 200); px = np.empty(s * s * 4, np.float32); im.pixels.foreach_get(px); a = px.reshape(s, s, 4)[..., :3].mean(-1); np.save(f'{ROOT}/app/build/raw_{ps}_{k}.npy', a.astype(np.float16)); [m.node_tree.nodes.remove(n) for m, n in nodes]; bpy.data.images.remove(im); say(ps, k, 'mean', round(float(a.mean()), 3))
    bake(MV, 'VERTEX_COLORS', 32 if FAST else 500); a = np.empty(nv * 4, np.float32); MV.data.color_attributes['bk'].data.foreach_get('color', a); VR[ps] = a.reshape(-1, 4)[:, :3].mean(-1); say(ps, 'vertices')
ed_ = np.empty(len(MV.data.edges) * 2, np.int32); MV.data.edges.foreach_get('vertices', ed_); ed_ = ed_.reshape(-1, 2); isfit = np.array([o['g'] == 'FIT' for o in VS])[oid]
for ps in VR:                                              # a vertex buried in a wall takes the light of its neighbour along the trim
    for _ in range(3): v = VR[ps]; nb = np.zeros_like(v); np.maximum.at(nb, ed_[:, 0], v[ed_[:, 1]]); np.maximum.at(nb, ed_[:, 1], v[ed_[:, 0]]); VR[ps] = np.where(isfit & (v < .35 * nb), .8 * nb, v)
for i, o in enumerate(VS):
    q = oid == i; n = len(o.data.vertices); c = np.ones((n, 4), np.float32); c[vid[q], 0] = enc(VR['sky'][q]); c[vid[q], 1] = enc(VR['lamp'][q]); c[:, 2] = 0; [o.data.color_attributes.remove(z) for z in list(o.data.color_attributes)]; ca = o.data.color_attributes.new('bk', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', c.ravel()); o.data.color_attributes.active_color = ca; o.hide_render = False
bpy.data.objects.remove(MV); [bpy.data.objects.remove(o) for o in LA]
# ------------------------------------------------------------------ strip own materials to names (the app holds them) and export
for m in bpy.data.materials:
    if m.name in P or m.name.startswith(('glass', 'emis', 'leaf')):
        m.node_tree.nodes.clear(); b = m.node_tree.nodes.new('ShaderNodeBsdfPrincipled'); u = m.node_tree.nodes.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(b.outputs[0], u.inputs[0])
    elif m.node_tree:
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b and 'met' in m: b.inputs['Metallic'].default_value = m['met']
for o in OUT_.values():
    if o['g'] != 'ARCH':
        while len(o.data.uv_layers) > 1: o.data.uv_layers.remove(o.data.uv_layers[-1])
export(ROOT + '/app/build/model.glb', export_vertex_color='ACTIVE', export_active_vertex_color_when_no_material=True); say('app model', round(os.path.getsize(ROOT + '/app/build/model.glb') / 1e6, 1), 'MB')
