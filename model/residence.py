"""THE ONUH RESIDENCE - single editable source model (metres).

Every drawing, schedule, IFC, Blender scene and the web application is generated
from this file.  x = east, y = north, z = up (0.00 = finished grade at the house).
Origin = outside SW corner of the main block.  Edit, then run  build.ps1
"""
# ------------------------------------------------------------------ site
LOT = dict(w=18.288, d=36.576, x0=-2.92, y0=-12.48)      # 60 ft x 120 ft (provisional)
NORTH_ROTATION = 0.0        # degrees clockwise from true north to the +y axis; edit when the lot is known
LAT, LON, TZ_STD = 49.895, -97.138, -6                   # Winnipeg
SETBACKS_ASSUMED = dict(front=6.0, rear=7.5, side=1.2)   # UNVERIFIED - confirm with City of Winnipeg

# ------------------------------------------------------------------ levels: ffl, clear ceiling, top of wall
LEVELS = dict(
    B=dict(name='Basement', ffl=-2.50, ceil=2.70, top=0.60),
    G=dict(name='Ground floor', ffl=0.60, ceil=3.00, top=4.00),
    U=dict(name='Upper floor', ffl=4.00, ceil=2.70, top=6.75),
)
W, D, T = 13.8, 11.2, 0.40          # main block, exterior wall thickness
WALLS, OPENINGS, ROOMS, FURN, SOLIDS = [], [], [], [], []

def wall(id, lv, x0, y0, x1, y1, typ, out='', mat=None, z0=None, z1=None):
    L = LEVELS[lv]
    ext = typ.startswith('EXT')
    WALLS.append(dict(id=id, level=lv, rect=[x0, y0, x1, y1], type=typ, out=out, mat=mat,
        z0=L['ffl'] if z0 is None else z0,
        z1=(L['top'] if ext else L['ffl'] + L['ceil']) if z1 is None else z1))

def op(id, w, kind, a0, a1, sill, head, **k):
    """kind: window | door | opening ; a0,a1 = world coordinate along the wall ; sill/head above level FFL"""
    OPENINGS.append(dict(id=id, wall=w, kind=kind, a0=a0, a1=a1, sill=sill, head=head, **k))

def room(id, lv, name, poly, floor, use='living', ceil=None, finished=True):
    if len(poly) == 4 and not hasattr(poly[0], '__len__'):
        x0, y0, x1, y1 = poly; poly = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]
    ROOMS.append(dict(id=id, level=lv, name=name, poly=[list(p) for p in poly], floor=floor, use=use, ceil=ceil, finished=finished))

def f(id, lv, kind, x, y, w, d, h, rot=0, z=0, **k):
    """furniture: centre x,y ; w x d x h ; rot CCW degrees, 0 faces south, 90 east, 180 north, 270 west"""
    FURN.append(dict(id=id, level=lv, kind=kind, x=x, y=y, w=w, d=d, h=h, rot=rot, z=z, **k))

def box(id, lv, cat, x0, y0, x1, y1, z0, z1, mat, holes=None, ifc='IfcBuildingElementProxy', poly=None):
    SOLIDS.append(dict(id=id, level=lv, cat=cat, mat=mat, ifc=ifc, t='ext',
        poly=poly or [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], holes=holes or [], z0=z0, z1=z1))

def prof(id, lv, cat, axis, a0, a1, poly, mat, ifc='IfcBuildingElementProxy'):
    SOLIDS.append(dict(id=id, level=lv, cat=cat, mat=mat, ifc=ifc, t='prof', axis=axis, a0=a0, a1=a1, poly=poly))

def panel(id, lv, cat, x0, x1, z0, z1, y0, y1, holes, mat):
    """thin facade cladding on a north or south wall; holes = [(x0, x1, z0, z1)]"""
    q = lambda a, b, c, d: [[a, c], [b, c], [b, d], [a, d]]
    SOLIDS.append(dict(id=id, level=lv, cat=cat, mat=mat, ifc='IfcCovering', t='prof', axis='y', a0=y0, a1=y1, poly=q(x0, x1, z0, z1), holes=[q(*h) for h in holes]))

def mesh(id, lv, cat, v, fc, mat, ifc='IfcBuildingElementProxy'):
    SOLIDS.append(dict(id=id, level=lv, cat=cat, mat=mat, ifc=ifc, t='mesh', v=v, f=fc))

# ================================================================== EXTERIOR SHELL
for lv, m in (('B', 'plinth'), ('G', 'brick'), ('U', 'brick')):
    wall(f'{lv}-XS', lv, 0, 0, W, T, 'EXT-FDN' if lv == 'B' else 'EXT', 'S', m)
    wall(f'{lv}-XW', lv, 0, T, T, D - T, 'EXT-FDN' if lv == 'B' else 'EXT', 'W', m)
    ye = D - T if lv == 'U' else 13.0
    wall(f'{lv}-XE', lv, W - T, T, W, ye, 'EXT-FDN' if lv == 'B' else 'EXT', 'E', m)
    wall(f'{lv}-XN', lv, 0, D - T, W if lv == 'U' else 9.15, D, 'EXT-FDN' if lv == 'B' else 'EXT', 'N', m)
    if lv != 'U':      # study wing, with the control room beneath it
        wall(f'{lv}-SN', lv, 8.75, 13.0, W, 13.4, 'EXT-FDN' if lv == 'B' else 'EXT', 'NWE' if lv == 'G' else 'NE', 'plinth' if lv == 'B' else 'stone')
        wall(f'{lv}-SW', lv, 8.75, D, 9.15, 12.5, 'EXT-FDN' if lv == 'B' else 'EXT', 'W', 'plinth' if lv == 'B' else 'stone')
        wall(f'{lv}-SX', lv, 8.75, 12.5, 9.15, 13.0, 'EXT-FDN' if lv == 'B' else 'EXT', 'W', 'plinth' if lv == 'B' else 'stone')
wall('G-VN', 'G', 6.7, 12.5, 8.75, 12.9, 'EXT', 'N', 'cedar', z1=3.6)
for w_ in WALLS:
    if w_['id'] in ('G-SN', 'G-SW', 'G-SX'): w_['z1'] = 3.6
# garage
wall('G-GW', 'G', 0, D, 0.3, 17.7, 'EXT-GAR', 'W', 'stone', z0=0.10, z1=3.6)
wall('G-GE', 'G', 6.4, D, 6.7, 17.7, 'EXT-GAR', 'E', 'cedar', z0=0.10, z1=3.6)
wall('G-GN', 'G', 0, 17.7, 6.7, 18.0, 'EXT-GAR', 'NEW', 'stone', z0=0.10, z1=3.6)
# fellowship entrance wing (separate enclosed stair)
wall('B-FW', 'B', -1.7, 5.6, -1.4, 12.5, 'EXT-FDN', 'W', 'cedar', z1=2.6)
wall('B-FS', 'B', -1.4, 5.6, 0, 5.9, 'EXT-FDN', 'S', 'cedar', z1=2.6)
wall('B-FN', 'B', -1.4, 12.2, 0, 12.5, 'EXT-FDN', 'N', 'cedar', z1=2.6)

