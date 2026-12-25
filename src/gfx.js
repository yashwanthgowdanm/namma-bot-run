import * as THREE from 'three';
import { Post } from './post.js';
import { U, BEND } from './materials.js';

const C = (h) => new THREE.Color(h);
// az = sun azimuth relative to world -Z (degrees, + = right), el = elevation
export const MOODS = {
  golden: { name: 'Golden hour', top: '#3f6fb5', mid: '#f3a672', hor: '#ffd9a0', gnd: '#8a6a55', sun: '#ffb869', sunI: 4.4, az: 28, el: 17, hemi: '#ffd9b8', hemiG: '#7a5a48', hemiI: 1.05, env: 1.0, fog: '#e9b48c', fogS: '#ffc987', fd: .0042, fm: .9, fh: .02, night: .3, wet: 0, rain: 0, wind: .5, exp: 1.02, cloud: .5, cloudC: '#ffd2b0', cloudD: '#b0707a', star: 0, bloom: .38, ray: .55, sat: 1.1, tint: '#fff4e6' },
  rain: { name: 'Monsoon', top: '#465463', mid: '#77858f', hor: '#a9b5b8', gnd: '#4d5355', sun: '#cfdbe6', sunI: 1.15, az: -24, el: 48, hemi: '#c3d2dc', hemiG: '#565a58', hemiI: 1.15, env: .8, fog: '#8b9aa3', fogS: '#a8b6bd', fd: .0088, fm: .97, fh: .008, night: .55, wet: 1, rain: 1, wind: 1.7, exp: 1.0, cloud: 1, cloudC: '#95a2aa', cloudD: '#4a5560', star: 0, bloom: .45, ray: 0, sat: 1.04, tint: '#eef6ff' },
  night: { name: 'Night lights', top: '#060a1e', mid: '#141b42', hor: '#4a3a66', gnd: '#15131f', sun: '#8ea6ff', sunI: 1.0, az: -32, el: 38, hemi: '#5a6cc0', hemiG: '#4a3340', hemiI: 1.0, env: .8, fog: '#2a2450', fogS: '#45407c', fd: .0052, fm: .93, fh: .015, night: 1, wet: .42, rain: 0, wind: .4, exp: 1.18, cloud: .32, cloudC: '#3a3a68', cloudD: '#15183a', star: 1, bloom: .72, ray: 0, sat: 1.14, tint: '#f4f0ff' },
  mist: { name: 'Misty morning', top: '#8fb0cc', mid: '#d3dce0', hor: '#f3ead8', gnd: '#8f9488', sun: '#ffeccb', sunI: 2.1, az: -16, el: 24, hemi: '#dfeaf2', hemiG: '#8a8d78', hemiI: .95, env: .85, fog: '#d5dedf', fogS: '#fff0cd', fd: .0092, fm: .95, fh: .055, night: .12, wet: .22, rain: 0, wind: .25, exp: 1.0, cloud: .6, cloudC: '#ffffff', cloudD: '#c2ced6', star: 0, bloom: .26, ray: .42, sat: 1.0, tint: '#fbfff8' },
};
const COLK = ['top', 'mid', 'hor', 'gnd', 'sun', 'hemi', 'hemiG', 'fog', 'fogS', 'cloudC', 'cloudD', 'tint'];
for (const m of Object.values(MOODS)) for (const k of COLK) m[k] = C(m[k]);

// lod = how far full-detail models reach; bdiv/bmips = glow resolution; shadowSkip = redraw shadows every n frames
export const QUALITY = {
  ultra: { rfar: 140, dpr: 2, shadow: 4096, msaa: 4, refl: .6, view: 1, parts: 1, rays: 40, bdiv: 2, bmips: 7, lod: 1.6, lamps: 1, skip: 1 },
  high: { rfar: 95, dpr: 1.5, shadow: 2048, msaa: 4, refl: .4, view: 1, parts: .7, rays: 24, bdiv: 2, bmips: 6, lod: 1, lamps: 1, skip: 1 },
  medium: { rfar: 60, dpr: 1.25, shadow: 2048, msaa: 0, refl: .3, view: .85, parts: .5, rays: 12, bdiv: 4, bmips: 5, lod: .7, lamps: 0, skip: 1 },
  low: { rfar: 1, dpr: 1, shadow: 1024, msaa: 0, refl: 0, view: .68, parts: .3, rays: 0, bdiv: 4, bmips: 4, lod: .42, lamps: 0, skip: 2 },
};
export const TIERS = ['low', 'medium', 'high', 'ultra'];

