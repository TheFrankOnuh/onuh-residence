"""Fetch the CC0 Poly Haven assets used by the scene (skips files already present)."""
import json, os, urllib.request, concurrent.futures as cf
A = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets'); H = {'User-Agent': 'generic-client'}
TEX = 'oak_veneer_01 oak_veneer_05 white_oak_veneer natural_walnut_veneer teak_veneer marble_01 gravel_floor_02 asphalt_02 snow_02 fabric_leather_02 rough_linen'.split()
MOD = 'modern_arm_chair_01 mid_century_lounge_chair modern_coffee_table_01 side_table_01 desk_lamp_arm_01 potted_plant_01 potted_plant_02 potted_plant_04 ceramic_vase_01 ceramic_vase_03 modern_wooden_cabinet decorative_book_set_01 book_encyclopedia_set_01 Camera_01 wooden_bowl_01 tree_small_02 jacaranda_tree wild_rooibos_bush fern_02 grass_medium_02 stone_fire_pit wicker_basket_02 calathea_orbifolia_01'.split()
def api(i): return json.load(urllib.request.urlopen(urllib.request.Request('https://api.polyhaven.com/files/' + i, headers=H), timeout=60))
jobs = []
def plan(i, model):
    d = api(i); o = []
    if model:
        b = d['blend']; r = '1k' if '1k' in b else sorted(b)[0]; e = b[r]['blend']; o.append((e['url'], f'models/{i}/{i}.blend', e['size']))
        for k, v in e.get('include', {}).items(): o.append((v['url'], f'models/{i}/{k}', v['size']))
    else:
        for m, n in (('Diffuse', 'col'), ('nor_gl', 'nor'), ('Rough', 'rgh')):
            if m in d: e = d[m]['2k' if '2k' in d[m] else '1k']['jpg']; o.append((e['url'], f'src/{i}_{n}.jpg', e['size']))
    return o
def get(j):
    u, p, s = j; p = os.path.normpath(os.path.join(A, p))
    if not p.startswith(A): raise ValueError(p)
    if os.path.exists(p) and os.path.getsize(p) == s: return 0
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=300) as r, open(p, 'wb') as f: f.write(r.read())
    return os.path.getsize(p)
with cf.ThreadPoolExecutor(10) as x:
    for q in x.map(lambda a: plan(*a), [(t, 0) for t in TEX] + [(m, 1) for m in MOD]): jobs += q
    print(len(jobs), 'files', sum(j[2] for j in jobs) // 2**20, 'MB'); print('fetched', sum(x.map(get, jobs)) // 2**20, 'MB')
