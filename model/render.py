"""Photographic views from the saved .blend.  blender -b output/blender/onuh-residence.blend -P model/render.py -- --shots a,b --res 1920 --spp 160"""
import bpy, json, math, os, sys, datetime as dt
from mathutils import Vector, Matrix
A = sys.argv[sys.argv.index('--') + 1:]; arg = lambda k, d: A[A.index(k) + 1] if k in A else d
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H = json.load(open(ROOT + '/output/data/house.json')); sc = bpy.context.scene
S = {}
# name: camera, target, lens mm, (month, day, local standard hour) or 'eve', options
def shot(n, c, t, mm, when, ev=0, title='', **k): S[n] = dict(c=c, t=t, mm=mm, when=when, ev=ev, title=title, **k)
SU, WI, EQ = (6, 21), (12, 21), (3, 21)
shot('01-front-day', (11.6, 33.2, 1.75), (6.3, 9, 3.3), 27, (*SU, 19.2), .95, title='Front elevation, summer evening sun')
shot('02-front-evening', (11.6, 33.2, 1.75), (6.3, 9, 3.3), 27, 'dusk', .9, title='Front exterior, dusk', nolawn=0)
shot('03-rear-garden', (10.2, -12.2, 1.7), (6.0, 1.5, 3.0), 20, (*SU, 10.5), .4, title='Rear elevation and garden')
shot('04-aerial', (25.5, -19.5, 19), (6.2, 3.5, 1.2), 30, (*SU, 9.5), title='Aerial from the south-east')
shot('05-foyer', (8.6, 10.45, 2.2), (6.2, 6.4, 2.25), 18, (*EQ, 12.5), .4, title='Entrance foyer and stair')
shot('06-living', (8.05, 4.95, 2.05), (12.3, 1.6, 1.55), 20, (*EQ, 11), title='Family living room')
shot('07-kitchen-dining', (8.35, 5.15, 2.1), (2.6, 2.3, 1.5), 21, (*EQ, 13), title='Kitchen and dining')
shot('08-reading-room', (10.75, 8.55, 1.95), (11.95, 12.0, 1.2), 17, (*EQ, 11), .5, title='Family reading room')
shot('09-primary-bedroom', (8.35, 5.0, 5.45), (12.4, 1.3, 4.85), 19, (*EQ, 8.6), title="Frank & Glory's bedroom, morning")
shot('10-primary-ensuite', (9.55, 7.95, 5.5), (12.6, 9.9, 4.9), 19, (*EQ, 9), title="Frank & Glory's ensuite")
shot('11-chiziterem', (4.95, 4.5, 5.45), (6.0, 1.2, 4.75), 19, (*EQ, 11.5), title="Chiziterem's bedroom")
shot('12-visitor-room-1', (.75, 4.45, 5.45), (3.1, 1.3, 4.8), 19, (*EQ, 14.5), title='Visitor room 1')
shot('13-visitor-room-2', (.75, 8.35, 5.45), (2.9, 10.3, 4.85), 18, (*SU, 18), title='Visitor room 2')
shot('14-gallery', (8.8, 5.85, 5.65), (4.9, 8.2, 5.35), 16, (*EQ, 12), 1.15, title='Staircase, gallery and lantern', roof=1)
shot('15-studio', (10.35, 11.75, -.92), (11.35, 8.4, -1.5), 17, (*EQ, 11), title='Production studio', lamp=1.4)
shot('16-vocal-booth', (11.0, 5.85, -1.0), (12.4, 7.9, -1.3), 18, (*EQ, 11), title='Vocal booth', lamp=1.4)
shot('17-fellowship-hall', (.62, 5.2, -.85), (6.6, 2.2, -1.5), 19, (*EQ, 13), title='Fellowship hall', lamp=1.1)
shot('18-prayer-room', (9.25, 3.6, -1.0), (12.0, 1.0, -1.5), 19, (*EQ, 11.5), title='Prayer and counselling room', lamp=.8)
shot('19-fellowship-entrance', (-1.55, 19.2, 1.65), (-.75, 12.6, 1.35), 28, 'dusk', 1.1, title='Independent fellowship entrance')
shot('20-covered-patio', (9.9, -6.4, 1.75), (6.3, -.8, 1.9), 24, (*SU, 10.5), .3, title='Covered patio')
shot('21-living-morning', (8.05, 4.95, 2.05), (12.3, 1.6, 1.55), 20, (*WI, 9.7), title='Living room, 21 December 9:40')
shot('22-living-evening', (13.0, .8, 2.1), (10.3, 5.2, 1.7), 20, 'dusk', title='Living room, evening', lamp=1)
shot('23-bedroom-sunrise', (12.05, 5.05, 5.5), (8.7, 1.6, 4.75), 19, (*EQ, 7.6), title="Frank & Glory's bedroom, waking view reversed, 7:35")
shot('24-kitchen-winter', (8.35, 5.15, 2.1), (2.6, 2.3, 1.5), 21, (*WI, 13.0), title='Kitchen, 21 December 13:00')
shot('25-reading-room-afternoon', (10.3, 12.55, 2.1), (11.95, 9.1, 1.0), 18, (*SU, 15.5), .7, title='Family reading room, afternoon')
shot('26-front-winter', (11.6, 33.2, 1.75), (6.3, 9, 3.3), 27, (*WI, 12.5), .5, title='Front, winter', snow=1)
shot('27-rear-winter', (10.2, -12.2, 1.7), (6.0, 1.5, 3.0), 20, (*WI, 11.0), title='Garden side, 21 December', snow=1)
shot('28-rear-dusk', (10.2, -12.2, 1.7), (6.0, 1.5, 3.0), 20, 'dusk', .9, title='Garden side, dusk')
sys.path.insert(0, ROOT + '/model')
def sun(m, d, h):
    t = dt.datetime(2027, m, d) + dt.timedelta(hours=h - H['tz']); n = (t - dt.datetime(2000, 1, 1, 12)).total_seconds() / 86400; R = math.radians
    L, g = R((280.46 + .9856474 * n) % 360), R((357.528 + .9856003 * n) % 360); lam = L + R(1.915 * math.sin(g) + .02 * math.sin(2 * g)); eps = R(23.439); ra = math.atan2(math.cos(eps) * math.sin(lam), math.cos(lam)); dec = math.asin(math.sin(eps) * math.sin(lam))
    ha = R(((18.697374558 + 24.06570982441908 * n) % 24) * 15 + H['lon']) - ra; la = R(H['lat']); al = math.asin(math.sin(la) * math.sin(dec) + math.cos(la) * math.cos(dec) * math.cos(ha)); az = math.atan2(-math.sin(ha), math.tan(dec) * math.cos(la) - math.sin(la) * math.cos(ha)); return al, az
