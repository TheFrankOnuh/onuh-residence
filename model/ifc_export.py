"""house.json -> IFC4 (metres). Walls carry real openings filled by doors and windows; rooms are IfcSpace with areas."""
import json, math, os, sys, collections
import numpy as np
import ifcopenshell, ifcopenshell.api as api, ifcopenshell.util.element as ue, ifcopenshell.validate
from ifcopenshell.util.shape_builder import ShapeBuilder
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H = json.load(open(ROOT + '/output/data/house.json')); os.makedirs(ROOT + '/output/ifc', exist_ok=True); PATH = ROOT + '/output/ifc/onuh-residence.ifc'
m = ifcopenshell.file(schema='IFC4'); R = lambda u, **k: api.run(u, m, **k)
proj = R('root.create_entity', ifc_class='IfcProject', name='The Onuh Residence'); proj.LongName = 'Concept design. Not for construction or permit.'; proj.Phase = 'Concept'
R('unit.assign_unit', units=[R('unit.add_si_unit', unit_type='LENGTHUNIT'), R('unit.add_si_unit', unit_type='AREAUNIT'), R('unit.add_si_unit', unit_type='VOLUMEUNIT'), R('unit.add_conversion_based_unit', name='degree')])
C3 = R('context.add_context', context_type='Model'); body = R('context.add_context', context_type='Model', context_identifier='Body', target_view='MODEL_VIEW', parent=C3); axisc = R('context.add_context', context_type='Model', context_identifier='Axis', target_view='GRAPH_VIEW', parent=C3); a = math.radians(H['north']); C3.TrueNorth = m.createIfcDirection((math.sin(a), math.cos(a)))
dms = lambda d: (lambda s, t: (s * int(t // 1), s * int(t * 60 % 60), s * int(t * 3600 % 60), 0))(1 if d >= 0 else -1, abs(d))
site = R('root.create_entity', ifc_class='IfcSite', name='Provisional 60 x 120 ft lot'); site.RefLatitude, site.RefLongitude, site.RefElevation = dms(H['lat']), dms(H['lon']), 0.0
bld = R('root.create_entity', ifc_class='IfcBuilding', name='The Onuh Residence'); R('aggregate.assign_object', products=[site], relating_object=proj); R('aggregate.assign_object', products=[bld], relating_object=site)
ST = {}
for k, n, z in (('B', 'Basement', -2.5), ('G', 'Ground floor', .6), ('U', 'Upper floor', 4.0), ('R', 'Roof', 6.75)):
    s = ST[k] = R('root.create_entity', ifc_class='IfcBuildingStorey', name=n); s.Elevation = z; R('aggregate.assign_object', products=[s], relating_object=bld); R('geometry.edit_object_placement', product=s, matrix=np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, z], [0, 0, 0, 1.]]))
ST['R1'] = ST['G']; ST['S'] = site
COL = dict(brick=(.84, .80, .72), stone=(.78, .74, .66), plinth=(.66, .64, .60), cedar=(.62, .38, .20), soffit=(.66, .42, .24), metal=(.16, .17, .18), paint=(.93, .92, .89), ceiling=(.96, .96, .95), concrete=(.70, .70, .69), oak=(.78, .62, .42), stone_floor=(.72, .70, .66), tile=(.80, .78, .74), carpet=(.55, .53, .50), deck=(.55, .43, .32), paver=(.74, .72, .68), paver_dark=(.42, .42, .41), glass=(.70, .82, .88), door=(.72, .55, .36), furn=(.76, .70, .62), space=(.6, .8, .9), grass=(.42, .55, .30), gravel=(.66, .63, .58)); STY = {}
def style(k):
    if k not in STY:
        s = STY[k] = R('style.add_style', name=k); c = COL.get(k, (.7, .7, .7)); t = {'glass': .65, 'space': .8}.get(k, 0.)
        R('style.add_surface_style', style=s, ifc_class='IfcSurfaceStyleShading', attributes={'SurfaceColour': {'Name': None, 'Red': c[0], 'Green': c[1], 'Blue': c[2]}, 'Transparency': t})
    return STY[k]