# ================================================================== INTERIOR WALLS
I, A2 = 'INT', 'ACOUSTIC'
# basement
wall('B-01', 'B', .4, 5.55, 7.8, 5.75, A2)                 # fellowship hall north
wall('B-02', 'B', 7.6, .4, 7.8, 5.55, A2)                  # fellowship hall east (cross wall)
wall('B-03', 'B', 7.8, 2.2, 8.8, 2.35, I)
wall('B-04', 'B', 8.8, .4, 9.0, 5.35, A2)                  # prayer / storage west
wall('B-05', 'B', 9.0, 3.9, 13.4, 4.05, A2)
wall('B-06', 'B', 8.8, 5.35, 13.4, 5.65, 'STUDIO')         # decoupled double stud
wall('B-07', 'B', 8.8, 5.65, 9.1, 10.8, 'STUDIO')
wall('B-08', 'B', 10.65, 5.65, 10.85, 7.75, 'STUDIO')
wall('B-09', 'B', 9.1, 7.75, 13.25, 8.05, 'STUDIO')
wall('B-10', 'B', 13.25, 5.65, 13.4, 13.0, 'STUDIO-LINER')
wall('B-11', 'B', 9.15, 12.85, 13.25, 13.0, 'STUDIO-LINER')
wall('B-12', 'B', .4, 7.7, 4.25, 7.85, I)
wall('B-13', 'B', 2.4, 7.85, 2.55, 10.8, I)
wall('B-14', 'B', 4.1, 7.85, 4.25, 10.8, I)
wall('B-15', 'B', 4.1, 6.95, 6.7, 7.1, A2)                 # private stair door wall
wall('B-16', 'B', 4.1, 7.1, 4.25, 7.7, A2)
wall('B-17', 'B', 6.55, 7.1, 6.7, 10.8, A2)
wall('B-18', 'B', 5.33, 7.1, 5.45, 9.62, I)
# ground
wall('G-01', 'G', .4, 5.5, 2.45, 5.64, I)
wall('G-02', 'G', 9.0, 5.5, 13.4, 5.64, A2)
wall('G-03', 'G', 4.1, 5.5, 4.25, 10.8, I)
wall('G-04', 'G', 2.3, 5.64, 2.45, 8.0, I)
wall('G-05', 'G', .4, 8.0, 4.1, 8.15, I)
wall('G-06', 'G', 9.0, 5.64, 9.15, 10.8, A2)
wall('G-07', 'G', 9.15, 7.85, 13.4, 8.0, A2)
wall('G-08', 'G', 10.75, 5.64, 10.9, 7.85, I)
wall('G-09', 'G', 9.15, 8.95, 9.9, 9.1, I)
wall('G-10', 'G', 9.75, 9.1, 9.9, 10.8, A2)
wall('G-11', 'G', 9.15, 10.65, 9.75, 10.8, I)
# upper
wall('U-01', 'U', .4, 5.4, 13.4, 5.54, I)
wall('U-02', 'U', 4.05, .4, 4.2, 5.4, I)
wall('U-03', 'U', 7.75, .4, 7.9, 5.4, I)
wall('U-04', 'U', 2.9, 5.54, 3.05, 7.4, I)
wall('U-05', 'U', .4, 7.4, 4.25, 7.55, I)
wall('U-06', 'U', 4.1, 7.55, 4.25, 10.8, I)
wall('U-07', 'U', 6.55, 8.75, 9.0, 8.9, I)
wall('U-08', 'U', 6.55, 8.9, 6.7, 10.8, I)
wall('U-09', 'U', 9.0, 5.54, 9.15, 10.8, I)
wall('U-10', 'U', 9.15, 7.55, 13.4, 7.7, I)

# ================================================================== WINDOWS
# basement: heads sit just under the ceiling, light arrives through planted wells
op('W-B1', 'B-XS', 'window', .9, 4.3, .85, 2.45, lites=3, note='Hall south, garden well')
op('W-B2', 'B-XW', 'window', 1.2, 4.2, .85, 2.45, lites=3, note='Hall west well')
op('W-B3', 'B-XS', 'window', 9.6, 12.6, .85, 2.45, lites=3, note='Prayer room south well')
op('W-B4', 'B-XE', 'window', 1.2, 2.8, .85, 2.45, lites=1, note='Prayer room east well')
op('W-B5', 'B-FW', 'window', 6.4, 11.4, 3.7, 4.6, lites=5, privacy=True, note='Guest stair high strip')
# ground
op('W-G1', 'G-XS', 'window', .9, 4.5, 1.05, 2.75, lites=3, note='Kitchen garden window')
op('W-G2', 'G-XW', 'window', 1.2, 2.9, 1.05, 2.75, lites=2, note='Kitchen west')
op('W-G3', 'G-XS', 'window', 9.0, 13.35, .08, 2.8, lites=3, note='Living, corner window south')
op('W-G4', 'G-XE', 'window', .5, 3.3, .08, 2.8, lites=2, note='Living, corner window east')
op('W-G5', 'G-SN', 'window', 9.8, 12.9, .70, 2.7, lites=3, note='Reading room north light')
op('W-G6', 'G-XE', 'window', 8.4, 10.4, .45, 2.7, lites=2, note='Reading room side window')
op('W-G7', 'G-GW', 'window', 13.6, 16.4, 2.2, 2.9, lites=3, privacy=True, note='Garage high strip')
# upper
op('W-U1', 'U-XS', 'window', .9, 3.6, .55, 2.45, lites=2, note='Visitor room 1 south')
op('W-U2', 'U-XW', 'window', 1.4, 3.2, .85, 2.45, lites=2, note='Visitor room 1 west')
op('W-U3', 'U-XS', 'window', 4.7, 7.3, .55, 2.45, lites=2, note="Chiziterem's south")
op('W-U4', 'U-XS', 'window', 9.0, 13.35, .30, 2.45, lites=3, note='Primary, corner south')
op('W-U5', 'U-XE', 'window', .5, 3.9, .30, 2.45, lites=2, note='Primary, corner east (sunrise)')
op('W-U6', 'U-XE', 'window', 6.15, 6.95, 1.0, 2.45, lites=1, privacy=True, note='Dressing')
op('W-U7', 'U-XE', 'window', 8.4, 10.2, .85, 2.45, lites=2, privacy=True, note='Ensuite, above bath')
op('W-U8', 'U-XN', 'window', 11.0, 12.4, 1.6, 2.45, lites=1, privacy=True, note='Ensuite high')
op('W-U9', 'U-XN', 'window', 7.2, 8.6, 1.15, 2.45, lites=1, note='Laundry')
op('W-U10', 'U-XN', 'window', 4.5, 6.3, .40, 2.55, lites=2, note='Stair landing tall window')
op('W-U11', 'U-XN', 'window', 1.0, 3.4, .75, 2.45, lites=2, note='Visitor room 2 north')
op('W-U12', 'U-XW', 'window', 8.8, 10.3, .85, 2.45, lites=1, note='Visitor room 2 west')
op('W-U13', 'U-XW', 'window', 6.0, 7.0, 1.35, 2.45, lites=1, privacy=True, note='Family bathroom')