# ---- render settings
r = sc.render; r.use_stamp_filename = False; r.engine = 'CYCLES'; cy = sc.cycles; w = int(arg('--res', 1920)); r.resolution_x, r.resolution_y = w, w * 9 // 16; cy.samples = int(arg('--spp', 160)); cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
cy.max_bounces = 10; cy.diffuse_bounces = 6; cy.glossy_bounces = 4; cy.transparent_max_bounces = 24; cy.sample_clamp_indirect = 6; cy.caustics_reflective = cy.caustics_refractive = False; r.use_persistent_data = True
pf = bpy.context.preferences.addons['cycles'].preferences
try:
    pf.compute_device_type = 'ONEAPI'; pf.get_devices(); [setattr(d, 'use', d.type == 'ONEAPI') for d in pf.devices]; cy.device = 'GPU' if '--cpu' not in A else 'CPU'; cy.denoising_use_gpu = True
except Exception as e: print('CPU fallback', e)
sc.view_settings.view_transform = 'AgX'; 
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print(e)
wd = bpy.data.worlds.new('Sky'); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree; sky = nt.nodes.new('ShaderNodeTexSky'); bg = nt.nodes['Background']; nt.links.new(sky.outputs[0], bg.inputs[0]); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.altitude = 240; sky.sun_disc = False
sl = bpy.data.lights.new('Sun', 'SUN'); so = bpy.data.objects.new('Sun', sl); sc.collection.objects.link(so); sl.angle = math.radians(.6)
cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_width = 36; cam.data.clip_start = .05
snowobs = []
def set_snow(on):
    fol = bpy.data.collections['4 Site foliage'], bpy.data.collections['4 Site grass']
    for c in fol: c.hide_render = on
    for o in bpy.data.objects:
        if o.name.startswith('Bed') : o.hide_render = on
    if on and not snowobs:
        m = bpy.data.materials.new('SnowR'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.86, .89, .94, 1); b.inputs['Roughness'].default_value = .65; b.inputs['Subsurface Weight'].default_value = .0
        nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.4; nz.inputs['Detail'].default_value = 8; bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .12; tc = t.nodes.new('ShaderNodeTexCoord'); t.links.new(tc.outputs['Object'], nz.inputs[0]); t.links.new(nz.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal'])
        import bmesh
        for s in H['solids']:
            cat = s['cat']; top = cat in ('lawn', 'roof', 'fence') or s['id'] in ('S-FIELD', 'S-BLVD', 'S-TERR'); 
            if not top or s['mat'] in ('soffit',): continue
            th = .22 if cat in ('lawn',) or s['id'][:2] == 'S-' and cat != 'fence' else .20 if cat == 'roof' else .10
            bm = bmesh.new(); vs = [bm.verts.new(v) for v in s['mesh']['v']]; fs = []
            for f in s['mesh']['f']:
                try: q = bm.faces.new([vs[i] for i in f])
                except ValueError: continue
                q.normal_update()
                if q.normal.z > .5: fs.append(q)
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f not in fs], context='FACES'); ex = bmesh.ops.extrude_face_region(bm, geom=list(bm.faces)); bmesh.ops.translate(bm, vec=(0, 0, th), verts=[v for v in ex['geom'] if isinstance(v, bmesh.types.BMVert)]); me = bpy.data.meshes.new('snow'); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new('snow ' + s['id'], me); sc.collection.objects.link(o); snowobs.append(o)
        from mathutils import noise                                                          # windblown piles in the snow storage zone
        gx, gy = 90, 110; X = lambda i: 9.5 + i * 5.8 / gx; Y = lambda j: 15.6 + j * 8.3 / gy; G_ = ((12.6, 20.2, 1.35, .85), (11.4, 18.4, 1.1, .55), (13.5, 22.3, 1.0, .5), (13.3, 17.8, 1.0, .4))
        def hz(x, y): e = min(1, max(0, min(x - 9.5, 15.3 - x, y - 15.6, 23.9 - y)) / .8); return -.05 + e * (.20 + sum(q * math.exp(-((x - u) ** 2 + (y - v) ** 2) / (2 * (r_ * .62) ** 2)) for u, v, r_, q in G_) * (1 + .35 * noise.noise((x * 1.3, y * 1.3, 0))) + .07 * noise.noise((x * .9, y * .9, 4)) + .025 * noise.noise((x * 4, y * 4, 9)))
        me = bpy.data.meshes.new('pile'); me.from_pydata([(X(i), Y(j), hz(X(i), Y(j))) for j in range(gy + 1) for i in range(gx + 1)], [], [(j * (gx + 1) + i, j * (gx + 1) + i + 1, (j + 1) * (gx + 1) + i + 1, (j + 1) * (gx + 1) + i) for j in range(gy) for i in range(gx)]); me.materials.append(m); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new('snow pile', me); sc.collection.objects.link(o); snowobs.append(o)
        for (x0, y0, x1, y1) in [b[1:] for b in H['beds']]: me = bpy.data.meshes.new('s'); me.from_pydata([(x0, y0, .24), (x1, y0, .24), (x1, y1, .24), (x0, y1, .24)], [], [(0, 1, 2, 3)]); me.materials.append(m); o = bpy.data.objects.new('snow bed', me); sc.collection.objects.link(o); snowobs.append(o)
    for o in snowobs: o.hide_render = not on