MATS = {}
def material(k):
    if k not in MATS: MATS[k] = R('material.add_material', name=k, category=k)
    return MATS[k]
SB = ShapeBuilder(m); dirz = m.createIfcDirection((0., 0., 1.))
def place(e, x=0., y=0., z=0., rot=0.): c, s = math.cos(rot), math.sin(rot); R('geometry.edit_object_placement', product=e, matrix=np.array([[c, -s, 0, x], [s, c, 0, y], [0, 0, 1, z], [0, 0, 0, 1.]]), is_si=True)
def extr(outer, holes, z0, h):
    P = lambda r: SB.polyline([(float(p[0]), float(p[1])) for p in r], closed=True); prof = m.createIfcArbitraryProfileDefWithVoids('AREA', None, P(outer), [P(q) for q in holes]) if holes else m.createIfcArbitraryClosedProfileDef('AREA', None, P(outer))
    return m.createIfcExtrudedAreaSolid(prof, m.createIfcAxis2Placement3D(m.createIfcCartesianPoint((0., 0., float(z0)))), dirz, float(h))
bx = lambda x0, y0, x1, y1, z0, z1: extr([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [], z0, z1 - z0)
def rep(e, items, typ='SweptSolid', sty=None):
    r = m.createIfcShapeRepresentation(body, 'Body', typ, items); R('geometry.assign_representation', product=e, representation=r)
    for it, s in zip(items, sty if isinstance(sty, list) else [sty] * len(items)):
        if s: m.createIfcStyledItem(it, [style(s)], None)
def pset(e, n, **k): R('pset.edit_pset', pset=R('pset.add_pset', product=e, name=n), properties=k)
def qto(e, n, **k): R('pset.edit_qto', qto=R('pset.add_qto', product=e, name=n), properties=k)
def new(cls, name, lv, **k):
    e = R('root.create_entity', ifc_class=cls, name=name)
    for a_, v in k.items(): setattr(e, a_, v)
    return e
def contain(e, lv): R('spatial.assign_container', products=[e], relating_structure=ST[lv])
# wall types with layer build-ups (allowances)
LAY = {'EXT': [('Brick veneer', .090), ('Drained cavity', .040), ('Mineral wool, exterior', .100), ('Sheathing and air barrier', .013), ('Wood stud 38x140, insulated', .140), ('Service void / vapour control', .001), ('Gypsum board', .016)], 'EXT-FDN': [('Drainage board', .010), ('Rigid insulation', .100), ('Reinforced concrete', .250), ('Framing allowance and lining', .040)], 'INT': [('Gypsum board', .013), ('Wood stud', .124), ('Gypsum board', .013)], 'ACOUSTIC': [('Two layers gypsum board', .032), ('Staggered stud, insulated', .136), ('Two layers gypsum board', .032)], 'STUDIO': [('Two layers gypsum board', .032), ('Stud, insulated', .100), ('Air gap', .036), ('Stud, insulated', .100), ('Two layers gypsum board', .032)], 'STUDIO-LINER': [('Air gap', .020), ('Isolated stud, insulated', .100), ('Two layers gypsum board', .030)], 'EXT-GAR': [('Stone veneer', .090), ('Cavity and insulation', .070), ('Wood stud', .125), ('Fire-rated gypsum board', .015)], 'LANTERN': [('Metal cladding', .010), ('Insulated curb and frame', .114), ('Gypsum board', .016)]}
WT = {}
for w in H['walls']:
    t = round(min(w['rect'][2] - w['rect'][0], w['rect'][3] - w['rect'][1]), 3); k = (w['type'], t)
    if k in WT: continue
    ty = WT[k] = R('root.create_entity', ifc_class='IfcWallType', name=f"{w['type']} {t*1000:.0f} mm"); ty.PredefinedType = 'SOLIDWALL'; ms = R('material.add_material_set', name=ty.Name, set_type='IfcMaterialLayerSet'); L = LAY[w['type']]; f = t / sum(v for _, v in L)
    for n, v in L: ly = R('material.add_layer', layer_set=ms, material=material(n)); R('material.edit_layer', layer=ly, attributes={'LayerThickness': v * f})
    R('material.assign_material', products=[ty], type='IfcMaterialLayerSet', material=ms); pset(ty, 'Onuh_Concept', Note='Layer thicknesses are scaled allowances, not a specified assembly')
EW = {}; RM = {}; DT = {}
for w in H['walls']:
    e = EW[w['id']] = new('IfcWall', w['id'], w['level'], ObjectType=w['type']); x0, y0, x1, y1 = w['rect']; L, t, hh = (x1 - x0, y1 - y0, w['z1'] - w['z0']) if w['axis'] == 'x' else (y1 - y0, x1 - x0, w['z1'] - w['z0'])
    if w['axis'] == 'x': place(e, x0, y0, w['z0'])
    else: place(e, x1, y0, w['z0'], math.pi / 2)
    contain(e, w['level']); R('type.assign_type', related_objects=[e], relating_type=WT[(w['type'], round(t, 3))]); rep(e, [bx(0, 0, L, t, 0, hh)], sty=w['mat'] or 'paint'); ext = w['type'].startswith('EXT') or w['type'] == 'LANTERN'
    pset(e, 'Pset_WallCommon', IsExternal=ext, Reference=w['type']); qto(e, 'Qto_WallBaseQuantities', Length=L, Width=t, Height=hh, GrossSideArea=L * hh)
for o in H['openings']:
    w = next(q for q in H['walls'] if q['id'] == o['wall']); x0, y0, x1, y1 = o['rect']; t = min(w['rect'][2] - w['rect'][0], w['rect'][3] - w['rect'][1]); op = new('IfcOpeningElement', 'Opening ' + o['id'], o['level'], PredefinedType='OPENING'); org = (x0, y0, 0.) if o['axis'] == 'x' else (x1, y0, math.pi / 2)
    place(op, org[0], org[1], o['z0'], org[2]); rep(op, [bx(0, -.02, o['w'], t + .02, 0, o['h'])]); R('feature.add_feature', feature=op, element=EW[o['wall']])
    if o['kind'] not in ('window', 'door') or o.get('style') == 'cased': continue
    win = o['kind'] == 'window'; e = new('IfcWindow' if win else 'IfcDoor', o['id'], o['level'], OverallHeight=o['h'], OverallWidth=o['w'], ObjectType=o.get('note') or o.get('style') or ''); place(e, org[0], org[1], o['z0'], org[2]); f, W_, h, md = .055, o['w'], o['h'], t / 2; gl = win or o.get('style') in ('slider', 'glazed2'); n = o.get('lites', 1) if win else 2 if o.get('style') in ('slider', 'glazed2', 'double') else 1; it, sy = [], []
    for q in ((0, 0, f, h), (W_ - f, 0, W_, h), (f, h - f, W_ - f, h)) + (((f, 0, W_ - f, f),) if gl else ()): it.append(bx(q[0], md - .05, q[2], md + .05, q[1], q[3])); sy.append('metal' if win or gl else 'paint')
    for i in range(n):
        a0, a1 = f + i * (W_ - 2 * f) / n, f + (i + 1) * (W_ - 2 * f) / n
        if i: it.append(bx(a0 - f / 2, md - .04, a0 + f / 2, md + .04, f if gl else 0, h - f)); sy.append('metal' if gl else 'paint')
        g = f / 2 if i else 0; it.append(bx(a0 + g, md - (.018 if gl else .022), a1 - (f / 2 if i < n - 1 else 0), md + (.018 if gl else .022), f if gl else .008, h - f)); sy.append('glass' if gl else 'door')
    rep(e, it, sty=sy); contain(e, o['level']); R('feature.add_filling', opening=op, element=e); xt = w['type'].startswith('EXT') or w['type'] == 'LANTERN'
    if win: pset(e, 'Pset_WindowCommon', IsExternal=xt, GlazingAreaFraction=round((1 - 2 * f / W_) * (1 - 2 * f / h), 2)); pset(e, 'Onuh_Concept', Glazing='Triple glazed target, performance to be specified', SillHeight=float(o['sill']))
    else: pset(e, 'Pset_DoorCommon', IsExternal=xt, FireExit=o['id'] in ('D-G01', 'D-B01')); pset(e, 'Onuh_Concept', Type=o.get('style') or 'leaf')
    qto(e, 'Qto_WindowBaseQuantities' if win else 'Qto_DoorBaseQuantities', Width=o['w'], Height=o['h'], Area=o['w'] * o['h'])
def brep(mesh): return m.createIfcPolygonalFaceSet(m.createIfcCartesianPointList3D([[round(float(c), 5) for c in v] for v in mesh['v']]), None, [m.createIfcIndexedPolygonalFace([i + 1 for i in f]) for f in mesh['f']], None)
PT = {'IfcSlab': 'FLOOR', 'IfcColumn': 'COLUMN', 'IfcRoof': None, 'IfcStairFlight': 'STRAIGHT', 'IfcShadingDevice': 'SHUTTER'}; stairs = {}
for s in H['solids']:
    cls = {'IfcWindow': 'IfcPlate'}.get(s['ifc'], s['ifc']); lv = s['level']; e = new(cls, s['id'], lv, ObjectType=s['cat'])
    if cls == 'IfcSlab': e.PredefinedType = 'BASESLAB' if s['id'].startswith('B-') else 'LANDING' if s['cat'] == 'stair' else 'FLOOR'
    elif cls == 'IfcCovering': e.PredefinedType = 'CLADDING' if s['cat'] == 'cladding' else 'CEILING'
    elif cls == 'IfcRoof': e.PredefinedType = 'HIP_ROOF' if s['t'] == 'mesh' else 'FLAT_ROOF'
    place(e)
    if s['t'] == 'ext': rep(e, [extr(s['poly'], s['holes'], s['z0'], s['z1'] - s['z0'])], sty=s['mat'])
    else: rep(e, [brep(s['mesh'])], 'Tessellation', s['mat'])
    R('material.assign_material', products=[e], type='IfcMaterial', material=material(s['mat'])); contain(e, lv)
for r in H['rooms']:
    if not r.get('poly'): continue
    e = RM[r['id']] = new('IfcSpace', r['id'], r['level'], LongName=r['name'], PredefinedType='PARKING' if r['use'] == 'garage' else 'INTERNAL'); place(e); rep(e, [extr(r['poly'], [], r['z'], r['h'])], sty='space'); R('aggregate.assign_object', products=[e], relating_object=ST[r['level']]); qto(e, 'Qto_SpaceBaseQuantities', NetFloorArea=r['area'], Height=r['h'], NetVolume=r['area'] * r['h'], FinishCeilingHeight=r['h']); pset(e, 'Pset_SpaceCommon', Reference=r['id'], IsExternal=False, PubliclyAccessible=False)
    c = new('IfcCovering', 'Floor finish ' + r['name'], r['level'], PredefinedType='FLOORING'); place(c); rep(c, [extr(r['poly'], [], r['z'] - .02, .02)], sty=r['floor']); contain(c, r['level']); R('material.assign_material', products=[c], type='IfcMaterial', material=material(r['floor']))
for g in H['guards']:
    n, lv, xa, ya, xb, yb, za, zb = g; e = new('IfcRailing', n, lv, PredefinedType='GUARDRAIL'); place(e); d = math.hypot(xb - xa, yb - ya); nx, ny = -(yb - ya) / d * .012, (xb - xa) / d * .012; h = 1.07; v = [(xa - nx, ya - ny, za), (xb - nx, yb - ny, zb), (xb + nx, yb + ny, zb), (xa + nx, ya + ny, za)]; v += [(p[0], p[1], p[2] + h) for p in v]; rep(e, [brep(dict(v=v, f=[[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]))], 'Tessellation', 'glass'); contain(e, lv)
SAN = dict(wc='TOILETPAN', vanity='WASHHANDBASIN', vanity2='WASHHANDBASIN', bath_free='BATH', bath_built='BATH', shower='SHOWER')
for f in H['furniture']:
    k = f['kind']; e = new('IfcSanitaryTerminal' if k in SAN else 'IfcFurniture', f.get('id') or k, f['level'], ObjectType=k)
    if k in SAN: e.PredefinedType = SAN[k]
    z = (H['levels'][f['level']]['ffl'] if f['level'] in H['levels'] else 0) + (f.get('z') or 0); place(e, f['x'], f['y'], z, math.radians(f['rot'])); rep(e, [bx(-f['w'] / 2, -f['d'] / 2, f['w'] / 2, f['d'] / 2, 0, max(f['h'], .01))], sty='furn'); contain(e, f['level']); pset(e, 'Onuh_Concept', Representation='Envelope box; detailed form is in the Blender model')
m.write(PATH)
# ------------------------------------------------------------------ reopen and test
g = ifcopenshell.open(PATH); lg = ifcopenshell.validate.json_logger(); ifcopenshell.validate.validate(g, lg); import ifcopenshell.geom as geom
st = geom.settings(); it = geom.iterator(st, g, os.cpu_count() // 2, exclude=['IfcSpace', 'IfcOpeningElement']); n = 0; vol = {}; bad = []
if it.initialize():
    while True:
        s = it.get(); v = np.array(s.geometry.verts).reshape(-1, 3); fc = np.array(s.geometry.faces).reshape(-1, 3); n += 1; a_, b_, c_ = v[fc[:, 0]], v[fc[:, 1]], v[fc[:, 2]]; vol[g.by_id(s.id).Name] = float(np.einsum('ij,ij->i', a_, np.cross(b_, c_)).sum() / 6)
        if not len(fc): bad.append(s.id)
        if not it.next(): break
have = {e.Name for e in g.by_type('IfcElement') if e.Representation and not e.is_a('IfcOpeningElement')}; wbad = []
for w in H['walls']:
    x0, y0, x1, y1 = w['rect']; t = min(x1 - x0, y1 - y0); L = max(x1 - x0, y1 - y0); ex = t * (L * (w['z1'] - w['z0']) - sum(o['w'] * (min(o['z1'], w['z1']) - max(o['z0'], w['z0'])) for o in H['openings'] if o['wall'] == w['id']))
    if abs(vol.get(w['id'], 0) - ex) > .02: wbad.append((w['id'], round(vol.get(w['id'], 0), 3), round(ex, 3)))
fl = {k: round(sum(ue.get_psets(s)['Qto_SpaceBaseQuantities']['NetFloorArea'] for s in ST_.IsDecomposedBy[0].RelatedObjects if s.is_a('IfcSpace') and s.PredefinedType != 'PARKING'), 1) for ST_ in g.by_type('IfcBuildingStorey') if ST_.IsDecomposedBy for k in [ST_.Name]}
rpt = dict(schema=g.schema, entities=collections.Counter(e.is_a() for e in g.by_type('IfcProduct')), schema_errors=len(lg.statements), shapes_built=n, empty_shapes=len(bad), missing_shapes=sorted(have - set(vol)), wall_volume_mismatches=wbad, room_area_by_storey=fl, size_mb=round(os.path.getsize(PATH) / 1e6, 2)); json.dump(rpt, open(ROOT + '/output/data/ifc_check.json', 'w'), indent=1); print(json.dumps(rpt, indent=0)); [print(str(s)[:300]) for s in lg.statements[:5]]
