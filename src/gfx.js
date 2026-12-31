import * as THREE from 'three';
import { Post } from './post.js';
import { U, BEND, CUT, M } from './materials.js';
import { ENV_KEYS } from './daynight.js';
import { FullScreenQuad } from 'three/examples/jsm/postprocessing/Pass.js';

const C = (h) => new THREE.Color(h);
// lod = how far full-detail models reach; bdiv/bmips = glow resolution; shadowSkip = redraw shadows every n frames
export const QUALITY = {
  ultra: { soft: 2, det: 1, ao: 1, rfar: 140, dpr: 2, shadow: 4096, msaa: 4, refl: .75, view: 1, parts: 1, rays: 24, bdiv: 2, bmips: 7, lod: 1.6, lamps: 1, skip: 1, mp: 9 },
  high: { soft: 1, det: 1, ao: 1, rfar: 95, dpr: 1.5, shadow: 2048, msaa: 2, refl: .45, view: 1, parts: .7, rays: 16, bdiv: 2, bmips: 6, lod: 1, lamps: 1, skip: 1, mp: 3.4 },
  // High for modest chips: same models, light and range; only reflections and shadows are trimmed
  highlite: { soft: 1, det: 1, ao: .5, rfar: 55, dpr: 1.5, shadow: 1536, msaa: 0, refl: .25, view: 1, parts: .6, rays: 12, bdiv: 4, bmips: 5, lod: .85, lamps: 0, skip: 1, mp: 2.4 },
  medium: { soft: 0, det: 0, ao: .5, rfar: 45, dpr: 1.25, shadow: 1024, msaa: 0, refl: .22, view: .85, parts: .5, rays: 10, bdiv: 4, bmips: 5, lod: .7, lamps: 0, skip: 1, mp: 1.8 },
  low: { rfar: 1, dpr: 1, shadow: 1024, msaa: 0, refl: 0, view: .68, parts: .3, rays: 0, bdiv: 4, bmips: 4, lod: .42, lamps: 0, skip: 2, mp: 1.2 },
};
export const TIERS = ['low', 'medium', 'high', 'ultra'];