LAMPS = []
def lamps(k):
    for o in LAMPS: bpy.data.objects.remove(o)
    LAMPS.clear()
    if k <= 0: return
    def add(kind, loc, e, col, **q):
        l = bpy.data.lights.new('l', kind); l.energy = e * k; l.color = col; [setattr(l, a, b) for a, b in q.items()]; o = bpy.data.objects.new('l', l); sc.collection.objects.link(o); o.location = loc; LAMPS.append(o); return o
    warm = (1, .86, .70)
    for rid, x, y, z in H['lights']: add('SPOT', (x, y, z - .02), 26, warm, spot_size=1.9, spot_blend=.8, shadow_soft_size=.04)
    for i, (x, y, z) in enumerate(json.loads(sc['ext_lights'])): add('SPOT' if z > 1 else 'POINT', (x, y, z - (.03 if z > 1 else -.12)), 45 if z > 5 else 30 if z > 1 else 6, warm, **(dict(spot_size=1.7, spot_blend=.7, shadow_soft_size=.04) if z > 1 else dict(shadow_soft_size=.05)))
    add('POINT', (7.0, 6.9, 9.2), 60, warm, shadow_soft_size=.3); add('POINT', (6.9, 7.9, 8.0), 30, warm, shadow_soft_size=.3)
    for x, y, z, e in ((9.05, 4.55, 2.0, 10), (13.1, 10.65, 2.0, 8), (8.16, 1.05, 4.75, 5), (8.16, 3.65, 4.75, 5), (3.05, 2.58, 2.32, 9), (3.05, 3.3, 2.32, 9), (3.05, 4.02, 2.32, 9), (6.65, 2.9, 2.15, 14), (9.4, .75, -1.1, 6), (-.7, 9.5, 2.3, 18), (-.7, 12, 2.3, 10)): add('POINT', (x, y, z), e, warm, shadow_soft_size=.08)
