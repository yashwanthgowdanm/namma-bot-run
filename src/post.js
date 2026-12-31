import * as THREE from 'three';
import { FullScreenQuad } from 'three/examples/jsm/postprocessing/Pass.js';
import { U } from './materials.js';

const VS = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';
/** Compact HDR pipeline: scene target -> pyramid glow -> one grading pass (rays, blur, tone map, FXAA). */
export class Post {
  constructor(r) {
    this.r = r; this.type = this.pickType();
    const one = '#undef texture2D\n#define texture2D(s, u) textureLod(s, u, 0.)\n';   // none of these pictures has smaller copies, and saying so lets the graphics chip skip the reads of blur, rain and lens when they are off
    const mk = (fs, u, o = {}) => new THREE.ShaderMaterial({ uniforms: u, vertexShader: VS, fragmentShader: one + fs, depthTest: false, depthWrite: false, ...o });
    this.down = mk(`varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float first, th;
      vec3 s(vec2 o){ return min(max(texture2D(t, vUv + o * px).rgb, vec3(0.)), vec3(30.)); }
      void main(){ vec3 c = s(vec2(0.)) * .25 + (s(vec2(-1., -1.)) + s(vec2(1., -1.)) + s(vec2(-1., 1.)) + s(vec2(1., 1.))) * .125 + (s(vec2(-2., 0.)) + s(vec2(2., 0.)) + s(vec2(0., -2.)) + s(vec2(0., 2.))) * .0625;
        if (first > .5) { float b = max(c.r, max(c.g, c.b)); float k = clamp(b - th + .25, 0., .5); k = k * k * 2.; c *= max(k, b - th) / max(b, 1e-4); c = min(c, vec3(9.)); } gl_FragColor = vec4(c, 1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, first: { value: 0 }, th: { value: .95 } });
    this.up = mk(`varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform float k; vec3 s(vec2 o){ return texture2D(t, vUv + o * px).rgb; }
      void main(){ vec3 c = s(vec2(0.)) * .25 + (s(vec2(-1., 0.)) + s(vec2(1., 0.)) + s(vec2(0., -1.)) + s(vec2(0., 1.))) * .125 + (s(vec2(-1., -1.)) + s(vec2(1., -1.)) + s(vec2(-1., 1.)) + s(vec2(1., 1.))) * .0625; gl_FragColor = vec4(c * k, 1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, k: { value: .8 } }, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true });
    this.u = { tDiffuse: { value: null }, tBloom: { value: null }, tRay: { value: null }, uBloom: { value: .4 }, uPx: { value: new THREE.Vector2() }, uExp: { value: 1 }, uSat: { value: 1 }, uTint: { value: new THREE.Color('#fff') }, uShd: { value: new THREE.Vector3() }, uHil: { value: new THREE.Vector3() }, uTime: U.uTime, uBlur: { value: 0 }, uCA: { value: 0 }, uHurt: { value: 0 }, uRay: { value: 0 }, uSunS: { value: new THREE.Vector3() }, uSunC: { value: new THREE.Color('#fff') }, tDepth: { value: null }, tAO: { value: null }, uAO: { value: 0 }, uDof: { value: 0 }, uFoc: { value: 5 }, uNF: { value: new THREE.Vector2(.1, 900) }, uFade: { value: 0 }, uBoost: { value: 0 }, uRainL: { value: 0 }, uFlare: { value: 0 }, uAsp: { value: 1 }, uMB: { value: 0 }, uRe: { value: new THREE.Matrix4() }, uWho: { value: [new THREE.Vector4(), new THREE.Vector4()] } };
    this.final = mk(/* glsl */`
      varying vec2 vUv; uniform sampler2D tDiffuse, tBloom, tRay; uniform vec2 uPx; uniform float uBloom, uExp, uSat, uTime, uBlur, uCA, uHurt, uRay, uFade, uBoost, uRainL, uFlare, uAsp; uniform vec3 uTint, uSunS, uSunC, uShd, uHil;
      #ifdef AO
      uniform sampler2D tAO; uniform float uAO;
      #endif
      #ifdef DOF
      uniform highp sampler2D tDepth; uniform float uDof, uFoc; uniform vec2 uNF;
      float zAt(vec2 u){ float d = texture2D(tDepth, u).r; return uNF.x * uNF.y / (uNF.y - d * (uNF.y - uNF.x)); }
      #endif
      #ifdef RUSH
      uniform highp sampler2D tDepth; uniform vec2 uNF; uniform float uMB; uniform mat4 uRe; uniform vec4 uWho[2];
      float still(vec2 u, float z){ float k = 0.; for (int i = 0; i < 2; i++) { vec4 w = uWho[i]; if (w.w > 0.) { vec2 q = (u - w.xy) * vec2(uAsp, .62) / w.w; k = max(k, (1. - smoothstep(.8, 1., length(q))) * (1. - smoothstep(1.3, 2., abs(z - w.z)))); } } return k; }
      float zAt(vec2 u){ float d = textureLod(tDepth, u, 0.).r; return uNF.x * uNF.y / (uNF.y - d * (uNF.y - uNF.x)); }
      #endif
      vec3 aces(vec3 v){ const mat3 a = mat3(.59719, .076, .0284, .35458, .90834, .13383, .04823, .01566, .83777); const mat3 b = mat3(1.60475, -.10208, -.00327, -.53108, 1.10813, -.07276, -.07367, -.00605, 1.07602); v = a * v; v = (v * (v + .0245786) - .000090537) / (v * (.983729 * v + .4329510) + .238081); return clamp(b * v, 0., 1.); }
      vec3 tap(vec2 u){ return min(max(texture2D(tDiffuse, u).rgb, vec3(0.)), vec3(24.)); }
      #ifdef FXAA
      float lu(vec3 c){ float l = dot(c, vec3(.3, .59, .11)); return l / (1. + l); }
      vec3 aa(vec2 u){ vec3 m = tap(u); float M = lu(m), a = lu(tap(u + vec2(-1., -1.) * uPx)), b = lu(tap(u + vec2(1., -1.) * uPx)), c = lu(tap(u + vec2(-1., 1.) * uPx)), d = lu(tap(u + vec2(1., 1.) * uPx)); float mn = min(M, min(min(a, b), min(c, d))), mx = max(M, max(max(a, b), max(c, d))); if (mx - mn < max(.018, mx * .11)) return m;
        vec2 q = vec2(-((a + b) - (c + d)), (a + c) - (b + d)); float rd = max((a + b + c + d) * .03, .008); q = clamp(q / (min(abs(q.x), abs(q.y)) + rd), -7., 7.) * uPx; vec3 A = .5 * (tap(u + q * -.1667) + tap(u + q * .1667)); vec3 B = A * .5 + .25 * (tap(u - q * .5) + tap(u + q * .5)); float l = lu(B); return l < mn || l > mx ? A : B; }
      #else
      #define aa tap
      #endif
      void main(){
        vec2 u = vUv; vec2 c = u - vec2(.5, .46); float jit = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453);
        float dropL = 0.; if (uRainL > .01) { float open = .35 + .65 * smoothstep(.1, .42, length(c * vec2(1., .8)));   // small beads that sit still for a while, each one a tiny lens; fewer in the middle, where the road is
          for (int i = 0; i < 2; i++) { float sz = i < 1 ? 13. : 24.; vec2 g = vec2(uAsp, 1.) * u * sz + float(i) * 3.7, id = floor(g); float r = fract(sin(dot(id, vec2(41.3, 289.1))) * 43758.5), r2 = fract(r * 57.3), t = fract(uTime * .11 + r * 5.); if (r2 < (i < 1 ? .13 : .2) * uRainL * open) { vec2 o = fract(g) - .5 - (vec2(r, fract(r * 13.)) - .5) * .4; o.x *= 1. + .25 * sin(o.y * 9. + r * 20.); float R = (.13 + .17 * fract(r * 91.)) * smoothstep(0., .06, t) * smoothstep(1., .8, t), l = length(o) / max(R, .001), k = smoothstep(1., .82, l); u += -o / sz * 2.6 * k; dropL += k * (smoothstep(.45, .1, length(o / max(R, .001) - vec2(-.35, .42))) * .5 - .16 * smoothstep(.55, 1., l)); } } }
        if (uRainL > .01) { for (int i = 0; i < 2; i++) { vec2 g = vec2(uAsp, 1.) * u * (5. + float(i) * 4.); vec2 id = floor(g); float r = fract(sin(dot(id + float(i) * 5., vec2(12.98, 78.23))) * 43758.5); if (r > .8) { float t = fract(uTime * .22 + r * 7.); vec2 o = fract(g) - vec2(.25 + .5 * fract(r * 31.), .8 - t * .55); o.y *= .8; u -= o * smoothstep(.075, .03, length(o)) * smoothstep(1., .5, t) * 1.1 * uRainL; } } }
        vec3 col; float e = smoothstep(.12, .75, length(c));
        if (e > .001 && (uBlur > .003 || uCA > .0005)) { vec3 a = vec3(0.); for (int i = 0; i < 7; i++) { float t = (float(i) + jit) / 7.; vec2 s = u - c * t * uBlur * e; vec2 q = c * uCA * e; a += vec3(tap(s - q).r, tap(s).g, tap(s + q).b); } col = a / 7.; } else col = aa(u);
        #ifdef RUSH
        { float d = textureLod(tDepth, u, 0.).r, z = zAt(u), kp = still(u, z); vec4 q = uRe * vec4(vec3(u, d) * 2. - 1., 1.); vec2 mv = (u - (q.xy / q.w * .5 + .5)) * uMB; float l = length(mv * vec2(uAsp, 1.)); mv *= min(1., .05 / max(l, 1e-5)); if (kp < .99 && l > .0012 && q.w > 0.) {   // everything that rushes past is drawn out along its way; the runner and Dabba stay sharp, and lend nothing to what is behind them
          vec3 a = col; float w = 1.; for (int i = 0; i < 9; i++) { vec2 s = u + mv * ((float(i) + jit) / 9. - .5) * (1. - kp); if (s.x < 0. || s.x > 1. || s.y < 0. || s.y > 1.) continue; float k = 1. - still(s, zAt(s)); a += tap(s) * k; w += k; } col = a / w; } }
        #endif
        #ifdef DOF
        float z0 = zAt(u); {   // a longer lens: whatever is away from the runner melts softly, and never bleeds over them
          float cc = clamp((1. - uFoc / z0) * uDof, -.5, 1.), R = abs(cc); if (R > .03) { vec3 a = col; float w = 1.; float an = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) * .5; for (int i = 0; i < 48; i++) { float r = sqrt((float(i) + .5) / 48.); an += 2.39996; vec2 q = u + vec2(cos(an) / uAsp, sin(an)) * r * R * .0125; float zs = zAt(q), cs = clamp((1. - uFoc / zs) * uDof, -.5, 1.); float k = zs > z0 - .4 ? smoothstep(0., .1, abs(cs) - r * R * .5 + .05) : smoothstep(0., .2, abs(cs)); vec3 t = tap(q); a += t * k * (1. + dot(t, vec3(.12))); w += k * (1. + dot(t, vec3(.12))); } col = a / w; } }
        #endif
        #ifdef AO
        { vec2 az = texture2D(tAO, u).rg; float ao = az.r; float lm = dot(col, vec3(.3, .59, .11)); col *= mix(1., mix(ao, 1., smoothstep(.9, 3.2, lm) * .75), uAO * smoothstep(.94, .31, az.g)); }
        #endif
        col += texture2D(tBloom, u).rgb * uBloom;
        #if RAYS > 0
        if (uRay > .01) col += texture2D(tRay, u).rgb * uSunC * uRay * 1.5;
        #endif
        col += dropL * (.12 + .5 * dot(col, vec3(.33)));
        if (uFlare > .01) {   // the low sun touches the lens: a faint streak and a few soft discs on the line through the middle, only while the sun itself can be seen
          vec2 sp = uSunS.xy; vec3 sb = texture2D(tBloom, clamp(sp, .02, .98)).rgb; float vis = smoothstep(.5, 2.4, max(sb.r, max(sb.g, sb.b))) * smoothstep(1.12, .96, max(abs(sp.x - .5), abs(sp.y - .5)) * 2.) * uFlare * 1.9; if (vis > .01) { vec2 ax = vec2(.5) - sp, as = vec2(uAsp, 1.), q = (u - sp) * as; vec3 f = vec3(1., .72, .42) * exp(-abs(q.y) * 70.) * exp(-abs(q.x) * 3.2) * .3; f += vec3(1., .8, .55) * smoothstep(.034, 0., abs(length(q) - .23)) * .035;
            for (int i = 0; i < 5; i++) { float k = i < 1 ? .55 : i < 2 ? .9 : i < 3 ? 1.28 : i < 4 ? 1.62 : 2.05, R = i < 1 ? .035 : i < 2 ? .02 : i < 3 ? .06 : i < 4 ? .028 : .1; float d = length((u - sp - ax * k) * as) / R; vec3 tc = i < 1 ? vec3(1., .6, .25) : i < 2 ? vec3(.5, 1., .7) : i < 3 ? vec3(.35, .75, 1.) : i < 4 ? vec3(1., .5, .4) : vec3(.55, .6, 1.); f += tc * smoothstep(1., .8, d) * (.35 + .65 * d * d) * (i > 3 ? .03 : .06); } col += f * uSunC * vis; } }
        col *= uExp * uTint; float l = dot(col, vec3(.2126, .7152, .0722)); col = mix(vec3(l), col, uSat); col = aces(col * 1.32); col = pow(col, vec3(1. / 2.2)); col = mix(col, col * col * (3. - 2. * col), .22); { float lm = dot(col, vec3(.3, .59, .11)); col = clamp(col + uShd * (1. - smoothstep(.0, .55, lm)) * smoothstep(0., .12, lm) + uHil * smoothstep(.45, .95, lm), 0., 1.); }
        col *= mix(.62, 1., smoothstep(1.05, .35, length(c * vec2(1.05, 1.1)))); col = mix(col, col * vec3(1.05, .35, .3), uHurt * smoothstep(.2, .85, length(c)));
        col += uBoost * vec3(1., .62, .2) * smoothstep(.3, .9, length(c)) * .32; col += (jit - .5) * .012; col = mix(col, vec3(.02, .012, .03), uFade); gl_FragColor = vec4(col, 1.); }`, this.u);
    // contact shade: how much of the sky each point can see, worked out from depth at half size and smoothed without crossing edges
    // P always reads the middle of a pixel: this picture is half the size, so its points fall exactly between two rows, and chips that round some up and some down drew dark stripes across the road
    this.ao = mk(`varying vec2 vUv; uniform highp sampler2D t; uniform vec2 px, nf; uniform vec4 pr; uniform float rad;
      float lz(vec2 u){ float d = texture2D(t, u).r; return nf.x * nf.y / (nf.y - d * (nf.y - nf.x)); } vec3 P(vec2 u){ u = (floor(u / px + .25) + .5) * px; float z = lz(u); return vec3((u * 2. - 1. + pr.zw) * pr.xy * z, -z); }
      void main(){ vec3 p = P(vUv); if (-p.z > float(FAR_)) { gl_FragColor = vec4(1.); return; } vec3 a = P(vUv + vec2(px.x, 0.)) - p, b = p - P(vUv - vec2(px.x, 0.)), c = P(vUv + vec2(0., px.y)) - p, d = p - P(vUv - vec2(0., px.y)); vec3 n = normalize(cross(abs(a.z) < abs(b.z) ? a : b, abs(c.z) < abs(d.z) ? c : d));
        float R = rad * (1. + -p.z * .035), sc = R / (-p.z * pr.y) * .5, o = 0.; ivec2 q = ivec2(gl_FragCoord.xy) & 3; float an = float((q.x ^ q.y) * 4 + q.x) * .3927 + float(q.y) * 1.7; sc = min(sc, .22); for (int i = 0; i < SAMP; i++) { float k = (float(i) + .5) / float(SAMP); an += 2.39996; vec3 v = P(vUv + vec2(cos(an) * pr.y / pr.x, sin(an)) * sc * k) - p; float vv = dot(v, v), vn = dot(v, n) - .012 * -p.z * .25 - .01; float f = max(R * R - vv, 0.); o += f * f * f * max(vn / (vv + .012), 0.); }
        float A = max(0., 1. - o * 5.2 / (pow(R, 6.) * float(SAMP)) * R * .62); gl_FragColor = vec4(A, clamp(-p.z / 80., 0., 1.), 0., 1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, nf: this.u.uNF, pr: { value: new THREE.Vector4() }, rad: { value: .85 } }, { defines: { SAMP: 14, FAR_: 80 } });
    this.aoB = mk('varying vec2 vUv; uniform sampler2D t; uniform vec2 px; void main(){ vec2 c = texture2D(t, vUv).rg; float a = 0., w = 0.; for (int x = -2; x < 2; x++) for (int y = -2; y < 2; y++) { vec2 s = texture2D(t, vUv + (vec2(float(x), float(y)) + .5) * px).rg; float k = exp(-abs(s.g - c.g) * 260. / (c.g * 6. + .2)) + .001; a += s.r * k; w += k; } gl_FragColor = vec4(a / w, c.g, 0., 1.); }', { t: { value: null }, px: { value: new THREE.Vector2() } });
    // sun rays: drawn small and soft, then stretched; same look at a tenth of the cost
    this.ray = mk('varying vec2 vUv; uniform sampler2D t; uniform vec3 uSunS; void main(){ float jit = fract(sin(dot(gl_FragCoord.xy, vec2(12.9898, 78.233))) * 43758.5453); vec2 dl = (uSunS.xy - vUv) / float(RAYS) * .85, p = vUv + dl * jit; float dc = 1.; vec3 a = vec3(0.); for (int i = 0; i < RAYS; i++) { vec3 s = texture2D(t, clamp(p, .002, .998)).rgb; a += s * dc / (1. + s); dc *= RDECAY; p += dl; } gl_FragColor = vec4(a / float(RAYS), 1.); }', { t: { value: null }, uSunS: this.u.uSunS }, { defines: { RAYS: 16, RDECAY: '.93' } });
    this.soft = mk('varying vec2 vUv; uniform sampler2D t; uniform vec2 px; void main(){ gl_FragColor = vec4((texture2D(t, vUv + px * vec2(-.75, -.75)).rgb + texture2D(t, vUv + px * vec2(.75, -.75)).rgb + texture2D(t, vUv + px * vec2(-.75, .75)).rgb + texture2D(t, vUv + px * vec2(.75, .75)).rgb) * .25, 1.); }', { t: { value: null }, px: { value: new THREE.Vector2() } });
    // wet asphalt is rough: what it shows is drawn out from top to bottom, on a small copy of the mirror picture
    this.wet = mk('varying vec2 vUv; uniform sampler2D t; void main(){ vec3 c = vec3(0.); float w = 0.; for (int i = -6; i < 7; i++) { float f = float(i), k = exp(-f * f * .085); c += min(textureLod(t, clamp(vUv + vec2(.0011 * float((i + 6) % 3 - 1), f * .0062), .002, .998), 0.).rgb, vec3(4.)) * k; w += k; } gl_FragColor = vec4(c / w, 1.); }', { t: { value: null } });
    // when the scene is drawn smaller than the screen: edge-true enlargement plus contrast-aware sharpening
    this.big = mk(`varying vec2 vUv; uniform sampler2D t; uniform vec2 res; uniform float k;
      void main(){ vec2 p = vUv * res, c = floor(p - .5) + .5, f = p - c, w0 = f * (-.5 + f * (1. - .5 * f)), w1 = 1. + f * f * (-2.5 + 1.5 * f), w2 = f * (.5 + f * (2. - 1.5 * f)), w3 = f * f * (-.5 + .5 * f), w12 = w1 + w2; vec2 a = (c - 1.) / res, d = (c + 2.) / res, m = (c + w2 / w12) / res;
        vec3 s0 = texture2D(t, vec2(m.x, a.y)).rgb, s1 = texture2D(t, vec2(a.x, m.y)).rgb, s2 = texture2D(t, m).rgb, s3 = texture2D(t, vec2(d.x, m.y)).rgb, s4 = texture2D(t, vec2(m.x, d.y)).rgb;
        float a0 = w12.x * w0.y, a1 = w0.x * w12.y, a2 = w12.x * w12.y, a3 = w3.x * w12.y, a4 = w12.x * w3.y; vec3 o = (s0 * a0 + s1 * a1 + s2 * a2 + s3 * a3 + s4 * a4) / (a0 + a1 + a2 + a3 + a4);
        vec3 mn = min(s2, min(min(s0, s1), min(s3, s4))), mx = max(s2, max(max(s0, s1), max(s3, s4))); vec3 av = (s0 + s1 + s3 + s4) * .25; float am = sqrt(clamp(min(mn.g, 1. - mx.g) / max(mx.g, .001), 0., 1.)); o += (o - av) * am * k; gl_FragColor = vec4(clamp(o, mn, mx), 1.); }`, { t: { value: null }, res: { value: new THREE.Vector2() }, k: { value: .55 } });
    this.finalD = this.final.clone(); this.finalD.uniforms = this.u; this.finalM = this.final.clone(); this.finalM.uniforms = this.u; this.VP = new THREE.Matrix4(); this.pVP = new THREE.Matrix4(); this.iVP = new THREE.Matrix4(); this.rush = 0; this.fs = new FullScreenQuad(this.final); this.mips = [];
  }
  /** 11-11-10 float halves the memory traffic of half float; fall back if the driver refuses it. */
  pickType() { const gl = this.r.getContext(); try { if (!gl.getExtension('EXT_color_buffer_float')) return THREE.HalfFloatType; const t = gl.createTexture(), f = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R11F_G11F_B10F, 4, 4, 0, gl.RGB, gl.UNSIGNED_INT_10F_11F_11F_REV, null); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); const ok = gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE; gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.deleteTexture(t); gl.deleteFramebuffer(f); this.r.resetState(); return ok ? THREE.UnsignedInt101111Type : THREE.HalfFloatType; } catch { return THREE.HalfFloatType; } }
  target(w, h, samples = 0, depth = false) { const packed = this.type === THREE.UnsignedInt101111Type; return new THREE.WebGLRenderTarget(w, h, { type: this.type, format: packed ? THREE.RGBFormat : THREE.RGBAFormat, samples, depthBuffer: depth, stencilBuffer: false, generateMipmaps: false }); }
  small(w, h) { return new THREE.WebGLRenderTarget(w, h, { depthBuffer: false, stencilBuffer: false, generateMipmaps: false }); }
  setup(w, h, Q, W = w, H = h) {
    this.main?.dispose(); this.ldr?.dispose(); this.rayA?.dispose(); this.rayB?.dispose(); this.up2 = W > w + 1; this.ldr = this.up2 ? new THREE.WebGLRenderTarget(w, h, { depthBuffer: false, stencilBuffer: false, generateMipmaps: false }) : null; this.big.uniforms.res.value.set(w, h); const rw = Math.max(2, Math.ceil(w / 5)), rh = Math.max(2, Math.ceil(h / 5)); this.rayA = Q.rays ? this.target(rw, rh) : null; this.rayB = Q.rays ? this.target(rw, rh) : null; this.mips.forEach((m) => m.dispose()); this.main?.depthTexture?.dispose(); this.main = this.target(w, h, Q.msaa, true); this.aoA?.dispose(); this.aoC?.dispose(); this.aoA = this.aoC = null; if (Q.ao) { this.main.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); const ak = Q.ao < 1 ? 3 : 2; this.aoA = this.small(Math.ceil(w / ak), Math.ceil(h / ak)); this.aoC = this.small(Math.ceil(w / ak), Math.ceil(h / ak)); const sn = Q.ao < 1 ? 7 : 14; if (this.ao.defines.SAMP !== sn) { this.ao.defines.SAMP = sn; this.ao.needsUpdate = true; } } this.u.tDepth.value = this.main.depthTexture || null; this.mips = []; let a = Math.max(2, Math.ceil(w / Q.bdiv)), b = Math.max(2, Math.ceil(h / Q.bdiv)); for (let i = 0; i < Q.bmips && a > 3 && b > 3; i++) { this.mips.push(this.target(a, b)); a = Math.ceil(a / 2); b = Math.ceil(b / 2); }
    this.lens = Q.ao >= 1; const d = { RAYS: Q.rays ? 1 : 0 }; if (Q.msaa < 4) d.FXAA = 1; if (Q.ao) d.AO = 1; const key = JSON.stringify(d); if (key !== this.dk) { this.dk = key; this.final.defines = d; this.finalD.defines = { ...d, DOF: 1 }; this.finalD.needsUpdate = true; this.finalM.defines = { ...d, RUSH: 1 }; this.finalM.needsUpdate = true; this.final.needsUpdate = true; } this.u.uPx.value.set(1 / w, 1 / h); this.u.uAsp.value = w / h; this.px = Q.bdiv;
  }
  smear(from, to) { this.wet.uniforms.t.value = from.texture; this.pass(this.wet, to); }
  pass(mat, target, clear) { this.fs.material = mat; this.r.setRenderTarget(target); if (clear) this.r.clear(true, false, false); this.fs.render(this.r); }
  render(scene, cam) {
    const r = this.r, au = r.autoClear; r.setRenderTarget(this.main); r.autoClear = true; r.render(scene, cam); r.autoClear = false; let src = this.main; const D = this.down.uniforms, P = this.up.uniforms;
    for (let i = 0; i < this.mips.length; i++) { D.t.value = src.texture; D.px.value.set((i ? 1 : this.px * .5) / src.width, (i ? 1 : this.px * .5) / src.height); D.first.value = i ? 0 : 1; this.pass(this.down, this.mips[i]); src = this.mips[i]; }
    for (let i = this.mips.length - 1; i > 0; i--) { P.t.value = this.mips[i].texture; P.px.value.set(1 / this.mips[i].width, 1 / this.mips[i].height); this.pass(this.up, this.mips[i - 1]); }
    if (this.aoA) { const u = this.ao.uniforms, e = cam.projectionMatrix.elements; this.u.uNF.value.set(cam.near, cam.far); u.t.value = this.main.depthTexture; u.px.value.set(1 / this.main.width, 1 / this.main.height); u.pr.value.set(1 / e[0], 1 / e[5], e[8], e[9]); this.pass(this.ao, this.aoA); this.aoB.uniforms.t.value = this.aoA.texture; this.aoB.uniforms.px.value.set(1 / this.aoA.width, 1 / this.aoA.height); this.pass(this.aoB, this.aoC); this.u.tAO.value = this.aoC.texture; }
    this.u.tDiffuse.value = this.main.texture; this.u.tBloom.value = this.mips[0]?.texture || null;
    if (this.rayA && this.u.uRay.value > .01) { this.ray.uniforms.t.value = (this.mips[1] || this.mips[0]).texture; this.pass(this.ray, this.rayA); this.soft.uniforms.t.value = this.rayA.texture; this.soft.uniforms.px.value.set(1 / this.rayA.width, 1 / this.rayA.height); this.pass(this.soft, this.rayB); this.u.tRay.value = this.rayB.texture; }
    this.VP.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); const mb = this.rush > .01 && !!this.aoA && this.seen && this.dt > 0; if (mb) { this.u.uRe.value.multiplyMatrices(this.pVP, this.iVP.copy(this.VP).invert()); this.u.uMB.value = this.rush * Math.min(1.6, .0125 / this.dt); (this.who || []).forEach((w, i) => { if (i < 2) this.u.uWho.value[i].copy(w); }); } this.pVP.copy(this.VP); this.seen = true;
    const F = this.u.uDof.value > .01 && this.lens ? this.finalD : mb ? this.finalM : this.final;   // the lens blur is a separate shader, so runs never pay for it
    if (this.up2) { this.pass(F, this.ldr); this.big.uniforms.t.value = this.ldr.texture; this.pass(this.big, null); } else this.pass(F, null); r.autoClear = au;
  }
}