const SKY_FS = /* glsl */`
varying vec3 vD; uniform vec3 top, mid, hor, gnd, sun, cloudC, cloudD; uniform vec3 uSunDir; uniform float cloud, star, uTime, flash; uniform sampler2D uNoise; uniform float envPass, moon, disc, uDet;
float h(vec3 p){ p = fract(p * .3183099 + .1); p *= 17.; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float LD;   // Windows drivers do every read inside an "if" for every pixel when it has to work out its own sharpness, so the sharpness is worked out once, here, and handed over
vec4 N(vec2 q, float k){ return textureLod(uNoise, q, max(LD + k, 0.)); }
float n1C(vec2 p){ return N(p * .02, -5.6).r * .35; }
void main(){
  vec3 d = normalize(vD); float y = d.y; vec2 p = d.xz / (max(y, .015) + .16); LD = log2(max(length(dFdx(p)), length(dFdy(p))) * 256. + 1e-6); vec3 c = mix(hor, mid, smoothstep(0., .22, y)); c = mix(c, top, smoothstep(.12, .72, y));
  float sd = max(dot(d, uSunDir), 0.); float day = 1. - moon; c += sun * (pow(sd, 5.) * .16 + pow(sd, 48.) * .4) * day;
  if (star > .01 && y > 0.) { vec3 q = d * 190.; vec3 i = floor(q); float r = h(i); float s = step(.9955, r) * smoothstep(.5, .1, length(fract(q) - .5)); c += s * star * (.6 + .6 * sin(uTime * 3. + r * 900.)) * smoothstep(.02, .3, y) * 1.6; }
  float dk = smoothstep(.99945, .9997, sd) * disc; if (moon > .5) { dk = smoothstep(.9991, .9994, sd) * disc; float cr = textureLod(uNoise, d.xy * 9., 1.).r; c += dk * vec3(1.6, 1.65, 1.9) * (.7 + .5 * cr) + pow(sd, 260.) * vec3(.3, .36, .6) * disc; } else c += dk * sun * 9. * (1. - cloud * .9) * (1. - envPass);
  float lowS = smoothstep(.42, .08, uSunDir.y) * day * (1. - cloud * .55);   // a low sun: a wide glow along the horizon, and a rose band on the far side
  if (lowS > .01 && y > -.05) { float az = dot(normalize(d.xz + 1e-4), normalize(uSunDir.xz + 1e-4)); c += sun * lowS * (pow(max(az, 0.), 3.) * exp(-max(y, 0.) * 7.) * .2 + pow(max(az, 0.), 12.) * exp(-abs(y - .1) * 9.) * .16); c = mix(c, c * vec3(1.12, .93, 1.05) + vec3(.03, .0, .02), lowS * smoothstep(0., -.7, az) * exp(-pow((y - .13) * 9., 2.)) * .8); }
  if (y > .015) { vec2 w = vec2(uTime * .0035, uTime * .0016);
    float ci = N(vec2(p.x + p.y * .4, p.y - p.x * .2) * vec2(.018, .055) + w * .6 + .3, -4.4).g * .62 + N(vec2(p.x + p.y * .4, p.y) * vec2(.05, .11) - w * .5 + n1C(p), -3.3).g * .38; c = mix(c, mix(cloudC, sun, .12 * day) * (.92 + .25 * day), smoothstep(.46, .8, ci) * smoothstep(.1, .45, y) * .42 * (1. - cloud * .8) * (1. - star * .7));   // thin ice clouds, high up
    #define CL(q) ((N((q) * .12 + w, -3.06).r * .58 + N((q) * .29 + w * 1.7, -1.79).r * .27 + N((q) * .37 - w, -1.43).g * .15 - .5) * 2.5 + .5)
    float far = smoothstep(.02, .3, y), dt = N(p * .33 + w * 2., -1.6).g, n = CL(p), a0 = .66 - cloud * .46, a1 = a0 + .2 + .14 * cloud; n -= (1. - smoothstep(a0, a0 + .34, n)) * (dt - .35) * .42 * far; float k = smoothstep(a0, a1, n);
    if (k > .001) { vec2 st = uSunDir.xz / max(uSunDir.y + .35, .35) * .3; float od = 0.; if (uDet > .5) { for (int i = 1; i < 4; i++) od += max(0., CL(p + st * float(i) * .5) - a0) * (1.2 - float(i) * .2); } else od = max(0., CL(p + st) - a0) * 2.2;
      float thick = smoothstep(a0, a0 + .5, n), lit = clamp(exp(-od * 1.5) * (1. - .3 * thick) * 1.12 + (dt - .5) * .28 * far, 0., 1.); vec3 cc = mix(cloudD, cloudC, lit) * (1. + .1 * lit * day); cc += sun * day * (pow(sd, 8.) * .5 * lit + pow(sd, 20.) * (1. - thick) * 1.1) + sun * lowS * lit * .16 + moon * pow(sd, 14.) * (1. - thick) * vec3(.22, .27, .42) + flash * vec3(.8, .9, 1.2) * n; c = mix(c, cc, k * smoothstep(.015, .16, y) * .94); } }
  c = mix(c, gnd, smoothstep(.0, -.08, y)); c += flash * .25; gl_FragColor = vec4(c, 1.); }`;