# ================================================================== DOORS & OPENINGS
# links = the two spaces each door joins (drives circulation tests)
op('D-G01', 'G-VN', 'door', 6.85, 8.60, 0, 2.55, style='entry', leaf=1.07, links=['EXT', 'G-VEST'], mat='walnut')
op('D-G02', 'G-XN', 'door', 6.95, 8.45, 0, 2.45, style='glazed2', links=['G-VEST', 'G-HALL'])
op('D-G03', 'G-XN', 'door', 2.5, 3.42, 0, 2.10, style='fire', links=['G-MUD', 'G-GAR'], swing='S')
op('D-G04', 'G-GN', 'door', .9, 5.8, -.5, 1.9, style='garage', links=['EXT', 'G-GAR'])
op('D-G05', 'G-XS', 'door', 5.2, 8.1, 0, 2.8, style='slider', links=['G-LDK', 'EXT-PATIO'])
op('D-G06', 'G-04', 'door', 6.3, 7.1, 0, 2.2, style='pocket', links=['G-PAN', 'G-PASS'])
op('D-G07', 'G-05', 'door', 2.75, 3.65, 0, 2.2, style='leaf', links=['G-PASS', 'G-MUD'], swing='N', hinge=1)
op('O-G08', 'G-03', 'opening', 5.72, 6.95, 0, 2.5, links=['G-PASS', 'G-HALL'])
op('D-G09', 'G-06', 'door', 5.95, 6.75, 0, 2.2, style='leaf', links=['G-HALL', 'G-PWD'], swing='E')
op('D-G10', 'G-06', 'door', 8.03, 8.93, 0, 2.4, style='leaf', links=['G-HALL', 'G-OFF'], swing='E', acoustic=True)
op('D-G11', 'G-06', 'door', 9.15, 10.6, 0, 2.4, style='closet', links=['G-HALL', 'G-COAT'])
op('D-G12', 'G-07', 'door', 11.55, 12.40, 0, 2.2, style='leaf', links=['G-OFF', 'G-ARCH'], swing='S')
op('D-U01', 'U-01', 'door', 3.10, 3.95, 0, 2.2, style='leaf', links=['U-GAL', 'U-BED3'], swing='S', hinge=1)
op('D-U02', 'U-01', 'door', 4.40, 5.25, 0, 2.2, style='leaf', links=['U-GAL', 'U-CHIZ'], swing='S')
op('D-U03', 'U-01', 'door', 8.00, 8.90, 0, 2.2, style='leaf', links=['U-GAL', 'U-PRIM'], swing='S')
op('D-U04', 'U-01', 'door', 11.05, 11.90, 0, 2.2, style='pocket', links=['U-PRIM', 'U-DRESS'])
op('D-U05', 'U-10', 'door', 11.05, 11.90, 0, 2.2, style='pocket', links=['U-DRESS', 'U-ENS'])
op('D-U06', 'U-04', 'door', 6.05, 6.85, 0, 2.2, style='pocket', links=['U-GAL', 'U-BATH'])
op('D-U07', 'U-05', 'door', 3.15, 3.95, 0, 2.2, style='leaf', links=['U-GAL', 'U-BED4'], swing='N', hinge=1)
op('D-U08', 'U-07', 'door', 7.95, 8.75, 0, 2.2, style='pocket', links=['U-GAL', 'U-LAUN'])
op('D-B01', 'B-FN', 'door', -1.2, -.2, 2.5, 4.65, style='entry', leaf=1.0, links=['EXT', 'B-GST'], mat='walnut')
op('D-B02', 'B-XW', 'door', 6.1, 7.1, 0, 2.15, style='fire', links=['B-GST', 'B-LOB'], swing='E', hinge=0)
op('D-B03', 'B-01', 'door', .65, 2.15, 0, 2.2, style='double', links=['B-LOB', 'B-HALL'], swing='N', acoustic=True)
op('D-B04', 'B-02', 'door', .50, 1.30, 0, 2.1, style='pocket', links=['B-HALL', 'B-CHR'])
op('D-B05', 'B-12', 'door', 1.45, 2.30, 0, 2.1, style='leaf', links=['B-LOB', 'B-MECH'], swing='S', hinge=1)
op('D-B06', 'B-12', 'door', 2.75, 3.65, 0, 2.1, style='pocket', links=['B-LOB', 'B-BATH'])
op('D-B07', 'B-15', 'door', 5.52, 6.42, 0, 2.1, style='fire', links=['B-COR', 'B-STR'], swing='S', acoustic=True, note='Private family door, lockable')
op('D-B08', 'B-04', 'door', 2.55, 3.45, 0, 2.1, style='leaf', links=['B-COR', 'B-PRAY'], swing='E', acoustic=True)
op('D-B09', 'B-04', 'door', 4.25, 5.10, 0, 2.1, style='leaf', links=['B-COR', 'B-STO'], swing='E')
op('D-B10', 'B-07', 'door', 5.90, 6.85, 0, 2.1, style='studio', links=['B-COR', 'B-LOCK'], swing='E', acoustic=True)
op('D-B11', 'B-09', 'door', 9.35, 10.30, 0, 2.1, style='studio', links=['B-LOCK', 'B-CTRL'], swing='N', acoustic=True)
op('D-B12', 'B-08', 'door', 6.70, 7.60, 0, 2.1, style='studio', links=['B-LOCK', 'B-BOOTH'], swing='W', acoustic=True)
op('W-B6', 'B-09', 'window', 11.0, 12.9, .95, 2.05, lites=1, studio=True, note='Acoustic observation window')

# ================================================================== ROOMS
OAK, TILE, CPT, CONC = 'oak', 'tile', 'carpet', 'concrete'
room('G-VEST', 'G', 'Vestibule', [6.7, 11.2, 8.75, 12.5], TILE, 'circ')
room('G-HALL', 'G', 'Foyer & stair hall', [4.25, 5.64, 9.0, 10.8], OAK, 'circ')
room('G-LDK', 'G', 'Living, dining & kitchen', [[.4, .4], [13.4, .4], [13.4, 5.5], [9.0, 5.5], [9.0, 5.64], [4.25, 5.64], [4.25, 5.5], [4.1, 5.5], [4.1, 5.64], [2.45, 5.64], [2.45, 5.5], [.4, 5.5]], OAK)
room('G-PASS', 'G', 'Family passage', [2.45, 5.64, 4.1, 8.0], TILE, 'circ')
room('G-PAN', 'G', 'Walk-in pantry', [.4, 5.64, 2.3, 8.0], TILE, 'service')
room('G-MUD', 'G', 'Mudroom', [.4, 8.15, 4.1, 10.8], TILE, 'service')
room('G-PWD', 'G', 'Powder room', [9.15, 5.64, 10.75, 7.85], TILE, 'bath')
room('G-ARCH', 'G', 'Family archive', [10.9, 5.64, 13.4, 7.85], OAK, 'service')
room('G-COAT', 'G', 'Coats', [9.15, 9.1, 9.75, 10.65], OAK, 'service')
room('G-OFF', 'G', 'Family reading room', [[9.15, 8.0], [13.4, 8.0], [13.4, 13.0], [9.15, 13.0], [9.15, 10.8], [9.9, 10.8], [9.9, 8.95], [9.15, 8.95]], OAK)
room('G-GAR', 'G', 'Double garage', [.3, 11.2, 6.4, 17.7], CONC, 'garage', finished=False)
room('U-GAL', 'U', 'Gallery', [[3.05, 5.54], [9.0, 5.54], [9.0, 8.75], [7.6, 8.75], [7.6, 7.1], [5.4, 7.1], [5.4, 7.38], [4.25, 7.38], [4.25, 7.4], [3.05, 7.4]], OAK, 'circ')
room('U-PRIM', 'U', "Frank & Glory's bedroom", [7.9, .4, 13.4, 5.4], OAK, 'bed')
room('U-DRESS', 'U', 'Dressing room', [9.15, 5.54, 13.4, 7.55], OAK, 'service')
room('U-ENS', 'U', "Frank & Glory's ensuite", [9.15, 7.7, 13.4, 10.8], TILE, 'bath')
room('U-CHIZ', 'U', "Chiziterem's bedroom", [4.2, .4, 7.75, 5.4], OAK, 'bed')
room('U-BED3', 'U', 'Visitor room 1', [.4, .4, 4.05, 5.4], OAK, 'bed')
room('U-BED4', 'U', 'Visitor room 2', [.4, 7.55, 4.1, 10.8], OAK, 'bed')
room('U-BATH', 'U', 'Family bathroom', [.4, 5.54, 2.9, 7.4], TILE, 'bath')
room('U-LAUN', 'U', 'Laundry', [6.7, 8.9, 9.0, 10.8], TILE, 'service')
room('B-GST', 'B', 'Fellowship entrance stair', [-1.4, 5.9, 0, 12.2], TILE, 'circ')
room('B-LOB', 'B', 'Guest lobby & coats', [.4, 5.75, 4.1, 7.7], TILE, 'circ')
room('B-COR', 'B', 'Lower passage', [[4.1, 5.75], [7.8, 5.75], [7.8, 2.35], [8.8, 2.35], [8.8, 7.1], [6.7, 7.1], [6.7, 6.95], [4.1, 6.95]], OAK, 'circ')
room('B-HALL', 'B', 'Fellowship hall', [.4, .4, 7.6, 5.55], OAK)
room('B-CHR', 'B', 'Chair store', [7.8, .4, 8.8, 2.2], OAK, 'service')
room('B-PRAY', 'B', 'Prayer & counselling', [9.0, .4, 13.4, 3.9], CPT)
room('B-STO', 'B', 'Ministry equipment', [9.0, 4.05, 13.4, 5.35], TILE, 'service')
room('B-LOCK', 'B', 'Sound lock', [9.1, 5.65, 10.65, 7.75], CPT, 'studio', 2.5)
room('B-BOOTH', 'B', 'Vocal booth', [10.85, 5.65, 13.25, 7.75], CPT, 'studio', 2.5)
room('B-CTRL', 'B', 'Production studio', [[9.1, 8.05], [13.25, 8.05], [13.25, 12.85], [9.15, 12.85], [9.15, 10.8], [9.1, 10.8]], OAK, 'studio', 2.5)
room('B-MECH', 'B', 'Mechanical', [.4, 7.85, 2.4, 10.8], CONC, 'service')
room('B-BATH', 'B', 'Guest bathroom', [2.55, 7.85, 4.1, 10.8], TILE, 'bath')
room('B-KIT', 'B', 'Kitchenette', [6.7, 7.1, 8.8, 10.8], TILE, 'service')
room('B-STR', 'B', 'Private stair', [4.25, 7.1, 6.55, 10.8], OAK, 'circ')
# open-plan connections with no door
OPEN_LINKS = [('G-LDK', 'G-HALL'), ('G-LDK', 'G-PASS'), ('B-LOB', 'B-COR'), ('B-COR', 'B-KIT'),
              ('G-HALL', 'U-GAL'), ('G-HALL', 'B-STR')]