names = list(S) if arg('--shots', 'all') == 'all' else [n for n in S if any(n.startswith(q) or q in n for q in arg('--shots', '').split(','))]
out = arg('--out', ROOT + '/output/renders'); os.makedirs(out, exist_ok=True)
json.dump({n: dict(title=S[n]['title'], c=S[n]['c'], t=S[n]['t'], when=S[n]['when'], mm=S[n]['mm']) for n in S}, open(ROOT + '/output/data/shots.json', 'w'), indent=1)
interior = lambda n: 5 <= int(n[:2]) <= 18 or n[:2] in ('21', '22', '23', '24', '25')
import time
for n in names:
    s = S[n]; t0 = time.time(); set_snow(bool(s.get('snow')) or (s['when'] != 'dusk' and s['when'][0] == 12)); c, t = Vector(s['c']), Vector(s['t']); d = t - c
    lev = Vector((d.x, d.y, 0)); lev = d if n[:2] in ('04',) else lev                     # keep verticals vertical: level camera with lens shift
    cam.location = c; cam.rotation_euler = lev.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = s['mm']; cam.data.shift_y = 0 if n[:2] == '04' else (d.z / math.hypot(d.x, d.y)) * s['mm'] / 36
    if s['when'] == 'dusk':
        al, az = math.radians(-1.0), math.radians(300); sky.sun_elevation = math.radians(1.5); sky.sun_rotation = az; bg.inputs[1].default_value = .035 if not interior(n) else .03; sl.energy = 0; lamps(s.get('lamp', 1.0)); ev = 1.55 if not interior(n) else 1.0
        sky.air_density = 1.6; sky.ozone_density = 4
    else:
        al, az = sun(*s['when']); sky.sun_elevation = max(al, .02); sky.sun_rotation = az; sky.air_density = 1; sky.ozone_density = 1; bg.inputs[1].default_value = .12; dv = Vector((math.cos(al) * math.sin(az), math.cos(al) * math.cos(az), math.sin(al))); so.rotation_euler = (dv).to_track_quat('Z', 'Y').to_euler()
        am = 1 / max(math.sin(al), .05); tr = .75 ** (am ** .678); sl.energy = 7.5 * tr; k = min(1, am / 9); sl.color = (1, .95 - .30 * k, .88 - .55 * k); lamps(s.get('lamp', .12 if interior(n) else 0)); ev = -.15 if not interior(n) else 2.4
    sc.view_settings.exposure = ev + s['ev'] + float(arg('--ev', 0)); r.filepath = f'{out}/{n}.jpg'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; bpy.ops.render.render(write_still=True); print('@@', n, round(time.time() - t0), 's sun alt', round(math.degrees(al), 1), 'az', round(math.degrees(az)), flush=True)