const FLOOD = new THREE.Color('#f2f6ff'); const COLD = new THREE.Color('#dcebea'), STONE = new THREE.Color('#5a6360'), MURK = new THREE.Color('#0d1614');
export class Gfx {
  constructor(canvas) {
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: false });
    this.cutter = r.getContext().getExtension('WEBGL_clip_cull_distance'); this.cut = CUT; CUT.on = !!this.cutter; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.toneMapping = THREE.NoToneMapping; r.info.autoReset = false;
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(64, 1, .1, 900);
    this.sun = new THREE.DirectionalLight('#fff', 3); this.sun.castShadow = true; const sc = this.sun.shadow.camera; sc.near = 1; sc.far = 190; sc.left = -34; sc.right = 34; sc.top = 52; sc.bottom = -30; this.sun.shadow.bias = -.0004; this.sun.shadow.normalBias = .035;
    this.hemi = new THREE.HemisphereLight('#fff', '#888', .6); this.scene.add(this.sun, this.sun.target, this.hemi);
    this.lamps = [0, 1].map(() => { const p = new THREE.PointLight('#ffc37a', 0, 15, 1.6); this.scene.add(p); return p; });
    this.head = new THREE.SpotLight('#ffe2b0', 0, 30, .55, .6, 1.4); this.scene.add(this.head, this.head.target);
    this.su = { top: { value: C('#fff') }, mid: { value: C('#fff') }, hor: { value: C('#fff') }, gnd: { value: C('#fff') }, sun: { value: C('#fff') }, cloudC: { value: C('#fff') }, cloudD: { value: C('#fff') }, uSunDir: { value: new THREE.Vector3(0, 1, 0) }, cloud: { value: 0 }, star: { value: 0 }, uTime: U.uTime, flash: U.uFlash, uNoise: U.uNoise, envPass: { value: 0 }, moon: { value: 0 }, disc: { value: 1 }, uDet: U.uDet };
    const sm = new THREE.ShaderMaterial({ uniforms: this.su, side: THREE.BackSide, depthWrite: false, depthTest: true, vertexShader: 'varying vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * mat4(mat3(modelViewMatrix)) * vec4(position, 1.); gl_Position = p.xyww; }', fragmentShader: SKY_FS });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(100, 32, 20), sm); this.sky.renderOrder = 40; this.sky.frustumCulled = false; this.scene.add(this.sky);
    this.moodEnv = {}; this.cur = {}; this.from = null; this.t = 1; this.noReflect = []; this.fx = { blur: 0, ca: 0, hurt: 0, glow: 0, fade: 0, boost: 0, dof: 0, foc: 5, mb: 0 };
    this.buildPost(); this.studio = null;
  }
  buildEnvs() {   // prefilter one environment per mood
    const pm = new THREE.PMREMGenerator(this.r); const s = new THREE.Scene(); const m = new THREE.Mesh(this.sky.geometry, this.sky.material); s.add(m); this.su.envPass.value = 1;
    for (const k in ENV_KEYS) { this.applySky(ENV_KEYS[k], new THREE.Vector3(.35, .5, -.8).normalize(), k === 'night' || k.endsWith('N')); this.moodEnv[k] = pm.fromScene(s, .02, .1, 200).texture; }
    this.envMix = pm.fromScene(s, .02, .1, 200);   // same layout: a cube whose mips hold rougher and rougher reflections
    this.mixQ = new THREE.Mesh(new THREE.BoxGeometry(5, 5, 5), new THREE.ShaderMaterial({ side: THREE.BackSide, blending: THREE.NoBlending, depthTest: false, depthWrite: false, uniforms: { a: { value: null }, b: { value: null }, c: { value: null }, d: { value: null }, w: { value: new THREE.Vector4() }, lod: { value: 0 } }, vertexShader: THREE.ShaderChunk.cube_vert, fragmentShader: 'varying vec3 vWorldDirection; uniform samplerCube a, b, c, d; uniform vec4 w; uniform float lod; void main(){ vec3 u = vWorldDirection; gl_FragColor = vec4(textureLod(a, u, lod).rgb * w.x + textureLod(b, u, lod).rgb * w.y + textureLod(c, u, lod).rgb * w.z + textureLod(d, u, lod).rgb * w.w, 1.); }' })); this.mixQ.frustumCulled = false; this.mixC = new THREE.CubeCamera(1, 10, this.envMix);
    this.su.envPass.value = 0; const st = new THREE.Scene(); st.background = C('#0b0a14');
    const panel = (w, h, x, y, z, c, i) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: C(c).multiplyScalar(i), side: 2 })); q.position.set(x, y, z); q.lookAt(0, 0, 0); st.add(q); };
    panel(6, 4, -5, 4, 5, '#ffe6c4', 7); panel(3, 7, 7, 2, 1, '#ff4fa0', 5); panel(3, 7, -7, 1, -3, '#32d6ff', 5); panel(8, 3, 0, 8, 0, '#ffffff', 3); panel(9, 3, 0, 3, -8, '#8a5cff', 3.5);
    this.studioEnv = pm.fromScene(st, .03).texture; pm.dispose();
  }
  applySky(m, dir, moon) { const s = this.su; for (const k of ['top', 'mid', 'hor', 'gnd', 'sun', 'cloudC', 'cloudD']) s[k].value.copy(m[k]); s.cloud.value = m.cloud; s.star.value = m.star; s.uSunDir.value.copy(dir); s.moon.value = moon ? 1 : 0; s.disc.value = m.disc ?? 1; }
  /** Take the current time of day and weather, and light the world with it. */
  applyDay(dn, dt = 0, force = false) {
    const c = this.cur = dn.cur; this.dir = dn.dir; this.applySky(c, dn.dir, dn.moon); this.ld = this.ld || new THREE.Vector3(); this.ld.copy(dn.dir); this.ld.y = Math.max(this.ld.y, .26); this.ld.normalize();
    U.uFogCol.value.copy(c.fog); U.uFogSun.value.copy(c.fogS); U.uFog.value.set(c.fd * (1 + (1 - (this.Q?.view ?? 1)) * 1.3), c.fm, c.fh, 16); U.uNight.value = c.night; U.uWet.value = c.wet; U.uRain.value = c.rain; U.uWind.value = c.wind; U.uHaze.value = Math.min(1, Math.max(0, (c.fd - .0045) * 60)) * .55 + c.rain * .5; U.uSunDir.value.copy(dn.dir); { const cl = 1 - Math.min(1, dn.w.cloudy + dn.w.rainy * 1.2); U.uCloud.value = (this.Q?.parts ?? 1) > .4 ? cl * (1 - Math.min(1, c.night * 2.5)) * (.5 - .22 * dn.w.sunny) : 0; } U.uSunCol.value.copy(c.sun).multiplyScalar(c.sunI * .3);
    const dp = this.deep || 0;
    this.sun.color.copy(c.sun); this.sun.intensity = c.sunI; this.hemi.color.copy(c.hemi); this.hemi.groundColor.copy(c.hemiG); this.hemi.intensity = c.hemiI * (this.inner || 1); this.scene.environmentIntensity = c.env;
    if (dp > 0) {   // under the ground: no sun, no rain, the same white lamps day and night
      const mix = (a, b) => a + (b - a) * dp; this.sun.intensity *= 1 - dp; U.uSunCol.value.multiplyScalar(1 - dp); this.hemi.color.lerp(COLD, dp); this.hemi.groundColor.lerp(STONE, dp); this.hemi.intensity = mix(this.hemi.intensity, 1.5); this.scene.environmentIntensity = mix(c.env, .32); U.uNight.value = mix(c.night, 1); U.uRain.value *= 1 - dp; U.uWet.value *= 1 - dp; U.uCloud.value *= 1 - dp; U.uFogCol.value.lerp(MURK, dp); U.uFogSun.value.lerp(MURK, dp); U.uFog.value.x = mix(U.uFog.value.x, .0065); U.uFog.value.y = mix(U.uFog.value.y, .97);
    }
    const fl = this.flood || 0; if (fl > 0) { const mix = (a, b) => a + (b - a) * fl; this.sun.color.lerp(FLOOD, fl); this.sun.intensity = mix(this.sun.intensity, 2.3); this.hemi.color.lerp(FLOOD, fl * .8); this.hemi.intensity = mix(this.hemi.intensity, 1.05); this.scene.environmentIntensity = mix(this.scene.environmentIntensity, .5); }   // a night match under the lights
    this.scene.environment = this.envMix.texture; const n = this.envMix.texture.mipmaps.length; if (force) { this.mixW(dn); for (let l = 0; l < n; l++) this.mixLod(l); this.envL = 0; } else if (dt > 0 && (this.envF = (this.envF || 0) + 1) % 3 === 0) { if (!this.envL) this.mixW(dn); this.mixLod(this.envL); this.envL = (this.envL + 1) % n; }   // one mip every third frame: no visible cost, no visible step
  }
  mixW(dn) { const E = dn.envW, u = this.mixQ.material.uniforms, n0 = this.moodEnv[E[0][0]]; ['a', 'b', 'c', 'd'].forEach((k, i) => (u[k].value = E[i] ? this.moodEnv[E[i][0]] : n0)); u.w.value.set(E[0]?.[1] || 0, E[1]?.[1] || 0, E[2]?.[1] || 0, E[3]?.[1] || 0); }
  mixLod(l) { const t = this.envMix, z = t.width >> l, r = this.r, sh = r.shadowMap.enabled; this.mixQ.material.uniforms.lod.value = l; this.mixC.activeMipmapLevel = l; t.viewport.set(0, 0, z, z); r.shadowMap.enabled = false; this.mixC.update(r, this.mixQ); r.shadowMap.enabled = sh; t.viewport.set(0, 0, t.width, t.height);
  }
  buildPost() { this.post = new Post(this.r); this.scale = 1; }
  setQuality(q) {
    this.q = q; const Q = this.Q = QUALITY[q], s = this.sun.shadow; if (s.mapSize.x !== Q.shadow) { s.mapSize.set(Q.shadow, Q.shadow); s.map?.dispose(); s.map = null; } this.lit(false); U.uSoft.value = Q.soft || 0; U.uDet.value = Q.det || 0;
    this.refl?.dispose(); this.refl = Q.refl ? this.post.target(4, 4, 0, true) : null; this.reflS?.dispose(); this.reflS = Q.refl ? this.post.target(4, 4) : null; U.uRefl.value = this.refl?.texture || null; U.uReflS.value = this.reflS?.texture || null; this.resize();
  }
  /** Street-lamp lights exist only after dark; in daylight they would cost time on every pixel for nothing. */
  lit(on) { on = !!(on && this.Q.lamps); if (this.lon === on) return; this.lon = on; this.lamps.forEach((l) => (l.visible = on)); this.head.visible = on; }
  setScale(k) { this.scale = k; this.resize(); }
  resize() {
    const w = Math.max(2, window.innerWidth), h = Math.max(2, window.innerHeight), r = this.r, Q = this.Q; const out = Math.min(window.devicePixelRatio || 1, 2), W = Math.round(w * out), H = Math.round(h * out); r.setPixelRatio(out); r.setSize(w, h, false); this.cam.aspect = w / h; this.cam.updateProjectionMatrix();
    let k = Math.min(1, Q.dpr / out) * this.scale; k = Math.min(k, Math.sqrt(Q.mp * 1e6 / (W * H))); const a = Math.max(2, Math.round(W * k)), b = Math.max(2, Math.round(H * k)); this.rs = k; U.uRes.value.set(a, b); this.post.setup(a, b, Q, W, H); this.refl?.setSize(Math.max(4, a * Q.refl | 0), Math.max(4, b * Q.refl | 0)); { const s = Math.min(1, 160 / (b * Q.refl)); this.reflS?.setSize(Math.max(4, a * Q.refl * s | 0), Math.max(4, b * Q.refl * s | 0)); } this.fresh = 2;
  }
  /** Mirror the scene in the road plane (with the world bend flipped so curved roads still line up). */
  reflect(polish) {
    if (!this.refl || (U.uWet.value < .12 && !polish)) { U.uReflOn.value = 0; this.mo = 0; return; }
    const c = this.cam; c.updateMatrixWorld(); if (this.Q.refl < .3) {   // the small mirror of modest chips is made anew every second picture while the view is steady: ripples hide the difference
      const e = c.matrixWorld.elements, l = this.mv || (this.mv = [9, 9, 9, 0, 0, 0]), dot = e[8] * l[0] + e[9] * l[1] + e[10] * l[2], far = Math.hypot(e[12] - l[3], e[13] - l[4], e[14] - l[5]); if (this.mo && !this.fresh && dot > .99995 && far < 1) { this.mo = 0; U.uReflOn.value = 1; return; } l[0] = e[8]; l[1] = e[9]; l[2] = e[10]; l[3] = e[12]; l[4] = e[13]; l[5] = e[14]; this.mo = 1; }
    this.mc = this.mc || new THREE.PerspectiveCamera(); const m = this.mc; m.fov = c.fov; m.projectionMatrix.copy(c.projectionMatrix); m.isMirror = true; m.projectionMatrixInverse.copy(c.projectionMatrixInverse); c.updateMatrixWorld();
    m.matrixAutoUpdate = false; const F = new THREE.Matrix4().makeScale(1, -1, 1); m.matrixWorld.copy(F).multiply(c.matrixWorld); m.matrixWorldInverse.copy(m.matrixWorld).invert(); m.matrixWorldAutoUpdate = false;
    U.uFlip.value = -1; U.uReflOn.value = 0; const hid = this.noReflect.filter((o) => o.visible); hid.forEach((o) => (o.visible = false)); const r = this.r, au = r.shadowMap.autoUpdate; r.shadowMap.autoUpdate = false;
    const gl = r.getContext(), K = this.cutter; if (K) gl.enable(K.CLIP_DISTANCE0_WEBGL); else this.under(true); r.setRenderTarget(this.refl); this.winding(true); r.autoClear = true; r.render(this.scene, m); this.winding(false); if (K) gl.disable(K.CLIP_DISTANCE0_WEBGL); else this.under(false); this.post.smear(this.refl, this.reflS); r.setRenderTarget(null); r.shadowMap.autoUpdate = au; U.uFlip.value = 1; hid.forEach((o) => (o.visible = true)); U.uReflOn.value = 1;
  }
  /** For chips that cannot cut at a plane: the street wears materials that leave out whatever lies under the road, for the mirror picture only. */
  under(on) { if (M.low && this.town) for (const k in M.low) this.town[k].material = on ? M.low[k] : M[k]; }
  /** Prepare those materials before the first rain. */
  async readyMirror() { if (!M.low || !this.town || !this.refl) return; const r = this.r; this.under(true); r.setRenderTarget(this.refl); let p; try { p = r.compileAsync(this.scene, this.cam); } finally { r.setRenderTarget(null); this.under(false); } await p; }
  winding(inv) {   // mirrored view flips triangle winding; swap it at the GL level
    if (!this._ff) { const gl = this.r.getContext(), o = gl.frontFace.bind(gl); let v = false, last = gl.CCW; const set = (m) => { last = m; o(v ? (m === gl.CW ? gl.CCW : gl.CW) : m); }; gl.frontFace = set; this._ff = (i) => { v = i; set(last); }; }
    this._ff(inv);
  }
  followSun(p, f) {   // keep the shadow box ahead of the player, snapped to texels
    const t = this.sun.target.position.set(p.x + f.x * 16, 0, p.z + f.y * 16), s = 86 / this.Q.shadow * 4; t.x = Math.round(t.x / s) * s; t.z = Math.round(t.z / s) * s; this.sun.position.copy(t).addScaledVector(this.ld, 85); this.sun.target.updateMatrixWorld();
  }
  /** True drawing time in ms from the graphics chip, where the browser allows it. */
  gpuMs() { const v = this.tq?.ms || 0; if (v) this.tq.ms = 0; return v; }
  /** What one picture costs the graphics chip itself, in ms (0 = this browser will not say). The browser's own share of the work comes on top. */
  async cost(n = 5) {
    const gl = this.r.getContext(), x = gl.getExtension('EXT_disjoint_timer_query_webgl2'), q = []; if (!x) return 0; gl.getParameter(x.GPU_DISJOINT_EXT);
    for (let i = 0; i < n; i++) { const a = gl.createQuery(); gl.beginQuery(x.TIME_ELAPSED_EXT, a); this.fc = i; this.draw(.001, {}); gl.endQuery(x.TIME_ELAPSED_EXT); q.push(a); } gl.flush(); const t = performance.now(), last = q[n - 1];
    while (!gl.getQueryParameter(last, gl.QUERY_RESULT_AVAILABLE)) { if (performance.now() - t > 600) { q.forEach((a) => gl.deleteQuery(a)); return 0; } await new Promise((r) => setTimeout(r, 4)); }
    const bad = gl.getParameter(x.GPU_DISJOINT_EXT), v = q.map((a) => gl.getQueryParameter(a, gl.QUERY_RESULT) / 1e6).sort((a, b) => a - b); q.forEach((a) => gl.deleteQuery(a)); return bad ? 0 : v[n >> 1];
  }
  render(dt, opt = {}) { const T = this.tq || (this.tq = this.timer()); T.begin(); this.draw(dt, opt); T.end(); }
  timer() { const gl = this.r.getContext(), x = gl.getExtension('EXT_disjoint_timer_query_webgl2'), q = []; let on = null, n = 0; const T = { ms: 0, begin() {}, end() {} }; if (!x) return T; T.begin = () => { if (++n % 4 || q.length > 5) return; on = gl.createQuery(); gl.beginQuery(x.TIME_ELAPSED_EXT, on); }; T.end = () => { if (on) { gl.endQuery(x.TIME_ELAPSED_EXT); q.push(on); on = null; } while (q.length && gl.getQueryParameter(q[0], gl.QUERY_RESULT_AVAILABLE)) { const a = q.shift(); if (!gl.getParameter(x.GPU_DISJOINT_EXT)) T.ms = gl.getQueryParameter(a, gl.QUERY_RESULT) / 1e6; gl.deleteQuery(a); } }; return T; }
  draw(dt, opt = {}) {
    U.uTime.value += dt;
    const c = this.cur, F = this.post.u, fx = this.fx, st = opt.studio; this.r.info.reset();
    F.uExp.value = st ? 1.05 : c.exp; F.uSat.value = st ? 1.08 : c.sat; F.uTint.value.copy(st ? C('#fff') : c.tint); { const w = st ? .25 : Math.max(0, Math.min(1, (c.sun.r - c.sun.b) * 1.35)) * (1 - c.wet * .6) + c.night * .45, n = st ? 0 : c.night; F.uShd.value.set(-.030 * w - .008 * n, -.002 * w, .034 * w + .012 * n); F.uHil.value.set(.036 * w, .012 * w, -.034 * w); if (!st && c.shd) { F.uShd.value.x += c.shd[0]; F.uShd.value.y += c.shd[1]; F.uShd.value.z += c.shd[2]; F.uHil.value.x += c.hil[0]; F.uHil.value.y += c.hil[1]; F.uHil.value.z += c.hil[2]; } } F.uBlur.value = fx.blur; this.post.rush = st || opt.photo ? 0 : fx.mb || 0; this.post.dt = dt; this.post.who = fx.who; F.uCA.value = fx.ca + (st ? 0 : fx.ca2 || 0); if (!st) F.uExp.value *= 1 + .1 * (fx.swell || 0); F.uHurt.value = fx.hurt; F.uFade.value = fx.fade; F.uBoost.value = fx.boost; F.uAO.value = st ? .65 : .8 - .2 * c.night; this.dofV = (this.dofV || 0) + ((st ? 0 : opt.photo ? 0 : fx.dof) - (this.dofV || 0)) * Math.min(1, dt * 5); F.uDof.value = this.dofV; F.uFoc.value = fx.foc; fx.wetL = Math.max(0, (fx.wetL || 0) - dt * .4); F.uRainL.value = st || opt.photo ? 0 : Math.max(c.rain * (1 - (fx.roof || 0)), Math.min(1, fx.wetL)) * (this.Q.parts > .4 ? 1 : 0); F.uFlare.value = 0;
    if (!st && this.dir) { const v = this._v || (this._v = new THREE.Vector3()); v.copy(this.cam.position).addScaledVector(this.dir, 200).project(this.cam); const on = v.z < 1 && Math.abs(v.x) < 1.5 && Math.abs(v.y) < 1.6; F.uSunS.value.set(v.x * .5 + .5, v.y * .5 + .5, 0); F.uSunC.value.copy(c.sun); F.uFlare.value = on && !c.moon && this.Q.parts > .4 ? c.disc * (1 - c.wet) * (1 - c.rain) : 0; F.uRay.value = on && this.Q.rays && !c.moon ? c.ray * c.disc * (1 - Math.max(0, Math.max(Math.abs(v.x), Math.abs(v.y)) - .9) / .7) : 0; } else F.uRay.value = 0;
    F.uBloom.value = st ? .22 : (c.bloom + fx.glow) * (.55 + .4 * c.night * c.night); this.post.down.uniforms.th.value = st ? .9 : .95;
    if (!st) this.reflect(opt.polish); this.fc = (this.fc || 0) + 1; const sm = this.r.shadowMap; sm.autoUpdate = st || this.fresh > 0 || this.fc % this.Q.skip === 0; if (this.fresh > 0) this.fresh--; this.post.render(st ? opt.studio.scene : this.scene, st ? opt.studio.cam : this.cam); sm.autoUpdate = true; if (!st) this.after?.();
  }
}
export { C, BEND };