OVERHEAD_VOID = dict(id='Stair and lantern void', level='U', poly=[[4.25, 7.38], [5.4, 7.38], [5.4, 7.1], [7.6, 7.1], [7.6, 8.75], [6.55, 8.75], [6.55, 10.8], [4.25, 10.8]])

# ================================================================== FLOORS, CEILINGS
SH = [[4.25, 7.1], [6.55, 7.1], [6.55, 10.8], [4.25, 10.8]]
main_in = [[0, 0], [W, 0], [W, D], [0, D]]
wing = [[0, 0], [W, 0], [W, 13.4], [8.75, 13.4], [8.75, D], [0, D]]
box('B-SLAB', 'B', 'floor', 0, 0, 0, 0, -2.70, -2.52, 'concrete', ifc='IfcSlab', poly=wing)
box('B-SLABF', 'B', 'floor', -1.7, 5.6, 0, 12.5, -2.70, -2.52, 'concrete', ifc='IfcSlab')
box('G-SLAB', 'G', 'floor', 0, 0, 0, 0, .20, .58, 'ceiling', [SH], 'IfcSlab', [[T, T], [W - T, T], [W - T, 13.0], [9.15, 13.0], [9.15, 10.8], [T, 10.8]])
box('G-SLABV', 'G', 'floor', 6.7, D, 8.75, 12.5, .20, .58, 'concrete', ifc='IfcSlab')
box('G-SLABN', 'G', 'floor', 6.95, 10.8, 8.45, D, .40, .60, 'oak', ifc='IfcSlab')
box('G-SLABG', 'G', 'floor', .3, D, 6.4, 17.7, -.10, .10, 'concrete', ifc='IfcSlab')
box('U-SLAB', 'U', 'floor', 0, 0, 0, 0, 3.60, 3.98, 'ceiling', [OVERHEAD_VOID['poly']], 'IfcSlab', [[T, T], [W - T, T], [W - T, D], [9.15, D], [9.15, 10.8], [T, 10.8]])
LAN = [4.6, 5.65, 9.0, 8.0]        # roof lantern
box('U-CEIL', 'U', 'ceiling', 0, 0, 0, 0, 6.70, 6.75, 'ceiling', [[[LAN[0], LAN[1]], [LAN[2], LAN[1]], [LAN[2], LAN[3]], [LAN[0], LAN[3]]]], 'IfcCovering', main_in)
box('B-CEILS', 'B', 'ceiling', 9.1, 5.65, 13.4, 13.0, .0, .05, 'ceiling', ifc='IfcCovering')   # resilient studio ceiling
box('G-CEILW', 'G', 'ceiling', 0, 0, 0, 0, 3.58, 3.60, 'ceiling', None, 'IfcCovering', [[.3, D], [13.4, D], [13.4, 13.0], [9.15, 13.0], [9.15, 12.5], [6.4, 12.5], [6.4, 17.7], [.3, 17.7]])

# ================================================================== STAIRS
STAIRS = []
def flight(id, lv, x0, x1, ys, dirn, zs, n, rise, going, mat='oak'):
    """n risers from (ys, zs) walking in direction dirn (+1 north / -1 south), rise signed positive up"""
    th = .22                       # waist; the last riser is the edge of the floor or landing above
    top, y, z = [[ys, zs]], ys, zs
    for i in range(n):
        z += rise
        if i < n - 1: top.append([y, z]); y += dirn * going; top.append([y, z])
    ye = y
    bot = [[ye, z - rise - th], [ys + dirn * .25, zs]]
    prof(id, lv, 'stair', 'x', x0, x1, [[round(a, 4), round(b, 4)] for a, b in top + bot], mat, 'IfcStairFlight')
    STAIRS.append(dict(id=id, level=lv, x0=x0, x1=x1, y0=ys, y1=ye, z0=zs, z1=round(z, 4), risers=n, rise=abs(rise), going=going, dir=dirn))
RU, RB, RG, GO = 3.40 / 19, 3.10 / 17, 2.50 / 14, .28
flight('ST-U1', 'G', 5.45, 6.55, 7.10, 1, .60, 10, RU, GO)
flight('ST-U2', 'G', 4.25, 5.35, 9.62, -1, .60 + 10 * RU, 9, RU, GO)
box('ST-UL', 'G', 'stair', 4.25, 9.62, 6.55, 10.8, .60 + 10 * RU - .25, .60 + 10 * RU, 'oak', ifc='IfcSlab')
flight('ST-B1', 'B', 4.25, 5.33, 9.62, -1, .60 - 10 * RB, 10, RB, GO)
flight('ST-B2', 'B', 5.45, 6.55, 7.94, 1, -2.50, 7, RB, GO)
box('ST-BL', 'B', 'stair', 4.25, 9.62, 6.55, 10.8, .60 - 10 * RB - .25, .60 - 10 * RB, 'oak', ifc='IfcSlab')
flight('ST-F1', 'B', -1.4, 0, 7.20, 1, -2.50, 14, RG, GO, 'stone_floor')
box('ST-FL', 'B', 'stair', -1.4, 10.84, 0, 12.2, -.25, 0, 'stone_floor', ifc='IfcSlab')
# glass guards: x0,y0,x1,y1,z_base0,z_base1
GUARDS = [('GR-1', 'U', 5.40, 7.10, 7.60, 7.10, 4.0, 4.0), ('GR-2', 'U', 7.60, 7.10, 7.60, 8.75, 4.0, 4.0),
          ('GR-4', 'U', 5.40, 7.10, 5.40, 9.62, 4.0, .60 + 10 * RU), ('GR-5', 'G', 6.55, 7.10, 6.55, 9.62, .60 + RU, .60 + 10 * RU),
          ('GR-6', 'G', 6.55, 9.62, 6.55, 10.8, .60 + 10 * RU, .60 + 10 * RU), ('GR-7', 'G', 5.40, 7.10, 5.40, 7.45, .60, .60)]

