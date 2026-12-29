"""After blender_glb.py --verts: put the light-map coordinates of an earlier model.glb (whose bakes are being reused) into the new one.
usage: splice_uv.py old.glb new.glb [G]   (rewrites new.glb; stops if the wall geometry differs; floors named last were baked afresh and are left alone)"""
import sys, json, struct, numpy as np
def rd(p): b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), bytearray(b), 28 + n
def acc(j, i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; return v.get('byteOffset', 0) + a.get('byteOffset', 0), a['count'], a
def prims(j): return {(x['extras']['lv'], j['materials'][q['material']]['name']): q for x in j['nodes'] if x.get('extras', {}).get('g') == 'ARCH' for q in j['meshes'][x['mesh']]['primitives']}
(ja, A, oa), (jb, B, ob) = rd(sys.argv[1]), rd(sys.argv[2]); PA, PB = prims(ja), prims(jb); assert PA.keys() == PB.keys(), PA.keys() ^ PB.keys(); worst = 0
f = lambda j, d, o, i, w: np.frombuffer(d, '<f4', acc(j, i)[1] * w, o + acc(j, i)[0]).reshape(-1, w)
SZ = {5123: 2, 5125: 4, 5126: 4, 5121: 1}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
for k in [k for k in PA if k[0] not in (sys.argv[3].split(',') if len(sys.argv) > 3 else [])]:                                                # whole surfaces are copied, because point order can change between exports
    a, b = PA[k]['attributes'], PB[k]['attributes']; pa, pb = f(ja, A, oa, a['POSITION'], 3), f(jb, B, ob, b['POSITION'], 3); tri = lambda p, j, d, o, q: np.sort(np.linalg.norm(np.cross(*(lambda t: (t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]))(p[np.frombuffer(d, {5123: '<u2', 5125: '<u4'}[acc(j, q)[2]['componentType']], acc(j, q)[1], o + acc(j, q)[0])].reshape(-1, 3, 3))), axis=1)); key = lambda p: p[np.lexsort(np.round(p, 3).T)]
    ok = pa.shape == pb.shape and a.keys() == b.keys() and np.abs(key(pa) - key(pb)).max() < 2e-3 and abs(tri(pa, ja, A, oa, PA[k]['indices']).sum() - tri(pb, jb, B, ob, PB[k]['indices']).sum()) < 1e-2
    if not ok: print('DIFFERENT', k); worst = 1; continue
    for i, h in [(a[n], b[n]) for n in a] + [(PA[k]['indices'], PB[k]['indices'])]:
        (sa, n, x), (sb, m, y) = acc(ja, i), acc(jb, h); assert (n, x['componentType'], x['type']) == (m, y['componentType'], y['type']), k; L = n * SZ[x['componentType']] * NC[x['type']]; B[ob + sb:ob + sb + L] = A[oa + sa:oa + sa + L]
if worst: sys.exit('not spliced')
open(sys.argv[2], 'wb').write(B); print('spliced', [k[0] for k in PA].__len__() - sum(k[0] in sys.argv[3:] for k in PA), 'surfaces, geometry identical')
