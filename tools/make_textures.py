"""Original seamless architectural textures at true scale (colour, OpenGL normal, roughness)."""
import os, numpy as np
from PIL import Image
A = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets'); N = 1024; rng = np.random.default_rng(7)
def noise(lo, hi, n=N, ax=1.0, ay=1.0):
    f = np.hypot(np.fft.fftfreq(n)[:, None] * n * ay, np.fft.fftfreq(n)[None] * n * ax); w = ((f >= lo) & (f <= hi)) / np.maximum(f, 1)
    z = np.fft.ifft2(np.fft.fft2(rng.standard_normal((n, n))) * w).real; return (z - z.mean()) / z.std()
def save(n, c, h, r, k=1.0):
    Image.fromarray(np.clip(c, 0, 255).astype('uint8')).save(f'{A}/tex/{n}_col.jpg', quality=90)
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k      # row 0 = top -> +v up
    v = np.dstack([-gx, gy, np.ones_like(h)]); v /= np.linalg.norm(v, axis=2, keepdims=True)
    Image.fromarray(((v * .5 + .5) * 255).astype('uint8')).save(f'{A}/tex/{n}_nor.jpg', quality=92)
    Image.fromarray(np.clip(np.broadcast_to(r, h.shape) * 255, 0, 255).astype('uint8')).save(f'{A}/tex/{n}_rgh.jpg', quality=88)
yy, xx = np.mgrid[0:N, 0:N] / N
def units(rows, cols, joint_u, joint_v, off, size_u, size_v):
    """running-bond units; returns id, edge mask 0..1 (1 = face, 0 = joint)"""
    r = np.floor(yy * rows).astype(int); o = np.array([off(i) for i in range(rows)])[r]; uu = (xx * cols + o) % cols; c = np.floor(uu).astype(int)
    du = np.minimum(uu % 1, 1 - uu % 1) * size_u; fv = (yy * rows) % 1; dv = np.minimum(fv, 1 - fv) * size_v
    m = np.clip(np.minimum((du - joint_u / 2) / .003, (dv - joint_v / 2) / .003), 0, 1); return r * 97 + c, m
def tone(i, s): t = rng.standard_normal(20000) * s; return t[i % 20000]
fine, mid, big = noise(60, 400), noise(8, 60), noise(1, 6)
# long-format pale brick, tile 2.0 m, 30 courses, 0.5 m bricks
i, m = units(30, 4, .009, .010, lambda k: [0, .5, .25, .75, .4][k % 5], .5, .0667)
c = np.array([205, 194, 176.])[None, None] + (tone(i, 9) + fine * 3 + mid * 3)[..., None] * [1, .98, .92]; j = np.array([176, 168, 155.]) + fine[..., None] * 3
save('brick', c * m[..., None] + j * (1 - m[..., None]), m * 2.2 + fine * .12 + mid * .12 + tone(i, .15), .88 - .05 * m, 1.0)
# honed limestone ashlar, tile 2.4 m : 1.2 x 0.6
i, m = units(4, 2, .005, .005, lambda k: .5 * (k % 2), 1.2, .6)
c = np.array([201, 192, 176.]) + (tone(i, 4) + big * 2.5 + mid * 3 + fine * 2)[..., None] * [1, .97, .9]
save('stone', c * (.62 + .38 * m[..., None]), m * 1.5 + fine * .05, .72 + mid * .02, .8)
# porcelain tile, tile 1.2 m : 0.6 x 0.6
i, m = units(2, 2, .003, .003, lambda k: 0, .6, .6)
c = np.array([196, 191, 182.]) + (tone(i, 1.5) + big * 2 + mid * 2.2 + fine * 1.3)[..., None]
save('tile', c * (.78 + .22 * m[..., None]), m * .8, .42 + mid * .02, .6)
i, m = units(4, 2, .005, .005, lambda k: .5 * (k % 2), .6, .3)     # pavers, tile 1.2 m
for n, col in (('paver', [178, 172, 162.]), ('paver_dark', [88, 87, 86.])): save(n, (np.array(col) + (tone(i, 5) + fine * 6 + mid * 3)[..., None]) * (.6 + .4 * m[..., None]), m * 1.5 + fine * .3, .85, .8)
def src(n): return np.asarray(Image.open(f'{A}/src/{n}_col.jpg').convert('RGB').resize((N, N), 1)).astype(float)
def boards(name, veneer, cols, gap, size, tint, var, mean=None, ends=1, rough=.5, depth=1.5, k=1):
    """boards run vertically (v); each takes its own slice of veneer"""
    im = src(veneer); im = im if im[:, ::16].std(0).mean() < im[::16].std(1).mean() else im.transpose(1, 0, 2)
    b = np.floor(xx * cols).astype(int); fr = (xx * cols) % 1; oy = rng.integers(0, N, cols)[b]; ox = rng.integers(0, N, cols)[b]; en = rng.random(cols)[b]
    seg = np.floor(yy * ends + en).astype(int); fy = (yy * ends + en) % 1; key = b * 31 + seg % ends
    Y = ((yy * N).astype(int) + oy + key * 131) % N; X = ((fr * N / cols * 1.6).astype(int) + ox + key * 57) % N; c = im[Y, X]
    c = c - im.mean((0, 1)) + (np.array(mean) if mean else im.mean((0, 1))); c = c * tint + tone(key, var)[..., None]
    d = np.minimum(fr, 1 - fr) * size; e = np.minimum(fy, 1 - fy) * 2.4 / ends if ends > 1 else np.ones_like(d); m = np.clip(np.minimum(d, e) / gap - .35, 0, 1)
    save(name, c * (.35 + .65 * m[..., None]), m * depth + (c.mean(2) - c.mean()) * .01, rough + .06 * (1 - m), k)