# ================================================================== ROOFS
E = .9; ez, slope = 6.95, 3 / 12
ROOF = dict(eave=E, slope=slope, z_eave=ez, ridge=ez + slope * (D / 2 + E))
box('R-SOFFIT', 'R', 'roof', 0, 0, 0, 0, 6.75, 6.79, 'soffit', [[[LAN[0], LAN[1]], [LAN[2], LAN[1]], [LAN[2], LAN[3]], [LAN[0], LAN[3]]]], 'IfcCovering', [[-E, -E], [W + E, -E], [W + E, D + E], [-E, D + E]])
HIP = dict(x0=-E, y0=-E, x1=W + E, y1=D + E, z=ez, slope=slope, hole=LAN, base=6.79)       # meshed by compile.py
# lantern
l0, l1, l2, l3 = LAN
for n_, r_ in (('S', (l0, l1, l2, l1 + .14)), ('N', (l0, l3 - .14, l2, l3)), ('W', (l0, l1 + .14, l0 + .14, l3 - .14)), ('E', (l2 - .14, l1 + .14, l2, l3 - .14))):
    WALLS.append(dict(id='R-L' + n_, level='R', rect=list(r_), type='LANTERN', out=n_, mat='metal', z0=6.75, z1=9.42))
op('W-L1', 'R-LS', 'window', l0 + .16, l2 - .16, 2.03, 2.64, lites=5, note='Lantern south')
op('W-L2', 'R-LN', 'window', l0 + .16, l2 - .16, 1.55, 2.64, lites=5, note='Lantern north')
op('W-L3', 'R-LW', 'window', l1 + .18, l3 - .18, 2.03, 2.64, lites=3, note='Lantern west')
op('W-L4', 'R-LE', 'window', l1 + .18, l3 - .18, 2.03, 2.64, lites=3, note='Lantern east')
box('R-LROOF', 'R', 'roof', l0 - .55, l1 - .55, l2 + .55, l3 + .55, 9.42, 9.58, 'metal', ifc='IfcRoof')
box('R-LSOFF', 'R', 'roof', l0 - .53, l1 - .53, l2 + .53, l3 + .53, 9.39, 9.42, 'soffit', ifc='IfcCovering')
# front wing: one continuous low roof over garage, porch and study
FW = [[-.6, D], [W + .6, D], [W + .6, 14.0], [9.6, 14.0], [9.6, 14.9], [7.3, 14.9], [7.3, 18.6], [-.6, 18.6]]
box('R-FRONT', 'R1', 'roof', 0, 0, 0, 0, 3.64, 3.98, 'metal', ifc='IfcRoof', poly=FW)
box('R-FRONTS', 'R1', 'roof', 0, 0, 0, 0, 3.60, 3.64, 'soffit', ifc='IfcCovering', poly=[[x + (.02 if x < 1 else -.02), y - (.02 if y > 12 else 0)] for x, y in FW])
box('R-GUEST', 'R1', 'roof', -2.0, 5.3, 0, 13.7, 2.64, 2.86, 'metal', ifc='IfcRoof')
box('R-GUESTS', 'R1', 'roof', -1.98, 5.32, 0, 13.68, 2.60, 2.64, 'soffit', ifc='IfcCovering')
# south horizontals: solar canopies and the covered patio
box('R-PATIO', 'R1', 'roof', 4.6, -3.9, 8.6, 0, 3.52, 3.76, 'metal', [[[5.3, -3.2], [7.9, -3.2], [7.9, -2.0], [5.3, -2.0]]], 'IfcRoof')
box('R-PATIOS', 'R1', 'roof', 4.62, -3.88, 8.58, 0, 3.48, 3.52, 'soffit', [[[5.3, -3.2], [7.9, -3.2], [7.9, -2.0], [5.3, -2.0]]], 'IfcCovering')
box('R-PATIOG', 'R1', 'glass', 5.3, -3.2, 7.9, -2.0, 3.70, 3.73, 'glass', ifc='IfcWindow')
for nm, xa, xb in (('K', -.1, 4.6), ('L', 8.6, 13.9)):
    box(f'SH-{nm}F', 'R1', 'shade', xa, -1.0, xb, -.94, 3.50, 3.68, 'metal', ifc='IfcShadingDevice')
    n = 7
    for i in range(n): box(f'SH-{nm}{i}', 'R1', 'shade', xa, -.88 + i * .125, xb, -.84 + i * .125, 3.52, 3.66, 'cedar', ifc='IfcShadingDevice')
    for j in range(4):
        xx = xa + .02 + j * (xb - xa - .1) / 3
        box(f'SH-{nm}B{j}', 'R1', 'shade', xx, -.94, xx + .06, 0, 3.50, 3.68, 'metal', ifc='IfcShadingDevice')
for i, (x, y) in enumerate([(4.75, -3.75), (8.33, -3.75)]): box(f'C-P{i}', 'G', 'column', x, y, x + .12, y + .12, .55, 3.48, 'metal', ifc='IfcColumn')
box('C-E1', 'G', 'column', 9.36, 14.62, 9.48, 14.74, .55, 3.60, 'metal', ifc='IfcColumn')
box('C-F1', 'G', 'column', -1.86, 13.5, -1.76, 13.6, 0, 2.60, 'metal', ifc='IfcColumn')
box('CH-1', 'G', 'hearth', 9.95, 5.12, 12.45, 5.5, .60, 3.60, 'stone', ifc='IfcBuildingElementProxy')

# ================================================================== SITE
lx0, ly0, lx1, ly1 = LOT['x0'], LOT['y0'], LOT['x0'] + LOT['w'], LOT['y0'] + LOT['d']
WELLS = [('WW-1', .6, -1.6, 4.45, 0, 'S'), ('WW-2', -1.35, .9, 0, 4.5, 'W'), ('WW-3', 9.3, -1.4, 12.9, 0, 'S'), ('WW-4', W, .9, W + 1.0, 3.1, 'E')]
for id_, x0, y0, x1, y1, sd in WELLS:
    box(id_ + 'F', 'S', 'well', x0, y0, x1, y1, -1.85, -1.75, 'gravel')
    t_ = .15
    if sd in 'SW': box(id_ + 'a', 'S', 'well', x0, y0, x0 + t_, y1, -1.75, .08, 'stone')
    if sd in 'SE': box(id_ + 'b', 'S', 'well', x1 - t_, y0, x1, y1, -1.75, .08, 'stone')
    if sd == 'S':
        box(id_ + 'c', 'S', 'well', x0 + t_, y0, x1 - t_, y0 + t_, -1.75, .08, 'stone')
        box(id_ + 'd', 'S', 'well', x0 + t_, y0 + t_, x1 - t_, y0 + .62, -1.75, -.85, 'stone')     # planted terrace
    else:
        box(id_ + 'c', 'S', 'well', x0 + (t_ if sd == 'W' else 0), y0, x1 - (0 if sd == 'W' else t_), y0 + t_, -1.75, .08, 'stone')
        box(id_ + 'd', 'S', 'well', x0 + (t_ if sd == 'W' else 0), y1 - t_, x1 - (0 if sd == 'W' else t_), y1, -1.75, .08, 'stone')