const SKY_FS = /* glsl */`
varying vec3 vD; uniform vec3 top, mid, hor, gnd, sun, cloudC, cloudD; uniform vec3 uSunDir; uniform float cloud, star, uTime, flash; uniform sampler2D uNoise; uniform float envPass;
float h(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
void main(){
  vec3 d = normalize(vD); float y = d.y; vec3 c = mix(hor, mid, smoothstep(0., .22, y)); c = mix(c, top, smoothstep(.12, .72, y));
  float sd = max(dot(d, uSunDir), 0.); float day = 1. - star; c += sun * (pow(sd, 5.) * .16 + pow(sd, 48.) * .4) * day;
  if (star > .01 && y > 0.) { vec3 q = d * 190.; vec3 i = floor(q); float r = h(i); float s = step(.9955, r) * smoothstep(.5, .1, length(fract(q) - .5)); c += s * star * (.6 + .6 * sin(uTime * 3. + r * 900.)) * smoothstep(.02, .3, y) * 1.6; }
  float disc = smoothstep(.99945, .9997, sd); if (star > .5) { disc = smoothstep(.9991, .9994, sd); float cr = texture2D(uNoise, d.xy * 9.).r; c += disc * vec3(1.6, 1.65, 1.9) * (.7 + .5 * cr) + pow(sd, 260.) * vec3(.3, .36, .6); } else c += disc * sun * 9. * (1. - cloud * .9) * (1. - envPass);
  if (y > .015) { vec2 p = d.xz / (y + .16); vec2 w = vec2(uTime * .0035, uTime * .0016); float n = texture2D(uNoise, p * .055 + w).r * .62 + texture2D(uNoise, p * .15 + w * 1.7).g * .28 + texture2D(uNoise, p * .5 - w).b * .1;
    float n2 = texture2D(uNoise, p * .055 + w + uSunDir.xz * .035).r * .62 + texture2D(uNoise, p * .15 + w * 1.7 + uSunDir.xz * .05).g * .28 + .05; float k = smoothstep(.62 - cloud * .3, .86 - cloud * .24, n); float lit = clamp(.55 + (n - n2) * 5., 0., 1.);
    vec3 cc = mix(cloudD, cloudC, lit) + sun * pow(sd, 8.) * .45 * lit * day + flash * vec3(.8, .9, 1.2) * n; c = mix(c, cc, k * smoothstep(.015, .16, y) * .92); }
  c = mix(c, gnd, smoothstep(.0, -.08, y)); c += flash * .25; gl_FragColor = vec4(c, 1.); }`;