boards('oak', 'oak_veneer_05', 12, .0012, .2, np.array([1, 1, 1.]), 5, [186, 158, 124], 2, .42, .5)
boards('cedar', 'teak_veneer', 12, .006, .1, np.array([1, 1, 1.]), 8, [150, 102, 64], 1, .62, 3)
boards('soffit', 'teak_veneer', 12, .003, .1, np.array([1, 1, 1.]), 7, [172, 126, 84], 1, .6, 1.5)
boards('deck', 'white_oak_veneer', 8, .005, .15, np.array([1, 1, 1.]), 6, [142, 122, 100], 1, .75, 3)
boards('acslat', 'oak_veneer_01', 24, .012, .05, np.array([1, 1, 1.]), 5, [160, 124, 86], 1, .6, 6)
def ven(n, s, mean, r): im = src(s); save(n, (im - im.mean((0, 1))) * .55 + np.array(mean, float), (im.mean(2) - im.mean()) * .01, r)
ven('walnut', 'natural_walnut_veneer', [98, 68, 48], .45); ven('oakv', 'oak_veneer_01', [178, 146, 108], .5)
lo = noise(90, 200); save('boucle', 128 + 110 + (lo * 12 + fine * 5)[..., None] * [1, 1, 1.], lo * .9, .95, 1)
w = np.sin(xx * 2 * np.pi * 128) * np.sign(np.sin(yy * 2 * np.pi * 64)) ; save('weave', 232 + (w * 8 + fine * 6)[..., None] * [1, 1, 1.], w * .5 + fine * .2, .92, .8)
save('carpet', 190 + (fine * 16 + lo * 10)[..., None] * [1, .97, .92], fine * 1.4, .98, 1); g = noise(20, 300)
save('grass', np.array([74, 92, 42.]) + (fine * 12 + mid * 7 + big * 3)[..., None] * [1, 1.05, .6], fine * 1.6, .95, 1)
save('quartz', 226 + (big * 1.5 + mid * 1.2 + fine * 1)[..., None] - (np.exp(-np.abs(noise(2, 7) * 9)) * 5)[..., None] * [1, .97, .9], fine * 0, .22)
save('concrete', np.array([158, 156, 151.]) + (big * 4 + mid * 4 + fine * 3)[..., None], fine * .1, .8)
s = np.minimum((xx * 4) % 1, 1 - (xx * 4) % 1) * .45; save('seam', np.array([52, 54, 57.]) + (mid * .8)[..., None], np.clip(1 - s / .012, 0, 1) * 5, .42, 1)    # tile 1.8 m
print(sorted({f.rsplit('_', 1)[0] for f in os.listdir(A + '/tex')}))