hw = lambda a: [[a[0], a[1]], [a[2], a[1]], [a[2], a[3]], [a[0], a[3]]]
PAVE = dict(drive=[.4, 18.0, 6.3, ly1], walk=[7.1, 14.9, 8.5, ly1], guest=[-2.3, 13.7, -.9, ly1], terrace=[9.2, -7.6, 14.2, -2.6], link=[8.6, -5.2, 9.2, -4.0])
FOOT = [[0, 0], [W, 0], [W, 13.4], [8.75, 13.4], [8.75, 14.9], [6.7, 14.9], [6.7, 18.0], [0, 18.0], [0, 12.5], [-1.7, 12.5], [-1.7, 5.6], [0, 5.6]]
GROUND = dict(lot=[lx0, ly0, lx1, ly1], foot=FOOT)     # lawn is computed in compile.py
box('S-DRIVE', 'S', 'paving', *PAVE['drive'], -.12, -.01, 'paver_dark')
box('S-GUEST', 'S', 'paving', *PAVE['guest'], -.12, 0.0, 'paver')
box('S-GPAD', 'S', 'paving', -1.7, 12.5, 0, 13.7, -.12, 0.0, 'paver')
box('S-TERR', 'S', 'paving', *PAVE['terrace'], -.12, 0.02, 'paver')
box('S-LINK', 'S', 'paving', *PAVE['link'], -.12, 0.02, 'paver')
box('S-PORCH', 'S', 'paving', 6.7, 12.9, 9.6, 14.9, 0, .57, 'paver', poly=[[6.7, 12.9], [8.75, 12.9], [8.75, 13.4], [9.6, 13.4], [9.6, 14.9], [6.7, 14.9]])
prof('S-WALK', 'S', 'paving', 'x', *(PAVE['walk'][0], PAVE['walk'][2]), [[14.9, -.1], [ly1, -.1], [ly1, .03], [14.9, .57]], 'paver')
box('S-DECK', 'S', 'paving', 4.6, -3.9, 8.6, 0, .02, .57, 'deck')
for i in range(2): box(f'S-DST{i}', 'S', 'paving', 5.0, -3.9 - .32 * (i + 1), 8.2, -3.9 - .32 * i, 0, .57 - .19 * (i + 1), 'deck')
box('S-WALK2', 'S', 'street', lx0 - 14, ly1, lx1 + 14, ly1 + 1.6, -.12, 0, 'concrete')
box('S-BLVD', 'S', 'street', lx0 - 14, ly1 + 1.6, lx1 + 14, ly1 + 4.2, -.14, -.03, 'grass')
box('S-ROAD', 'S', 'street', lx0 - 14, ly1 + 4.2, lx1 + 14, ly1 + 12, -.25, -.12, 'asphalt')
for id_, r in (('S', [lx0, ly0, lx1, ly0 + .08]), ('W', [lx0, ly0 + .08, lx0 + .08, 11.0]), ('E', [lx1 - .08, ly0 + .08, lx1, 11.0])):
    box('S-FEN' + id_, 'S', 'fence', *r, 0, 1.83, 'cedar')
# side gates keep the backyard private from fellowship guests
box('S-GATEW', 'S', 'fence', lx0 + .08, 5.0, -1.7, 5.06, 0, 1.83, 'cedar'); box('S-GATEE', 'S', 'fence', W, 10.94, lx1 - .08, 11.0, 0, 1.83, 'cedar')
TREES = [(16.6, -14.5, 7.5, 'tree'), (-1.2, -10.8, 6.5, 'tree'), (13.6, -10.9, 5.5, 'tree'), (14.0, 19.6, 5.0, 'tree'), (17.5, 26.5, 8, 'tree'), (-5, 26.5, 8.5, 'tree'),
         (-6.5, -8, 9, 'tree'), (19.5, -6, 9, 'tree'), (5, -17.5, 8.5, 'tree'), (12, -18, 9.5, 'tree'), (-3.5, -17, 9, 'tree')]
BEDS = [('BD-1', 9.75, 13.5, 13.8, 15.2), ('BD-2', 6.45, 18.4, 6.95, 23.6), ('BD-3', 8.75, 16.2, 9.35, 23.6), ('BD-4', lx0 + .1, ly0 + .1, lx1 - .1, ly0 + .95), ('BD-5', W + .55, 4.0, lx1 - .1, 10.5), ('BD-6', 14.35, -7.6, lx1 - .1, -2.6)]
PLAY = [-2.3, -9.9, 2.6, -6.2]
SNOW = [('Snow storage', 10.0, 16.6, 14.8, 23.4), ('Snow storage', 4.9, 21.6, 6.2, 23.9)]

# ================================================================== FURNITURE & EQUIPMENT
# --- kitchen
f('K-S', 'G', 'kitchen_run', 2.60, .725, 4.20, .65, .92, 180, items='sink')
f('K-W', 'G', 'kitchen_run', .725, 2.95, 3.80, .65, .92, 90, items='hob')
f('K-T', 'G', 'tall_units', 1.35, 5.17, 1.90, .65, 2.60, 0)
f('K-I', 'G', 'island', 3.05, 3.30, 2.40, 1.10, .92, 90)
for i, y in enumerate((2.5, 3.3, 4.1)): f(f'K-ST{i}', 'G', 'stool', 3.92, y, .42, .45, .95, 270)
f('L-PK', 'G', 'pendant_row', 3.05, 3.30, 2.0, .2, .3, 90, z=1.75)
# --- dining
f('D-T', 'G', 'dining_table', 6.65, 2.90, 2.40, 1.00, .75, 90)
for i, y in enumerate((2.15, 2.9, 3.65)):
    f(f'D-CW{i}', 'G', 'dining_chair', 5.98, y, .48, .52, .82, 90); f(f'D-CE{i}', 'G', 'dining_chair', 7.32, y, .48, .52, .82, 270)