export class Gfx {
  constructor(canvas) {
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: false });
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.toneMapping = THREE.NoToneMapping; r.info.autoReset = false;
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(64, 1, .1, 900);
    this.sun = new THREE.DirectionalLight('#fff', 3); this.sun.castShadow = true; const sc = this.sun.shadow.camera; sc.near = 1; sc.far = 190; sc.left = -34; sc.right = 34; sc.top = 52; sc.bottom = -30; this.sun.shadow.bias = -.0004; this.sun.shadow.normalBias = .035;
    this.hemi = new THREE.HemisphereLight('#fff', '#888', .6); this.scene.add(this.sun, this.sun.target, this.hemi);
    this.lamps = [0, 1].map(() => { const p = new THREE.PointLight('#ffc37a', 0, 15, 1.6); this.scene.add(p); return p; });
    this.head = new THREE.SpotLight('#ffe2b0', 0, 30, .55, .6, 1.4); this.scene.add(this.head, this.head.target);
    this.su = { top: { value: C('#fff') }, mid: { value: C('#fff') }, hor: { value: C('#fff') }, gnd: { value: C('#fff') }, sun: { value: C('#fff') }, cloudC: { value: C('#fff') }, cloudD: { value: C('#fff') }, uSunDir: { value: new THREE.Vector3(0, 1, 0) }, cloud: { value: 0 }, star: { value: 0 }, uTime: U.uTime, flash: U.uFlash, uNoise: U.uNoise, envPass: { value: 0 } };
    const sm = new THREE.ShaderMaterial({ uniforms: this.su, side: THREE.BackSide, depthWrite: false, depthTest: true, vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * mat4(mat3(modelViewMatrix)) * vec4(position, 1.); gl_Position = p.xyww; }', fragmentShader: SKY_FS });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(100, 32, 20), sm); this.sky.renderOrder = 40; this.sky.frustumCulled = false; this.scene.add(this.sky);
    this.moodEnv = {}; this.cur = {}; this.from = null; this.t = 1; this.noReflect = []; this.fx = { blur: 0, ca: 0, hurt: 0, glow: 0, fade: 0, boost: 0 };
    this.buildPost(); this.studio = null;
  }
  buildEnvs() {   // prefilter one environment per mood
    const pm = new THREE.PMREMGenerator(this.r); const s = new THREE.Scene(); const m = new THREE.Mesh(this.sky.geometry, this.sky.material); s.add(m); this.su.envPass.value = 1;
    for (const k in MOODS) { this.applySky(MOODS[k]); this.moodEnv[k] = pm.fromScene(s, .02, .1, 200).texture; }
    this.su.envPass.value = 0; const st = new THREE.Scene(); st.background = C('#0b0a14');
    const panel = (w, h, x, y, z, c, i) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: C(c).multiplyScalar(i), side: 2 })); q.position.set(x, y, z); q.lookAt(0, 0, 0); st.add(q); };
    panel(6, 4, -5, 4, 5, '#ffe6c4', 7); panel(3, 7, 7, 2, 1, '#ff4fa0', 5); panel(3, 7, -7, 1, -3, '#32d6ff', 5); panel(8, 3, 0, 8, 0, '#ffffff', 3); panel(9, 3, 0, 3, -8, '#8a5cff', 3.5);
    this.studioEnv = pm.fromScene(st, .03).texture; pm.dispose();
  }
  sunDir(m, out) { const a = m.az * Math.PI / 180, e = m.el * Math.PI / 180; return out.set(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)); }
  setMood(k, instant, yaw = 0) {
    this.mood = k; this.from = { ...this.cur }; for (const c of COLK) this.from[c] = this.cur[c]?.clone(); this.to = MOODS[k]; this.fromDir = this.dir?.clone(); this.toDir = this.sunDir(MOODS[k], new THREE.Vector3()).applyAxisAngle(new THREE.Vector3(0, 1, 0), yaw);
    this.t = instant || !this.dir ? 1 : 0; if (this.t === 1) this.applyMood(1);
  }
  applySky(m, dir) { const s = this.su; for (const k of ['top', 'mid', 'hor', 'gnd', 'sun', 'cloudC', 'cloudD']) s[k].value.copy(m[k]); s.cloud.value = m.cloud; s.star.value = m.star; if (dir) s.uSunDir.value.copy(dir); else this.sunDir(m, s.uSunDir.value); }
  applyMood(t) {
    const a = t >= 1 ? this.to : this.from, b = this.to, c = this.cur, e = t * t * (3 - 2 * t);
    for (const k in b) { if (k === 'name') continue; if (b[k].isColor) { c[k] = c[k] || C('#000'); c[k].copy(a[k]).lerp(b[k], e); } else c[k] = a[k] + (b[k] - a[k]) * e; }
    this.dir = this.dir || new THREE.Vector3(); this.dir.copy(t >= 1 ? this.toDir : this.fromDir).lerp(this.toDir, e).normalize(); this.applySky(c, this.dir);
    U.uFogCol.value.copy(c.fog); U.uFogSun.value.copy(c.fogS); U.uFog.value.set(c.fd * (1 + (1 - (this.Q?.view ?? 1)) * 1.3), c.fm, c.fh, 16); U.uNight.value = c.night; U.uWet.value = c.wet; U.uRain.value = c.rain; U.uWind.value = c.wind; U.uSunDir.value.copy(this.dir); U.uSunCol.value.copy(c.sun).multiplyScalar(c.sunI * .3);
    this.sun.color.copy(c.sun); this.sun.intensity = c.sunI; this.hemi.color.copy(c.hemi); this.hemi.groundColor.copy(c.hemiG); this.hemi.intensity = c.hemiI; this.scene.environment = this.moodEnv[e > .5 || !this.lastEnv ? this.mood : this.lastEnv]; if (t >= 1) this.lastEnv = this.mood;
    this.scene.environmentIntensity = c.env * (t < 1 ? .55 + .45 * Math.abs(e * 2 - 1) : 1);
  }
  buildPost() { this.post = new Post(this.r); this.scale = 1; }
  setQuality(q) {
    this.q = q; const Q = this.Q = QUALITY[q], s = this.sun.shadow; if (s.mapSize.x !== Q.shadow) { s.mapSize.set(Q.shadow, Q.shadow); s.map?.dispose(); s.map = null; } this.lamps.forEach((l) => (l.visible = !!Q.lamps)); this.head.visible = !!Q.lamps;
    this.refl?.dispose(); this.refl = Q.refl ? this.post.target(4, 4, 0, true) : null; U.uRefl.value = this.refl?.texture || null; this.resize(); if (this.cur.fd !== undefined) this.applyMood(this.t);
  }
  setScale(k) { this.scale = k; this.resize(); }
  resize() {
    const w = Math.max(2, window.innerWidth), h = Math.max(2, window.innerHeight), r = this.r; r.setPixelRatio(Math.min(window.devicePixelRatio || 1, this.Q.dpr) * this.scale); r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); r.getDrawingBufferSize(U.uRes.value); this.post.setup(U.uRes.value.x, U.uRes.value.y, this.Q);
    this.refl?.setSize(Math.max(4, U.uRes.value.x * this.Q.refl | 0), Math.max(4, U.uRes.value.y * this.Q.refl | 0)); this.fresh = 2;
  }
  /** Mirror the scene in the road plane (with the world bend flipped so curved roads still line up). */
  reflect(polish) {
    if (!this.refl || (U.uWet.value < .12 && !polish)) { U.uReflOn.value = 0; return; }
    const c = this.cam; this.mc = this.mc || new THREE.PerspectiveCamera(); const m = this.mc; m.fov = c.fov; m.projectionMatrix.copy(c.projectionMatrix); m.isMirror = true; m.projectionMatrixInverse.copy(c.projectionMatrixInverse); c.updateMatrixWorld();
    m.matrixAutoUpdate = false; const F = new THREE.Matrix4().makeScale(1, -1, 1); m.matrixWorld.copy(F).multiply(c.matrixWorld); m.matrixWorldInverse.copy(m.matrixWorld).invert(); m.matrixWorldAutoUpdate = false;
    U.uFlip.value = -1; U.uReflOn.value = 0; const hid = this.noReflect.filter((o) => o.visible); hid.forEach((o) => (o.visible = false)); const r = this.r, au = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false;
    r.setRenderTarget(this.refl); this.winding(true); r.autoClear = true; r.render(this.scene, m); this.winding(false); r.setRenderTarget(null); r.shadowMap.autoUpdate = au; U.uFlip.value = 1; hid.forEach((o) => (o.visible = true)); U.uReflOn.value = 1;
  }
  winding(inv) {   // mirrored view flips triangle winding; swap it at the GL level
    if (!this._ff) { const gl = this.r.getContext(), o = gl.frontFace.bind(gl); let v = false, last = gl.CCW; const set = (m) => { last = m; o(v ? (m === gl.CW ? gl.CCW : gl.CW) : m); }; gl.frontFace = set; this._ff = (i) => { v = i; set(last); }; }
    this._ff(inv);
  }
  followSun(p, f) {   // keep the shadow box ahead of the player, snapped to texels
    const t = this.sun.target.position.set(p.x + f.x * 16, 0, p.z + f.y * 16), s = 86 / this.Q.shadow * 4; t.x = Math.round(t.x / s) * s; t.z = Math.round(t.z / s) * s; this.sun.position.copy(t).addScaledVector(this.dir, 85); this.sun.target.updateMatrixWorld();
  }
  render(dt, opt = {}) {
    U.uTime.value += dt; if (this.t < 1) { this.t = Math.min(1, this.t + dt / 1.6); this.applyMood(this.t); }
    const c = this.cur, F = this.post.u, fx = this.fx, st = opt.studio; this.r.info.reset();
    F.uExp.value = st ? 1.05 : c.exp; F.uSat.value = st ? 1.08 : c.sat; F.uTint.value.copy(st ? C('#fff') : c.tint); F.uBlur.value = fx.blur; F.uCA.value = fx.ca; F.uHurt.value = fx.hurt; F.uFade.value = fx.fade; F.uBoost.value = fx.boost; F.uRainL.value = st || opt.photo ? 0 : c.rain * (this.Q.parts > .4 ? 1 : 0);
    if (!st && this.dir) { const v = this._v || (this._v = new THREE.Vector3()); v.copy(this.cam.position).addScaledVector(this.dir, 200).project(this.cam); const on = v.z < 1 && Math.abs(v.x) < 1.5 && Math.abs(v.y) < 1.6; F.uSunS.value.set(v.x * .5 + .5, v.y * .5 + .5, 0); F.uSunC.value.copy(c.sun); F.uRay.value = on && this.Q.rays ? c.ray * (1 - Math.max(0, Math.max(Math.abs(v.x), Math.abs(v.y)) - .9) / .7) : 0; } else F.uRay.value = 0;
    F.uBloom.value = st ? .22 : (c.bloom + fx.glow) * (.55 + .4 * c.night * c.night); this.post.down.uniforms.th.value = st ? .9 : .95;
    if (!st) this.reflect(opt.polish); this.fc = (this.fc || 0) + 1; const sm = this.r.shadowMap; sm.autoUpdate = st || this.fresh > 0 || this.fc % this.Q.skip === 0; if (this.fresh > 0) this.fresh--; this.post.render(st ? opt.studio.scene : this.scene, st ? opt.studio.cam : this.cam); sm.autoUpdate = true;
  }
}
export { C, BEND };
