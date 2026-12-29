// Materials. Light = real-time sun + two Cycles bakes (sky, lamps) scaled by time of day.
import * as T from 'three';
export const U = {
  uSky: { value: new T.Color(1, 1, 1) }, uLampA: { value: new T.Color(0, 0, 0) }, uLampB: { value: new T.Color(1, .8, .6) }, uLift: { value: 0 }, uSunB: { value: new T.Color(0, 0, 0) }, uSnow: { value: 0 }, uCut: { value: 0 }, uPoche: { value: new T.Color(.05, .05, .055) },
  uRef: { value: new T.Color(.7, .85, 1) }, uInside: { value: 0 }, uTint: { value: new T.Vector4(.75, .86, .88, .07) }, uPriv: { value: new T.Color(1, 1, 1) }
};
const ROUGH = { tile: .45, stone_floor: .5, oak: .5, quartz: .28, walnut: .5, oakv: .55, cedar: .7, soffit: .7, deck: .75 };
export function patch(m, { lm = null, vtx = false, B = false, snow = false } = {}) {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uSky: U.uSky, uLamp: B ? U.uLampB : U.uLampA, uLampB: U.uLampB, uSunB: U.uSunB, uLift: U.uLift, uSnow: U.uSnow, uCut: U.uCut, uPoche: U.uPoche, uLM: { value: lm } });
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\nvarying vec3 vWN;varying vec2 vBk;varying float vWY;${lm ? 'attribute vec2 lmuv;' : vtx ? 'attribute vec2 bk;' : ''}`)
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>\n#ifdef USE_INSTANCING\nvWN=normalize(mat3(modelMatrix)*mat3(instanceMatrix)*objectNormal);\n#else\nvWN=normalize(mat3(modelMatrix)*objectNormal);\n#endif\nvWY=(modelMatrix*vec4(position,1.)).y;vBk=${lm ? 'lmuv' : vtx ? 'bk' : 'vec2(1.,0.)'};`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vWN;varying vec2 vBk;varying float vWY;uniform vec3 uSky,uLamp,uLampB,uSunB,uPoche;uniform float uLift,uSnow,uCut;${lm ? 'uniform sampler2D uLM;' : ''}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        vec2 bkv=${lm ? 'texture2D(uLM,vBk).rg' : 'vBk'}; float skyV=bkv.r*bkv.r*bkv.r, lampV=bkv.g*bkv.g*bkv.g;
        ${snow ? 'float sn=uSnow*smoothstep(.55,.8,normalize(vWN).y)*smoothstep(.22,.5,skyV); diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.84,.88,.95),sn);' : ''}
        float skyL=mix(skyV,.92*pow(max(skyV,.02),.26),uLift);`)
      .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${snow ? 'roughnessFactor=mix(roughnessFactor,.9,sn);' : ''}`)
      .replace('#include <lights_fragment_maps>', `#include <lights_fragment_maps>
        vec3 lampC=vWY<.35&&normalize(vWN).y<-.5?uLampB:uLamp;   // basement ceilings belong to the ground-floor group
        irradiance=(skyL*uSky+sqrt(skyL)*(1.-skyL)*uSunB+lampV*lampC)*PI;
        #if defined(RE_IndirectSpecular)
        radiance*=clamp(sqrt(skyL)+lampV*uLamp.r*1.5,0.,1.);
        #endif`)
      .replace('#include <opaque_fragment>', 'if(uCut>.5&&!gl_FrontFacing) outgoingLight=uPoche;\n#include <opaque_fragment>');
  };
  m.customProgramCacheKey = () => [lm ? 1 : 0, vtx, snow].join(); return m;
}
const glassV = `varying vec3 vP,vN;
#include <clipping_planes_pars_vertex>
void main(){vec4 mvPosition=modelViewMatrix*vec4(position,1.);vP=mvPosition.xyz;vN=normalMatrix*normal;gl_Position=projectionMatrix*mvPosition;
#include <clipping_planes_vertex>
}`;
export const glassMat = (priv, inner) => new T.ShaderMaterial({
  transparent: true, depthWrite: false, clipping: true, side: T.FrontSide, uniforms: { ...U }, vertexShader: glassV, fragmentShader: `varying vec3 vP,vN;uniform vec3 uRef,uPriv;uniform vec4 uTint;uniform float uInside;
#include <clipping_planes_pars_fragment>
void main(){
#include <clipping_planes_fragment>
float c=abs(dot(normalize(vN),normalize(vP)));float F=.05+.95*pow(1.-c,4.);F*=${inner ? '.22' : 'mix(1.5,.25,uInside)'};
${priv ? 'gl_FragColor=vec4(mix(uPriv,uRef,F*.5),.86);' : 'vec3 col=mix(uTint.rgb*uRef*.12,uRef,clamp(F,0.,1.));gl_FragColor=vec4(col,clamp(uTint.a+F,0.,.95));'}
}` });
export class Mats {
  constructor(P, tex, lms, aniso) { this.P = P; this.tex = tex; this.lms = lms; this.aniso = aniso; this.c = {}; this.by = {}; this.t = {}; }
  texture(name, kind) {
    const k = `${name}_${kind}`; if (!this.tex[k]) return null; if (this.t[k]) return this.t[k];
    const im = new Image(), t = this.t[k] = new T.Texture(im); im.onload = () => { t.needsUpdate = true; this.onload?.(); }; im.src = this.tex[k];
    t.wrapS = t.wrapT = T.RepeatWrapping; t.anisotropy = this.aniso; if (kind === 'col') t.colorSpace = T.SRGBColorSpace; return t;
  }
  get(name, ctx = {}, src = null) {
    const k = [name, ctx.lm || '', ctx.vtx ? 1 : 0, ctx.B ? 1 : 0, ctx.snow ? 1 : 0, ctx.tag || ''].join('|'); if (this.c[k]) return this.c[k]; let m;
    if (name === 'glass') m = this.glass ??= glassMat(false);
    else if (name === 'glass_int') m = this.gint ??= glassMat(false, true);
    else if (name === 'glass_priv') m = this.priv ??= glassMat(true);
    else if (name.startsWith('emis')) { m = new T.MeshBasicMaterial({ color: 0xffffff, toneMapped: false }); m.userData.em = name; }
    else if (!this.P[name] && src) { m = src.clone(); m.vertexColors = false; if (m.map) m.map.anisotropy = 4; m.envMapIntensity = .6; patch(m, ctx); }
    else {
      const [tx, , tint, ro, me] = this.P[name] || [null, 1, [.6, .6, .6], .8]; m = new T.MeshStandardMaterial({ roughness: ro ?? ROUGH[name] ?? .85, metalness: me || 0, envMapIntensity: .8 }); m.color.setRGB(...(tint || [1, 1, 1]));
      if (tx) { const n = tx.replace('S:', ''); m.map = this.texture(n, 'col'); m.normalMap = this.texture(n, 'nor'); m.normalScale.set(.8, .8); }
      if (/leaf|grassb|fescue|hedge/.test(name)) m.side = T.DoubleSide; patch(m, { ...ctx, lm: ctx.lm ? this.lms[ctx.lm] : null });
    }
    m.name = name; m.userData.base = m.color?.clone(); (this.by[name + (ctx.tag || '')] ??= []).push(m); return this.c[k] = m;
  }
  paint(name, color, texName) {                                                    // recolour every variant of one material
    for (const m of this.by[name] || []) { m.color.setRGB(...color); if (texName !== undefined) { const h = !!m.map; m.map = texName ? this.texture(texName, 'col') : null; m.normalMap = texName ? this.texture(texName, 'nor') : null; if (h !== !!m.map) m.needsUpdate = true; } }
  }
}
const skyF = `varying vec3 vD;uniform vec3 uTop,uHor,uGnd,uSunC,uSunD;uniform float uWarm;void main(){vec3 d=normalize(vD);float h=max(d.y,0.);vec3 c=mix(uHor,uTop,1.-pow(1.-h,3.2));
float s=max(dot(d,uSunD),0.);c+=uSunC*(pow(s,900.)*6.+pow(s,24.)*.16+pow(s,4.)*.10*uWarm);c=mix(c,mix(uHor*.82,uGnd,smoothstep(0.,-.16,d.y)),smoothstep(.004,-.012,d.y));gl_FragColor=vec4(c,1.);}`;
export function makeSky() {
  const u = { uTop: { value: new T.Color() }, uHor: { value: new T.Color() }, uGnd: { value: new T.Color() }, uSunC: { value: new T.Color() }, uSunD: { value: new T.Vector3(0, 1, 0) }, uWarm: { value: 0 } };
  const m = new T.Mesh(new T.SphereGeometry(400, 48, 24), new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, uniforms: u, vertexShader: 'varying vec3 vD;void main(){vD=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: skyF })); m.frustumCulled = false; m.renderOrder = -10; m.userData.u = u; return m;
}
// final pass: AgX film curve with a little contrast, and a coarse meter for eye adaptation
export const outMat = new T.RawShaderMaterial({ glslVersion: T.GLSL3, depthTest: false, depthWrite: false, uniforms: { tD: { value: null }, toneMappingExposure: { value: 1 } }, vertexShader: 'precision highp float;in vec3 position;in vec2 uv;out vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `precision highp float;in vec2 v;out vec4 o;uniform sampler2D tD;
#include <tonemapping_pars_fragment>
#include <colorspace_pars_fragment>
void main(){vec3 c=AgXToneMapping(max(texture(tD,v).rgb,0.));c=pow(c,vec3(1.18))*1.06;float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,1.14);o=sRGBTransferOETF(vec4(clamp(c,0.,1.),1.));}` });
export const meterMat = new T.RawShaderMaterial({ glslVersion: T.GLSL3, depthTest: false, depthWrite: false, uniforms: { tD: { value: null } }, vertexShader: outMat.vertexShader, fragmentShader: `precision highp float;in vec2 v;out vec4 o;uniform sampler2D tD;void main(){float s=0.;for(int i=0;i<4;i++)for(int j=0;j<4;j++){vec3 c=texture(tD,v+(vec2(i,j)-1.5)/64.).rgb;s+=log(clamp(dot(c,vec3(.21,.72,.07)),.0004,40.));}o=vec4(s/16.,0.,0.,1.);}` });