f('D-CN', 'G', 'dining_chair', 6.65, 4.32, .48, .52, .82, 0); f('D-CS', 'G', 'dining_chair', 6.65, 1.48, .48, .52, .82, 180)
f('L-DN', 'G', 'pendant_linear', 6.65, 2.90, 1.6, .1, .12, 90, z=1.65)
# --- living
f('V-S', 'G', 'sofa', 9.15, 2.75, 2.60, .95, .78, 90)
f('V-R', 'G', 'rug', 10.85, 2.75, 3.6, 2.9, .02, 0)
f('V-T', 'G', 'coffee_table', 10.75, 2.75, 1.20, .70, .36, 90)
f('V-A1', 'G', 'armchair', 12.45, 1.85, .80, .82, .80, 290); f('V-A2', 'G', 'armchair', 12.45, 3.55, .80, .82, .80, 250)
f('V-F', 'G', 'fireplace', 11.20, 5.11, 1.50, .06, .45, 0, z=.45)
f('V-TV', 'G', 'tv', 11.20, 5.09, 1.45, .04, .82, 0, z=1.25)
f('V-P', 'G', 'plant', 12.98, 4.85, .60, .60, 1.40, 0); f('V-L', 'G', 'floor_lamp', 9.05, 1.02, .40, .40, 1.60, 0)
f('V-SD', 'G', 'media_low', 9.62, 5.33, .60, .30, .45, 0)
# --- foyer, mudroom, pantry, powder
f('F-B', 'G', 'bench', 7.6, 8.9, 1.3, .38, .45, 90, hide=True)
f('F-C', 'G', 'console', 8.80, 7.40, 1.05, .32, .80, 270); f('F-M', 'G', 'mirror', 8.98, 7.40, .8, .03, 1.1, 270, z=1.05)
f('F-R', 'G', 'rug', 7.75, 9.35, 1.5, 2.2, .015, 0)
f('M-L', 'G', 'lockers', .70, 9.45, 2.40, .55, 2.30, 90); f('M-C', 'G', 'tall_units', 3.90, 9.45, 2.2, .38, 2.4, 270)
f('P-W', 'G', 'shelves', .57, 6.82, 2.3, .34, 2.4, 90); f('P-N', 'G', 'shelves', 1.55, 7.84, 1.45, .30, 2.4, 0)
f('PW-V', 'G', 'vanity', 10.50, 6.30, .90, .46, .85, 270); f('PW-T', 'G', 'wc', 9.85, 7.48, .38, .70, .80, 0)
# --- family reading room: shared table, window seat, child's corner
f('S-T', 'G', 'reading_table', 11.40, 11.90, 1.80, .95, .74, 90)
for i, y in enumerate((11.48, 12.32)): f(f'S-CW{i}', 'G', 'dining_chair', 10.73, y, .48, .52, .82, 90); f(f'S-CE{i}', 'G', 'dining_chair', 12.07, y, .48, .52, .82, 270)
f('S-B1', 'G', 'bookcase', 9.34, 11.92, 2.10, .36, 2.75, 90); f('S-B3', 'G', 'bookcase', 10.78, 8.19, 1.40, .36, 2.75, 180)
f('S-K', 'G', 'toy_shelf', 10.08, 9.92, 1.55, .34, .90, 90); f('S-KA', 'G', 'art', 9.92, 9.92, 1.1, .03, .75, 90, z=1.2); f('S-KC', 'G', 'floor_cushion', 10.93, 9.75, .70, .70, .34, 0)
f('S-WS', 'G', 'window_seat', 13.14, 9.40, 2.10, .50, .45, 270); f('S-A', 'G', 'lounge_chair', 11.88, 9.78, .78, .85, .95, 25)
f('S-L', 'G', 'floor_lamp', 13.1, 10.65, .35, .35, 1.60, 0); f('S-R', 'G', 'rug', 11.5, 9.6, 2.4, 1.9, .015, 0)
f('S-CR', 'G', 'credenza', 13.17, 11.85, 1.8, .42, .60, 270)
f('A-S', 'G', 'shelves', 12.15, 5.84, 2.3, .38, 2.4, 180); f('A-S2', 'G', 'file_cabinets', 11.18, 7.0, 1.3, .5, 1.1, 90)
# --- garage
f('GA-S', 'G', 'shelves', .56, 14.0, 3.2, .45, 2.0, 90, z=-.5); f('GA-E', 'G', 'ev_charger', 6.35, 14.5, .3, .12, .5, 270, z=.6)
f('GA-ST', 'G', 'garage_steps', 2.96, 11.75, 1.2, 1.1, .5, 0, z=-.5)
# --- primary suite
f('PB-B', 'U', 'bed', 9.07, 2.35, 1.93, 2.15, 1.10, 90); f('PB-N1', 'U', 'nightstand', 8.16, 1.05, .50, .42, .50, 90); f('PB-N2', 'U', 'nightstand', 8.16, 3.65, .50, .42, .50, 90)
f('PB-R', 'U', 'rug', 9.75, 2.35, 2.4, 3.1, .02, 0); f('PB-BN', 'U', 'bench', 10.42, 2.35, 1.3, .42, .45, 90)
f('PB-A1', 'U', 'armchair', 12.55, 1.50, .78, .80, .80, 300); f('PB-A2', 'U', 'armchair', 12.55, 3.25, .78, .80, .80, 240); f('PB-ST', 'U', 'side_table', 12.70, 2.38, .45, .45, .50, 0)
f('PB-D', 'U', 'dresser', 10.0, 5.15, 1.70, .46, .80, 0); f('PB-M', 'U', 'mirror', 10.0, 5.38, 1.2, .03, .9, 0, z=1.0); f('PB-P', 'U', 'plant', 12.95, 4.85, .55, .55, 1.3, 0)
for i, (x, y, w_, r) in enumerate([(9.46, 6.545, 1.95, 90), (10.33, 5.85, 1.12, 180), (10.33, 7.24, 1.12, 0), (12.72, 5.85, 1.30, 180), (12.72, 7.24, 1.30, 0)]): f(f'DR-{i}', 'U', 'wardrobe_open', x, y, w_, .58, 2.4, r)
f('EN-V', 'U', 'vanity2', 9.43, 8.62, 1.60, .52, .85, 90); f('EN-S', 'U', 'shower', 9.95, 10.15, 1.60, 1.30, 2.2, 0)
f('EN-B', 'U', 'bath_free', 12.85, 9.30, .80, 1.70, .58, 0); f('EN-T', 'U', 'wc', 11.70, 10.42, .38, .70, .80, 0); f('EN-L', 'U', 'linen', 13.2, 8.02, .55, .35, 2.2, 270)
# --- Chiziterem
f('CH-B', 'U', 'bed', 6.70, 2.70, 1.20, 2.05, .95, 270, kid=True); f('CH-N', 'U', 'nightstand', 7.52, 1.78, .42, .38, .48, 270)
f('CH-W', 'U', 'wardrobe', 6.60, 5.08, 2.20, .60, 2.45, 0); f('CH-D', 'U', 'desk', 4.50, 1.40, 1.30, .58, .72, 90); f('CH-DC', 'U', 'dining_chair', 5.05, 1.40, .45, .48, .8, 270)
f('CH-T', 'U', 'toy_shelf', 4.38, 3.05, 1.40, .34, .90, 90); f('CH-R', 'U', 'rug', 5.35, 3.15, 1.6, 2.0, .02, 0, kid=True)
# --- bedrooms 3 and 4
f('B3-B', 'U', 'bed', 2.96, 2.50, 1.53, 2.15, 1.05, 270); f('B3-N1', 'U', 'nightstand', 3.80, 1.42, .48, .42, .5, 270); f('B3-N2', 'U', 'nightstand', 3.80, 3.58, .48, .42, .5, 270)
f('B3-W', 'U', 'wardrobe', 1.65, 5.08, 2.40, .60, 2.45, 0); f('B3-A', 'U', 'armchair', .98, 1.05, .74, .76, .8, 135); f('B3-R', 'U', 'rug', 2.4, 2.5, 2.2, 2.6, .02, 0)
f('B4-B', 'U', 'bed', 3.01, 9.72, 1.53, 2.15, 1.05, 270); f('B4-N1', 'U', 'nightstand', 3.86, 8.72, .44, .40, .5, 270)
f('B4-W', 'U', 'wardrobe', 1.45, 7.86, 1.95, .60, 2.45, 180); f('B4-D', 'U', 'desk', .72, 9.75, 1.1, .5, .74, 90)
# --- family bath, laundry
f('FB-T', 'U', 'bath_built', .78, 6.47, 1.80, .75, .56, 90); f('FB-V', 'U', 'vanity', 2.18, 7.15, .95, .48, .85, 0); f('FB-W', 'U', 'wc', 1.75, 5.90, .38, .70, .80, 180)
f('LA-C', 'U', 'laundry_run', 7.85, 10.47, 2.25, .64, .92, 0); f('LA-T', 'U', 'tall_units', 7.0, 9.5, 1.05, .55, 2.4, 90)
f('GL-B', 'U', 'bench', 6.4, 5.76, 1.4, .36, .45, 180); f('GL-A', 'U', 'art', 6.4, 5.56, 1.2, .03, .8, 180, z=1.1)
# --- fellowship hall
f('H-P', 'B', 'platform', 6.90, 2.975, 3.30, 1.40, .18, 270); f('H-X', 'B', 'cross', 7.57, 2.975, .78, .06, 1.25, 270, z=1.05)
f('H-L', 'B', 'lectern', 6.62, 2.20, .55, .42, 1.12, 270, z=.18); f('H-K', 'B', 'keyboard', 7.05, 4.10, 1.30, .36, .95, 270, z=.18, model='worship keyboard')
for s, y in (('S', 1.02), ('N', 4.93)): f('H-D' + s, 'B', 'tv', 7.56, y, 1.10 if s == 'N' else .1, .04, .65, 270, z=1.45, hide=(s == 'S'))
n = 0
for r_, x in enumerate((2.45, 3.30, 4.15, 5.00)):
    for y in (-1.95, -1.40, -.85, .85, 1.40, 1.95): n += 1; f(f'H-C{n:02d}', 'B', 'stack_chair', x, 2.975 + y, .50, .54, .82, 90, seat=True)
