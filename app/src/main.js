import * as T from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { computeBoundsTree, disposeBoundsTree, acceleratedRaycast } from 'three-mesh-bvh';
import { U, Mats, makeSky, outMat, meterMat } from './shade.js';
import { sunAt, doy } from './sun.js';
import { Walk } from './walk.js';
import { makeOptions } from './options.js';
import { makeUI } from './ui.js';
T.BufferGeometry.prototype.computeBoundsTree = computeBoundsTree; T.BufferGeometry.prototype.disposeBoundsTree = disposeBoundsTree; T.Mesh.prototype.raycast = acceleratedRaycast;
const D = window.ONUH, H = D.house, $ = q => document.querySelector(q), clamp = (x, a, b) => Math.min(b, Math.max(a, x)), smooth = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t;
const b64 = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)), prog = (t, p) => { $('#load p').textContent = t; $('#load i').style.transform = `scaleX(${p})`; };
export const V = (x, y, z) => new T.Vector3(x, z, -y);                                 // plan coordinates (x east, y north, z up) -> three
const touch = matchMedia('(pointer:coarse)').matches, small = touch || Math.min(screen.width, screen.height) < 800;
const S = { mode: 'house', top: 'all', explode: 0, cut: { axis: '', pos: .5, flip: false }, day: doy(6, 21), clock: 18.75, lamps: 'auto', lampLevel: 1, temp: 3000, season: 'auto', compare: false, keepShade: true, labels: false, trees: true, neigh: false, measure: false, sel: null };
const app = window.ONUH_APP = { S, D, H, T, U, V, touch };
async function boot() {
  prog('Unpacking the model', .15); await new Promise(r => setTimeout(r, 30));
  const canvas = $('#c'), gl = app.gl = new T.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: false }); gl.setPixelRatio(Math.min(devicePixelRatio, small ? 1.5 : 1.75)); gl.toneMapping = T.NoToneMapping; gl.shadowMap.enabled = true; gl.shadowMap.type = T.PCFShadowMap; gl.shadowMap.autoUpdate = false; gl.info.autoReset = false;
  const sc = app.sc = new T.Scene(), cam = app.cam = new T.PerspectiveCamera(38, 1, .05, 900), oc = app.oc = new OrbitControls(cam, canvas); oc.enableDamping = true; oc.dampingFactor = .09; oc.maxPolarAngle = 1.535; oc.minDistance = 2; oc.maxDistance = 90; oc.zoomToCursor = true;
  const sky = app.sky = makeSky(); sc.add(sky); const sun = app.sun = new T.DirectionalLight(0xffffff, 1); sun.castShadow = true; sun.shadow.mapSize.setScalar(small ? 2048 : 4096); sun.shadow.bias = -.0004; sun.shadow.normalBias = .025; sun.shadow.radius = 2; sc.add(sun, sun.target); Object.assign(sun.shadow.camera, { left: -24, right: 24, top: 24, bottom: -24, near: 1, far: 140 }); sun.target.position.copy(V(6.5, 4, 1));
  { const e = new T.Scene(), m = makeSky(); m.userData.u.uTop.value.setRGB(.35, .5, .8); m.userData.u.uHor.value.setRGB(.9, .95, 1); m.userData.u.uGnd.value.setRGB(.25, .24, .22); e.add(m); const p = new T.PMREMGenerator(gl); sc.environment = p.fromScene(e, 0, 1, 1000).texture; }
  const raw = await new Response(new Blob([b64(D.glb)]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(); D.glb = null; prog('Building rooms', .45);
  const lms = {}; await Promise.all(Object.entries(D.lm).map(async ([k, [a, b]]) => {
    const im = await Promise.all([a, b].map(s => new Promise((r, j) => { const i = new Image(); i.onload = () => r(i); i.onerror = j; i.src = s; }))), w = im[0].width, h = im[0].height, cv = Object.assign(document.createElement('canvas'), { width: w, height: h }), cx = cv.getContext('2d', { willReadFrequently: true });
    cx.drawImage(im[0], 0, 0); const p = cx.getImageData(0, 0, w, h).data; cx.drawImage(im[1], 0, 0); const q = cx.getImageData(0, 0, w, h).data, o = new Uint8Array(w * h * 2); for (let i = 0, n = w * h; i < n; i++) { o[i * 2] = p[i * 4]; o[i * 2 + 1] = q[i * 4]; }
    const t = lms[k] = new T.DataTexture(o, w, h, T.RGFormat, T.UnsignedByteType); t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; })); D.lm = null; prog('Placing furniture', .7);
  const mats = app.mats = new Mats(D.mats, D.tex, lms, Math.min(8, gl.capabilities.getMaxAnisotropy())); mats.onload = () => dirty(4);
  const gltf = await new GLTFLoader().parseAsync(raw, ''); const grp = app.grp = {}, items = app.items = {}, doors = app.doors = [], pick = app.pick = [], KIT = new Set(['kitchen_run', 'tall_units', 'island']); for (const k of ['B', 'G', 'U', 'R1', 'R', 'S']) sc.add(grp[k] = Object.assign(new T.Group(), { name: k }));
  const ext = new Set(['S', 'R', 'R1']);
  for (const n of [...gltf.scene.children]) {
    const u = n.userData, g = u.g, lv = grp[u.lv] ? u.lv : 'S', ctx = { lm: g === 'ARCH' ? lv : null, vtx: ['FIT', 'DOOR', 'ITEM'].includes(g), B: lv === 'B', snow: ext.has(lv) && g !== 'ITEM' || g === 'BED', tag: KIT.has(u.kind) ? '@K' : g === 'FIT' && lv !== 'S' ? '@F' : '' };
    n.traverse(o => {
      if (!o.isMesh) return; const a = o.geometry.attributes; if (g === 'ARCH') { a.lmuv = a.uv1; delete a.uv1; } if (a.color) { const c = a.color, b = new Float32Array(c.count * 2); for (let i = 0; i < c.count; i++) { b[i * 2] = c.getX(i); b[i * 2 + 1] = c.getY(i); } a.bk = new T.BufferAttribute(b, 2); delete a.color; }
      const nm = o.material.name; o.material = mats.get(nm, ctx, o.material); const see = nm.startsWith('glass') || nm.startsWith('emis'); o.castShadow = !see; if (!see) o.material.shadowSide = T.DoubleSide; /* or sun leaks in where ceilings meet walls */ o.receiveShadow = !see; o.userData.host = u; o.userData.mat = nm; if (nm.startsWith('glass')) o.renderOrder = 5; if (!['FOLIAGE'].includes(g)) { o.geometry.computeBoundsTree(); pick.push(o); }
    });
    n.userData.g = g; grp[lv].add(n); if (g === 'ITEM') items[u.id] = n; if (g === 'DOOR') doors.push({ n, u, ry: n.rotation.y, p: n.position.clone(), t: 0, to: 0, o: H.openings.find(q => q.id === u.id) }); if (g === 'FOLIAGE' || g === 'TREE') (app.green ??= []).push(n); if (g === 'FOLIAGE' || /^foliage/.test(n.name)) (app.leaves ??= []).push(n);
  }
  { const m = new T.MeshStandardMaterial({ color: 0xc9c6bf, roughness: 1, transparent: true, opacity: .55 }), g = app.neigh = new T.Group(); for (const [x0, y0, x1, y1, z0, z1] of H.neighbours) { const b = new T.Mesh(new T.BoxGeometry(x1 - x0, z1, y1 - y0), m); b.position.copy(V((x0 + x1) / 2, (y0 + y1) / 2, z1 / 2)); b.castShadow = true; g.add(b); } patchPlain(m); g.visible = false; sc.add(g); }
  app.rt = new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, samples: 4 }); app.mrt = new T.WebGLRenderTarget(16, 16, { type: T.FloatType, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); const fs = new T.Mesh(new T.PlaneGeometry(2, 2), outMat); fs.frustumCulled = false; app.fs = fs; app.oCam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1);
  app.walk = new Walk(app); app.opt = makeOptions(app); app.ui = makeUI(app); prog('Setting the light', .9);
  bindPick(); new ResizeObserver(resize).observe($('#stage')); resize(); setSun(); preset('street', 0); oc.addEventListener('change', () => dirty(2)); setTop('all'); await new Promise(r => setTimeout(r, 60)); for (let i = 0; i < 3; i++) { frame(performance.now()); await new Promise(r => setTimeout(r, 30)); }
  $('#load').classList.add('done'); setTimeout(() => $('#load').remove(), 900); app.ready = true; requestAnimationFrame(loop);
}
function patchPlain(m) { m.onBeforeCompile = s => { s.uniforms.uSky = U.uSky; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uSky;').replace('#include <lights_fragment_maps>', '#include <lights_fragment_maps>\nirradiance+=uSky*2.;'); }; }
// ------------------------------------------------------------------ light
const lerp3 = (a, b, t) => a.map((v, i) => mix(v, b[i], t));
export function lightFor(day, clock) {
  const s = sunAt(H, day, clock), a = s.alt, dayF = smooth(-5, 14, a), civ = smooth(-12, 0, a), warm = Math.exp(-(((a - 1.5) / 7) ** 2)); const air = 1 / Math.max(Math.sin(Math.max(a, .1) * Math.PI / 180), .04), tr = a > 0 ? Math.pow(.75, Math.pow(air, .678)) * smooth(-.6, 1.5, a) : 0;
  const top = lerp3(lerp3([.0012, .0022, .006], [.035, .06, .15], civ), [.30, .52, .98], dayF), hor = lerp3(lerp3([.0025, .004, .009], [.30, .20, .19], civ), [.86, 1.0, 1.12], dayF).map((v, i) => v * (1 + [.55, .12, -.25][i] * warm * civ)), k = Math.min(1, air / 9);
  return { ...s, dayF, civ, warm, top, hor, sunI: 21 * tr, sunC: [1, .95 - .34 * k, .88 - .60 * k], amb: (a => { const g = (a[0] + a[1] + a[2]) / 3; return a.map(v => mix(g, v, .55)); })(top.map((v, i) => (v * .5 + hor[i] * .5))) };
}
function applyLight(L) {
  const A = app, z = (L.az - H.north) * Math.PI / 180, a = Math.max(L.alt, .5) * Math.PI / 180, d = V(Math.cos(a) * Math.sin(z), Math.cos(a) * Math.cos(z), Math.sin(a)); A.sunDir = d; A.sun.position.copy(A.sun.target.position).addScaledVector(d, 70); A.sun.intensity = L.sunI; A.sun.color.setRGB(...L.sunC); A.sun.castShadow = L.sunI > .02;
  const u = A.sky.userData.u; u.uTop.value.setRGB(...L.top); u.uHor.value.setRGB(...L.hor); u.uGnd.value.setRGB(...L.amb.map((v, i) => (v + L.sunI * Math.sin(a) / Math.PI * L.sunC[i]) * (S.season === 'winter' || S.season === 'auto' && (S.day < 90 || S.day > 318) ? .8 : [.13, .15, .09][i]))); u.uSunC.value.setRGB(...L.sunC.map(c => c * L.sunI * .5)); u.uSunD.value.copy(d); u.uWarm.value = 1 + 3 * L.warm;
  const bounce = L.sunI * Math.sin(a) * .055; U.uSky.value.setRGB(...L.amb.map((v, i) => v + bounce * L.sunC[i])); U.uSunB.value.setRGB(...[1, .92, .8].map((v, i) => v * L.sunC[i] * L.sunI * (.35 + .65 * Math.sin(a)) * .016)); U.uRef.value.setRGB(...L.hor.map((v, i) => v * .55 + L.top[i] * .35)); U.uPriv.value.setRGB(...L.amb.map(v => v * .7 + lampF(L) * .22)); A.sc.environmentIntensity = Math.max(.004, (L.amb[1]) * .8);
  const k = lampF(L), c = tempRGB(S.temp), g = 3.1; U.uLampA.value.setRGB(...c.map(v => v * g * k)); const kb = S.lamps === 'off' ? 0 : S.lampLevel; U.uLampB.value.setRGB(...c.map(v => v * g * kb));
  for (const m of Object.values(A.mats.c)) { const e = m.userData.em; if (!e) continue; const s = e === 'emis_scr' ? .03 : e === 'emis_fire' ? 1.2 : .25 + 3.2 * (m.userData.B ? kb : k); m.color.setRGB(...(e === 'emis_fire' ? [1, .32, .06] : e === 'emis_scr' ? [.4, .6, .9] : c).map(v => v * s)); }
  const [mo] = [Math.floor(S.day / 30.5)], wint = S.season === 'auto' ? S.day < 90 || S.day > 318 : S.season === 'winter'; app.winter = wint; U.uSnow.value = wint ? 1 : 0; for (const o of A.leaves || []) o.visible = !wint && S.trees; for (const o of A.green || []) if (!A.leaves.includes(o)) o.visible = S.trees;
}
const lampF = L => S.lamps === 'off' ? 0 : S.lamps === 'on' ? S.lampLevel : S.lampLevel * (1 - smooth(-1, 9, L.alt)) + 0;
const tempRGB = t => t < 2850 ? [1, .74, .48] : t < 3500 ? [1, .82, .62] : [1, .93, .84];
function setSun() { app.L = lightFor(S.day, S.clock); applyLight(app.L); shadows(); dirty(20); app.ui?.sunText?.(); }
function shadows() { app.gl.shadowMap.needsUpdate = true; dirty(3); }
// ------------------------------------------------------------------ view state
const ORDER = { B: 0, G: 1, R1: 2, U: 2, R: 3, S: -1 }, TOP = { all: 3, roofless: 2, U: 2, G: 1, B: 0 }, ghost = new T.MeshBasicMaterial({ colorWrite: false, depthWrite: false });
function setTop(t) {
  S.top = t; const lim = TOP[t]; U.uLift.value = t === 'all' && !S.explode && !S.cut.axis ? 0 : S.mode === 'walk' ? 0 : 1;
  for (const [k, g] of Object.entries(app.grp)) { const on = S.mode === 'walk' || ORDER[k] <= lim, cast = !on && S.keepShade && !S.explode; g.visible = on || cast; g.traverse(o => { if (o.isMesh) { o.userData.m0 ??= o.material; const hide = !on; if (hide !== !!o.userData.gh) { o.userData.gh = hide; if (hide) o.userData.m0 = o.material; o.material = hide ? (o.userData.mat?.startsWith('glass') || o.userData.mat?.startsWith('emis') ? ghost : ghostFor(o)) : o.userData.m0; } } }); g.userData.on = on; }
  shadows(); app.ui?.refresh?.();
}
const ghostFor = o => ghost;
function setExplode(e) { S.explode = e; const o = { S: 0, B: 3.2, G: 6.6, R1: 8.2, U: 10, R: 13.4 }; for (const k in o) app.grp[k].position.y = e * o[k]; setTop(S.top); if (app.hi) highlight(S.sel); }
function setCut() { const c = S.cut, gl = app.gl; if (!c.axis || S.mode === 'walk') { gl.clippingPlanes = []; U.uCut.value = 0; } else { const [a, b] = c.axis === 'x' ? [-1.6, 13.75] : c.axis === 'y' ? [-.05, 17.6] : [-2.4, 9.4], p = mix(a, b, c.pos), s = c.flip ? -1 : 1, n = c.axis === 'x' ? new T.Vector3(-s, 0, 0) : c.axis === 'y' ? new T.Vector3(0, 0, -s) : new T.Vector3(0, -1, 0); c.at = p; gl.clippingPlanes = [new T.Plane(n, c.axis === 'x' ? s * p : c.axis === 'y' ? -s * p : p)]; U.uCut.value = 1; }
  for (const m of Object.values(app.mats.c)) { if (!m.isMeshStandardMaterial) continue; m.userData.sd ??= m.side; const sd = U.uCut.value ? T.DoubleSide : m.userData.sd; if (m.side !== sd) { m.side = sd; m.needsUpdate = true; } } setTop(S.top); }
const cy = { street: [[11.6, 31.5, 2.1], [6.1, 11, 3.2], 46], garden: [[9.6, -13.2, 2.3], [6.2, 2, 3.1], 52], west: [[-20, 17, 7], [5, 7, 2.6], 36], east: [[33, 14, 6.5], [7, 6.5, 2.8], 34], above: [[26, -21, 21], [6.2, 4.4, .6], 36], fellowship: [[-2.1, 22.4, 1.9], [-.8, 12, 1.5], 50], patio: [[10.8, -7.6, 2.0], [6.3, 0, 1.9], 52], plan: [[6.4, 5.2, 46], [6.4, 5.9, 0], 36] };
app.presets = cy;
function fly(p, t, fov = 40, ms = 1100) {
  const c = app.cam, o = app.oc, a = c.position.clone(), b = o.target.clone(), f = c.fov, go = q => { const e = q < .5 ? 4 * q ** 3 : 1 - (-2 * q + 2) ** 3 / 2; c.position.lerpVectors(a, p, e); o.target.lerpVectors(b, t, e); c.fov = mix(f, fov, e); c.updateProjectionMatrix(); o.update(); dirty(3); };
  if (!ms || matchMedia('(prefers-reduced-motion:reduce)').matches) { app.anim = null; return go(1); } const t0 = performance.now(); app.anim = n => { const q = clamp((n - t0) / ms, 0, 1); go(q); return q < 1; };
}
function preset(k, ms) { const [p, t, f] = cy[k], asp = app.cam.aspect / (S.compare ? 2 : 1), w = asp < 1.35 ? 1.35 / asp : 1, P = V(...p), Q = V(...t), e = S.explode; P.sub(Q).multiplyScalar(w * (1 + .75 * e)).add(Q); P.y += 5.5 * e; Q.y += 5.5 * e; if (P.y < 1.2) P.y = 1.2; fly(P, Q, f, ms); }
function levelView(t) { setTop(t); const z = { B: -2.5, G: .6, U: 4, roofless: 4 }[t]; if (z === undefined) return preset('above'); const w = app.cam.aspect < 1.2 ? 1.3 / app.cam.aspect : 1; fly(V(6.4, 6 - 13.5 * w, z + 22 * w), V(6.4, 5.4, z), 38); }
// ------------------------------------------------------------------ rooms, picking, measuring
const poly = { in(p, x, y) { let c = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if (p[i][1] > y !== p[j][1] > y && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) c = !c; return c; } }; app.poly = poly;
const roomAt = app.roomAt = (x, y, z, lv) => H.rooms.find(r => (lv ? r.level === lv : z > r.z - .4 && z < r.z + r.h + .2) && poly.in(r.poly, x, y) && r.id !== 'G-COAT') || (lv ? null : null);
function highlight(id) {
  if (app.hi) { app.hi.removeFromParent(); app.hi.geometry.dispose(); app.hi = null; } S.sel = id; const r = H.rooms.find(q => q.id === id); if (!r) { dirty(); return; }
  const s = new T.Shape(r.poly.map(p => new T.Vector2(...p))), g = new T.ShapeGeometry(s); g.rotateX(-Math.PI / 2); app.hi = new T.Mesh(g, new T.MeshBasicMaterial({ color: new T.Color(.62, .30, .09), transparent: true, opacity: .34, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4 })); app.hi.position.y = r.z + .03; app.hi.renderOrder = 3; app.grp[r.level].add(app.hi); dirty(4);
}
function ray(ev) { const r = app.gl.domElement.getBoundingClientRect(), m = new T.Vector2((ev.clientX - r.left) / r.width * 2 - 1, 1 - (ev.clientY - r.top) / r.height * 2), rc = new T.Raycaster(); app.cam.updateMatrixWorld(); rc.setFromCamera(m, app.cam); const pl = app.gl.clippingPlanes; return rc.intersectObjects(app.pick.filter(o => !o.userData.gh && visible(o)), false).find(h => pl.every(p => p.distanceToPoint(h.point) > -.001)); }
const visible = o => { for (; o; o = o.parent) if (!o.visible) return false; return true; };
function describe(h) {
  const u = h.object.userData.host, lv = u.lv, off = app.grp[lv]?.position.y || 0, x = h.point.x, y = -h.point.z, z = h.point.y - off, out = { x, y, z, lv, mat: h.object.userData.mat, u };
  const near = H.openings.filter(o => o.kind !== 'opening' && x > o.rect[0] - .09 && x < o.rect[2] + .09 && y > o.rect[1] - .09 && y < o.rect[3] + .09 && z > o.z0 - .05 && z < o.z1 + .08); if (u.g === 'DOOR') out.open = H.openings.find(o => o.id === u.id); else if (near[0] && (u.g === 'GLASS' || u.g === 'FIT')) out.open = near[0];
  if (u.g === 'ITEM') out.item = H.furniture.find(f => f.id === u.id); const n = h.face ? h.face.normal.clone().transformDirection(h.object.matrixWorld) : new T.Vector3(); out.room = roomAt(x + n.x * .12, y - n.z * .12, z + (n.y > .5 ? .1 : 0)); return out;
}
function bindPick() {
  const el = app.gl.domElement; let d; el.addEventListener('pointerdown', e => { d = [e.clientX, e.clientY, performance.now()]; }); el.addEventListener('pointerup', e => {
    if (!d || Math.hypot(e.clientX - d[0], e.clientY - d[1]) > 6 || performance.now() - d[2] > 600 || !['house', 'walk'].includes(S.mode)) return; const h = ray(e); if (S.measure) return h && measure(h); if (!h) { highlight(null); return app.ui.card(null); }
    const q = describe(h); if (S.mode === 'house' && S.top !== 'all' && q.room) highlight(q.room.id); else highlight(null); app.ui.card(q); });
}
const M_ = { pts: [], g: null };
function measure(h) {
  const g = h.object.geometry, ix = g.index, a = g.attributes.position, p = h.point.clone(), f = h.face; let best = p, bd = 14; const r = app.gl.domElement.getBoundingClientRect(), px = v => { const q = v.clone().project(app.cam); return [q.x * r.width / 2, q.y * r.height / 2]; }, p0 = px(p);
  for (const i of [f.a, f.b, f.c]) { const v = new T.Vector3().fromBufferAttribute(a, i).applyMatrix4(h.object.matrixWorld), q = px(v), d = Math.hypot(q[0] - p0[0], q[1] - p0[1]); if (d < bd) { bd = d; best = v; } }
  if (M_.pts.length === 2) clearMeasure(); M_.pts.push(best); if (!M_.g) app.sc.add(M_.g = new T.Group()); const s = new T.Mesh(new T.SphereGeometry(.05, 16, 12), new T.MeshBasicMaterial({ color: 0xc4581a, depthTest: false })); s.position.copy(best); s.renderOrder = 20; M_.g.add(s);
  if (M_.pts.length === 2) { const [q, w] = M_.pts, l = new T.Mesh(new T.CylinderGeometry(.014, .014, q.distanceTo(w), 8), s.material); l.position.copy(q).lerp(w, .5); l.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), w.clone().sub(q).normalize()); l.renderOrder = 20; M_.g.add(l); } app.ui.measure(M_.pts); dirty(4);
}
function clearMeasure() { M_.pts.length = 0; if (M_.g) { M_.g.removeFromParent(); M_.g = null; } app.ui?.measure([]); dirty(3); }
app.measurePts = M_.pts;
// ------------------------------------------------------------------ modes
function setMode(m) {
  const was = S.mode; if (m === was) return; S.mode = m; document.body.dataset.mode = m; if (m === 'walk') { app.house = [app.cam.position.clone(), app.oc.target.clone(), app.cam.fov, S.top]; S.compare = false; S.measure = false; clearMeasure(); highlight(null); setExplode(0); setCut(); app.oc.enabled = false; app.walk.enter(); } else if (was === 'walk') { app.walk.leave(); app.oc.enabled = true; const [p, t, f, top] = app.house; app.cam.up.set(0, 1, 0); fly(p, t, f, 0); setTop(top); setCut(); for (const d of app.doors) d.to = 0; }
  app.ui.mode(m); resize(); shadows(); dirty(30);
}
function resize() { const r = $('#stage').getBoundingClientRect(), w = Math.max(2, r.width), h = Math.max(2, r.height), p = app.gl.getPixelRatio(); app.gl.setSize(w, h, false); app.rt.setSize(Math.floor(w * p), Math.floor(h * p)); app.cam.aspect = w / h; const pw = !document.body.classList.contains('closed') && innerWidth > 820 && S.mode === 'house' && !S.compare ? 324 : 0; const ph = innerWidth <= 820 && !document.body.classList.contains('closed') && S.mode === 'house' ? h * .26 : 0; if (pw || ph) app.cam.setViewOffset(w, h, pw / 2, ph, w, h); else app.cam.clearViewOffset(); app.cam.updateProjectionMatrix(); dirty(4); }
let need = 10; const dirty = app.dirty = (n = 2) => { need = Math.max(need, n); };
// ------------------------------------------------------------------ frame
let last = 0, tick = 0, ex = .16, exT = .16, reading = false;
function draw(rt, x, w) { const { gl, sc, cam, sky } = app; rt.viewport.set(x, 0, w, rt.height); rt.scissor.set(x, 0, w, rt.height); rt.scissorTest = true; sky.position.copy(cam.position); gl.setRenderTarget(rt); gl.clear(); gl.render(sc, cam); }
function frame(now) {
  const { gl, cam, rt, fs, oCam } = app, W = rt.width; gl.info.reset();
  if (S.compare && S.mode === 'house') { const hw = Math.floor(W / 2), asp = cam.aspect; cam.aspect = hw / rt.height; cam.updateProjectionMatrix(); const day = S.day, se = S.season; for (const [i, d] of [[0, doy(6, 21)], [1, doy(12, 21)]]) { S.day = d; S.season = 'auto'; applyLight(lightFor(d, S.clock)); gl.shadowMap.needsUpdate = true; draw(rt, i * hw, hw); } S.day = day; S.season = se; cam.aspect = asp; cam.updateProjectionMatrix(); applyLight(app.L); }
  else draw(rt, 0, W);
  rt.viewport.set(0, 0, W, rt.height); rt.scissorTest = false;
  if (tick++ % 6 === 0 && !reading) { fs.material = meterMat; meterMat.uniforms.tD.value = rt.texture; gl.setRenderTarget(app.mrt); gl.render(fs, oCam); reading = true; const b = new Float32Array(16 * 16 * 4); gl.readRenderTargetPixelsAsync(app.mrt, 0, 0, 16, 16, b).then(() => { let s = 0, wt = 0; for (let i = 0; i < 256; i++) { const k = i >> 4 < 4 ? .7 : 1; s += b[i * 4] * k; wt += k; } const l = Math.exp(s / wt); app.lum = l; const night = 1 - app.L.dayF, key = mix(.17, S.mode === 'walk' ? .33 : .22, night * (S.lamps === 'on' ? .7 : 1)); exT = clamp(Math.pow(key / l, .9), .07, 9); reading = false; if (Math.abs(exT / ex - 1) > .03) dirty(2); }).catch(() => { reading = false; }); }
  const k = app.snapT > 0 ? (app.snapT--, dirty(2), .4) : S.mode === 'walk' ? .11 : .16; ex = ex * Math.pow(exT / ex, k); if (Math.abs(exT / ex - 1) > .02) dirty(2); app.ex = ex;
  fs.material = outMat; outMat.uniforms.tD.value = rt.texture; outMat.uniforms.toneMappingExposure.value = ex; gl.setRenderTarget(null); gl.render(fs, oCam); app.calls = gl.info.render.calls; app.tris = gl.info.render.triangles;
}
function loop(now) {
  requestAnimationFrame(loop); const dt = Math.min(.05, (now - last) / 1000); last = now; if (!['house', 'walk'].includes(S.mode) || document.hidden) return;
  if (app.anim && !app.anim(now)) app.anim = null; if (S.mode === 'house') app.oc.update(); if (S.mode === 'walk' && app.walk.step(dt)) dirty(8); if (app.play) { app.play(dt); }
  let mv = false; for (const d of app.doors) if (Math.abs(d.t - d.to) > .001) { d.t += clamp(d.to - d.t, -dt * 1.9, dt * 1.9); const e = d.t * d.t * (3 - 2 * d.t); if (d.u.door === 'slide') d.n.position.set(d.p.x + d.u.sx * e, d.p.y, d.p.z - d.u.sy * e); else d.n.rotation.y = d.ry + d.u.ang * e; mv = true; } if (mv) shadows();
  if (need > 0) { need--; frame(now); app.fps = app.fps ? app.fps * .95 + (1 / Math.max(dt, .004)) * .05 : 60; app.ui.overlay(); }
}
Object.assign(app, { setSun, setTop, setExplode, setCut, setMode, resize, preset, levelView, fly, highlight, sunAt, clearMeasure, shadows, describe, ray, frame, lightFor, applyLight });
boot().catch(e => { console.error(e); $('#load p').textContent = 'The 3D view could not start. This page needs a current browser with WebGL 2 switched on. ' + e.message; });
