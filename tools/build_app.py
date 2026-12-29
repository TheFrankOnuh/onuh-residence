"""Packs the browser app: app/src + baked model + textures + drawings -> app/dist (opens by double click, no server)."""
import base64, gzip, io, json, os, re, shutil, subprocess, sys
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT); B, DIST, SRC = 'app/build', 'app/dist', 'app/src'; os.makedirs(DIST + '/renders', exist_ok=True); os.makedirs(DIST + '/files', exist_ok=True)
b64 = lambda b: base64.b64encode(b).decode(); jl = lambda p: json.load(open(p, encoding='utf8'))
def jpg(im, q): o = io.BytesIO(); im.save(o, 'JPEG', quality=q, optimize=True); return 'data:image/jpeg;base64,' + b64(o.getvalue())
src = open('model/blender_build.py', encoding='utf8').read(); ns = {}; exec(src[src.index('P = dict('):src.index("GEN, SRC =")], ns); P = ns['P']
land = open('model/blender_landscape.py', encoding='utf8').read(); P.update(leaf0=(None, 1, (.085, .16, .035), .55), leaf1=(None, 1, (.13, .21, .045), .55), grassb=(None, 1, (.10, .17, .035), .6), fescue=(None, 1, (.33, .30, .16), .7))
BIG = {'brick', 'stone', 'cedar', 'oak', 'tile', 'soffit', 'seam', 'deck', 'paver'}; tex = {}
for v in P.values():
    if not v[0]: continue
    n = v[0].replace('S:', ''); d = 'assets/src/' if v[0].startswith('S:') else 'assets/tex/'
    if n + '_col' in tex: continue
    s = 1024 if n in BIG else 512; tex[n + '_col'] = jpg(Image.open(f'{d}{n}_col.jpg').convert('RGB').resize((s, s), 1), 80); tex[n + '_nor'] = jpg(Image.open(f'{d}{n}_nor.jpg').convert('RGB').resize((s // 2 if s > 512 else 512,) * 2, 1), 82)
def fill(a):                                             # pull-push: give empty atlas space the colour of its nearest island
    w = (a > 1e-6).astype(np.float32); st = [(a * w, w)]
    while st[-1][0].shape[0] > 1: x, y = st[-1]; r = lambda z: z.reshape(z.shape[0] // 2, 2, z.shape[1] // 2, 2).sum((1, 3)); x, y = r(x), r(y); k = np.maximum(y, 1); st.append((x / k, y / k))
    x, y = st[-1]; f = x / max(float(y.max()), 1e-6)
    for x, y in st[-2::-1]: u = f.repeat(2, 0).repeat(2, 1); f = np.where(y > 0, x / np.maximum(y, 1e-6), u) if x is not st[0][0] else np.where(y > 0, x, u)
    return f
def smooth(a, m):                                        # edge-stopping filter on the cube-root signal: removes bake grain, keeps contact shadows, never mixes atlas islands
    f = a.copy()
    for _ in range(2):                                   # 3x3 median first: single dark or bright texels would pass for edges below
        st = np.stack([np.where(np.roll(m, (dy, dx), (0, 1)) > 0, np.roll(f, (dy, dx), (0, 1)), f) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]); st.partition(4, axis=0); f = np.where(m > 0, st[4], f)
    for sg, th in ((1, .10), (1, .07), (2, .055), (4, .045), (1, .04)):
        n, d = f.copy(), np.ones_like(f)
        for dx, dy in ((sg, 0), (-sg, 0), (0, sg), (0, -sg), (sg, sg), (-sg, -sg), (sg, -sg), (-sg, sg)): g = np.roll(f, (dy, dx), (0, 1)); w = np.exp(-((g - f) / th) ** 2) * np.roll(m, (dy, dx), (0, 1)); n += g * w; d += w
        f = np.where(m > 0, n / d, f)
    return f
lm = {}
for f in sorted(os.listdir(B)):
    m = re.match(r'raw_sky_(\w+)\.npy', f)
    if not m: continue
    k = m[1]; o = []
    for ps in ('sky', 'lamp'): a = np.load(f'{B}/raw_{ps}_{k}.npy').astype(np.float32); mk = (a > 1e-6).astype(np.float32); a = smooth(np.clip(a, 0, 1) ** (1 / 3), mk); a = np.where(mk > 0, a, fill(a)); o.append(jpg(Image.fromarray((a * 255 + .5).astype(np.uint8)[::-1]), 88))      # Blender images start at the bottom row, glTF uv at the top
    lm[k] = o
svg = {f[:-4]: open('output/drawings/svg/' + f, encoding='utf8').read() for f in os.listdir('output/drawings/svg')}
rs = open('model/render.py', encoding='utf8').read(); ns = {}; exec("S={}\ndef shot(n,c,t,mm,when,ev=0,title='',**k): S[n]=dict(c=c,t=t,title=title)\n" + rs[rs.index('SU, WI, EQ'):rs.index('sys.path.insert')], ns); SH = ns['S']; have = [k for k in SH if os.path.exists(f'output/renders/{k}.jpg')]
for k in have: shutil.copy(f'output/renders/{k}.jpg', DIST + '/renders/')
shutil.copy('output/drawings/Onuh-Residence-Drawing-Set.pdf', DIST + '/files/'); H = jl('output/data/house.json')
for w in H['walls'] + H['solids']: w.pop('mesh', None)
glb = open(B + '/model.glb', 'rb').read(); D = dict(house=H, checks=jl('output/data/checks.json'), docs=jl('output/data/docs.json'), svg=svg, tex=tex, lm=lm, mats={k: list(v) for k, v in P.items()}, shots=SH, renders=have, glb=b64(gzip.compress(glb, 9)))
open(DIST + '/data.js', 'w', encoding='utf8').write('window.ONUH=' + json.dumps(D, separators=(',', ':'), ensure_ascii=False) + ';'); css = open(SRC + '/app.css', encoding='utf8').read().replace('FONT_LATIN', 'data:font/woff2;base64,' + b64(open(SRC + '/hanken-grotesk-latin-wght-normal.woff2', 'rb').read())); open(DIST + '/app.css', 'w', encoding='utf8').write(css); shutil.copy(SRC + '/index.html', DIST)
env = dict(os.environ, NODE_PATH=os.path.abspath('tools/npm/node_modules')); r = subprocess.run([ROOT + '/tools/npm/node_modules/@esbuild/win32-x64/esbuild.exe', SRC + '/main.js', '--bundle', '--minify', '--format=iife', '--target=es2022', '--alias:three/addons=' + os.path.abspath('tools/npm/node_modules/three/examples/jsm').replace('\\', '/'), '--outfile=' + DIST + '/app.js', '--log-level=warning'], env=env); print('esbuild', r.returncode, {k: round(len(json.dumps(v)) / 1e6, 1) for k, v in D.items()}, 'renders', len(have)); sys.exit(r.returncode)