f('H-CAM', 'B', 'camera_mount', .47, 2.975, .2, .3, .3, 90, z=2.1)
f('LB-C', 'B', 'coat_wall', 3.10, 5.97, 1.70, .40, 2.1, 180); f('LB-B', 'B', 'bench', 3.80, 7.30, .55, .36, .45, 270, hide=True)
f('CS-R', 'B', 'chair_stack', 8.30, 1.87, .9, .55, 1.3, 180)
# --- prayer room
f('PR-S', 'B', 'sofa', 11.10, 3.40, 1.90, .85, .78, 0); f('PR-A1', 'B', 'armchair', 9.75, 1.55, .78, .80, .80, 100); f('PR-A2', 'B', 'armchair', 12.55, 1.75, .78, .80, .80, 260)
f('PR-T', 'B', 'coffee_table', 11.10, 2.05, .75, .75, .36, 0); f('PR-R', 'B', 'rug', 11.10, 2.1, 2.9, 2.2, .02, 0); f('PR-B', 'B', 'bookcase_low', 13.22, 3.30, 1.0, .32, 1.1, 270)
f('PR-L', 'B', 'floor_lamp', 9.40, .75, .35, .35, 1.6, 0); f('PR-X', 'B', 'cross', 9.03, 1.55, .30, .03, .48, 90, z=1.45)
f('ST-R', 'B', 'shelves', 11.70, 5.14, 3.2, .40, 2.2, 0)
# --- booth, studio
f('BO-M', 'B', 'mic_stand', 12.05, 6.85, .45, .45, 1.60, 180, model='Shure MV7'); f('BO-S', 'B', 'metal_stool', 12.85, 6.10, .36, .36, .65, 0); f('BO-MS', 'B', 'music_stand', 12.62, 7.10, .45, .35, 1.15, 180)
f('ST-D', 'B', 'studio_desk', 11.20, 9.10, 1.90, .85, .74, 180, model='Yamaha HS pair, Scarlett 18i16, workstation')
f('ST-C1', 'B', 'office_chair', 10.80, 10.05, .60, .60, 1.05, 0); f('ST-C2', 'B', 'office_chair', 11.75, 10.15, .60, .60, 1.05, 0)
f('ST-K', 'B', 'keyboard', 9.42, 10.30, 1.05, .32, .95, 90, model='Roland Juno-DS'); f('ST-SO', 'B', 'sofa', 11.35, 12.35, 1.90, .85, .78, 0)
f('ST-RK', 'B', 'equip_cabinet', 13.0, 8.45, .55, .45, 1.1, 270); f('ST-V', 'B', 'tripod_camera', 12.80, 11.10, .6, .6, 1.5, 240, model='Canon EOS R7')
f('ST-LG', 'B', 'softbox', 9.62, 11.75, .6, .6, 2.0, 40); f('ST-RG', 'B', 'rug', 11.25, 10.7, 2.4, 2.2, .015, 0)
# --- support
f('KT-R', 'B', 'kitchen_run', 7.00, 8.90, 3.20, .60, .92, 90, items='sink', upper=True); f('KT-T', 'B', 'cafe_table', 8.25, 9.80, .65, .65, .74, 0)
f('GB-S', 'B', 'shower', 3.325, 10.33, 1.55, .94, 2.1, 0); f('GB-V', 'B', 'vanity', 3.85, 8.95, .75, .46, .85, 270); f('GB-W', 'B', 'wc', 2.92, 9.45, .38, .70, .80, 90)
f('ME-F', 'B', 'mech_unit', .85, 10.35, .7, .7, 1.7, 0); f('ME-H', 'B', 'mech_unit', 1.75, 10.40, .7, .6, 1.3, 0); f('ME-W', 'B', 'water_tank', .80, 9.40, .6, .6, 1.6, 0); f('ME-P', 'B', 'mech_panel', 2.32, 9.0, .8, .12, 1.2, 270, z=1.0)
# --- outdoor
f('O-T', 'S', 'outdoor_table', 6.60, -2.35, 1.80, .90, .74, 0, z=.57)
for i, x in enumerate((6.05, 6.6, 7.15)): f(f'O-C{i}', 'S', 'outdoor_chair', x, -1.62, .5, .52, .8, 0, z=.57); f(f'O-D{i}', 'S', 'outdoor_chair', x, -3.08, .5, .52, .8, 180, z=.57)
f('O-F', 'S', 'fire_bowl', 11.7, -5.1, .95, .95, .4, 0); f('O-S1', 'S', 'outdoor_sofa', 11.7, -3.45, 1.9, .8, .72, 0); f('O-A1', 'S', 'outdoor_arm', 10.1, -5.3, .75, .78, .72, 90); f('O-A2', 'S', 'outdoor_arm', 13.3, -5.3, .75, .78, .72, 270)
f('PL-1', 'S', 'play_frame', .15, -8.05, 3.2, 1.8, 2.3, 0)

# ================================================================== ACOUSTIC TREATMENT (absorption; isolation is in the wall types)
def ap(i, x, y, w, h, z, rot, d=.10, k='acoustic_panel'): f(f'AT-{i:02d}', 'B', k, x, y, w, d, h, rot, z=z)
ap(1, 13.20, 9.55, 1.2, 1.3, .75, 270); ap(2, 13.20, 11.95, 1.2, 1.3, .75, 270); ap(3, 9.15, 9.05, 1.2, 1.3, .95, 90); ap(4, 9.20, 11.95, 1.2, 1.3, .75, 90)
ap(5, 11.35, 12.74, 3.2, 1.3, .95, 0, .18, 'diffuser')
for i, (x, y, r_) in enumerate([(13.08, 12.68, 0), (9.32, 12.68, 0), (13.08, 8.22, 180)]): ap(6 + i, x, y, .32, 2.4, .0, r_, .32, 'bass_trap')
ap(9, 11.2, 10.1, 2.4, .10, 2.25, 0, 1.8, 'cloud')
ap(10, 13.20, 6.70, 1.7, 1.5, .6, 270); ap(11, 12.05, 5.70, 2.0, 1.5, .6, 180); ap(12, 10.90, 6.15, .8, 1.5, .6, 90); ap(13, 12.05, 6.7, 1.4, .1, 2.25, 0, 1.2, 'cloud')
ap(14, 5.0, 5.52, 5.0, 2.0, .35, 0, .06, 'slat_panel'); ap(15, .43, 5.0, .9, 2.0, .35, 90, .06, 'slat_panel')
# curtains: blackout + sheer, drawn back
def cur(i, lv, x, y, w, rot, h): f(f'CU-{i:02d}', lv, 'curtain', x, y, w, .12, h, rot)
cur(1, 'U', 8.72, .50, .55, 180, 2.62); cur(2, 'U', 13.30, 4.20, .55, 270, 2.62)
cur(3, 'U', 4.47, .50, .45, 180, 2.62); cur(4, 'U', 7.52, .50, .40, 180, 2.62)
cur(5, 'U', .66, .50, .45, 180, 2.62); cur(6, 'U', 3.82, .50, .40, 180, 2.62)
cur(7, 'G', 8.68, .50, .55, 180, 2.92); cur(8, 'G', 13.30, 3.62, .55, 270, 2.92)
cur(9, 'U', .72, 10.70, .5, 0, 2.62); cur(10, 'U', 3.68, 10.70, .5, 0, 2.62)
# recessed lights: positions per room are generated in compile.py

# ================================================================== RIBBON CLADDING: cedar infill links the upper windows into one Prairie horizontal
def _rib(id, w, x0, x1, z0, z1, ya, yb):
    panel(id, 'U', 'cladding', x0, x1, z0, z1, ya, yb, [(max(o['a0'], x0 + .001), min(o['a1'], x1 - .001), max(4 + o['sill'], z0 + .001), min(4 + o['head'], z1 - .001)) for o in OPENINGS if o['wall'] == w and o['a0'] < x1 and o['a1'] > x0], 'cedar')
_rib('CL-S', 'U-XS', .85, 13.40, 4.50, 6.50, -.03, 0)
_rib('CL-N', 'U-XN', .95, 12.45, 4.70, 6.50, D, D + .03)
