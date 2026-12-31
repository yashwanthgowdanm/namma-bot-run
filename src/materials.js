import * as THREE from 'three';

/* Same picture, less work. Windows drivers cannot skip a texture read inside an "if" when the read has to work out its own sharpness: they do it for every pixel.
   So reads that are only sometimes needed say their sharpness themselves, and the five shadow samples share one turn of the dial instead of five. */
{ const C = THREE.ShaderChunk, k = 'shadowmap_pars_fragment', m = C[k].match(/shadow = \(\s*texture\( shadowMap, vec3\( shadowCoord\.xy \+ vogelDiskSample\( 0, 5, phi \)[\s\S]*?\) \* 0\.2;/);
  // written out look by look: a loop over a list of places makes small graphics chips slow in every shader that holds it, even when it never runs
  const f5 = (v) => v.toFixed(5), tap = (e, z = 'shadowCoord.z') => `textureLod(shadowMap, vec3(${e}, ${z}), 0.)`, near4 = (z) => [0, 1, 2, 3].map((i) => { const a = i * 1.5708 + .6, k = .09 + .08 * (i & 1); return tap(`shadowCoord.xy + rt * vec2(${f5(Math.cos(a) * k)}, ${f5(Math.sin(a) * k)}) * M1`, z); }).join(' + '), disc = (n) => Array.from({ length: n }, (_, i) => { const r = Math.sqrt((i + .5) / n), a = i * 2.39996323; return tap(`shadowCoord.xy + rt * vec2(${f5(r * Math.cos(a))}, ${f5(r * Math.sin(a))}) * rr`); }).join(' + ');
  // a shadow is sharp where the thing that throws it is near, and soft where it is far: three quick looks tell how far, then the edge is spread that much
  if (m) C[k] = C[k].replace('float interleavedGradientNoise( vec2 position ) {', 'uniform float uSoft;\n\t\tfloat interleavedGradientNoise( vec2 position ) {').replace(m[0], `float cp = cos(phi), sp = sin(phi); mat2 rt = mat2(cp, sp, -sp, cp);
				if (uSoft > .5) { const vec2 M1 = vec2(.0147, .0122); float w = ${tap('shadowCoord.xy')} + ${near4('shadowCoord.z')};
					if (w > 4.99) shadow = 1.; else if (w < .01) shadow = 0.; else {   // only the edge of a shadow needs the closer look
					float n1 = ${near4('shadowCoord.z - .0066')}, n2 = ${near4('shadowCoord.z - .029')}; vec2 rr = max(mix(.026, mix(.075, .19, 1. - n2 * .25), 1. - n1 * .25) * M1, radius);
					if (uSoft > 1.5) shadow = (${disc(16)}) / 16.; else shadow = (${disc(9)}) / 9.; } }
				else shadow = (${[0, 1, 2, 3, 4].map((i) => { const r = Math.sqrt((i + .5) / 5), a = i * 2.399963229728653; return `textureLod(shadowMap, vec3(shadowCoord.xy + rt * vec2(${(r * Math.cos(a)).toFixed(7)}, ${(r * Math.sin(a)).toFixed(7)}) * radius, shadowCoord.z), 0.)`; }).join(' + ')}) * 0.2;`); else console.warn('shadow samples: library changed'); }

/* Sums whose answer is already known are left out; the picture stays the same to the last digit: light that does not reach a point, and the shine of metal on things that are not metal. */
{ const C = THREE.ShaderChunk, k = 'lights_physical_pars_fragment', cut = (a, b) => { if (C[k].includes(a)) C[k] = C[k].replace(a, b); else console.warn('light sums: library changed'); };
  cut('vec3 irradiance = dotNL * directLight.color;', `vec3 irradiance = dotNL * directLight.color;
#if !defined( USE_CLEARCOAT ) && !defined( USE_SHEEN )
	if ( irradiance.x + irradiance.y + irradiance.z <= 0. ) return;
#endif`);
  cut('computeMultiscattering( material.dfg, material.diffuseColor, material.specularF90, singleScatteringMetallic, multiScatteringMetallic );', `#ifndef DULL
computeMultiscattering( material.dfg, material.diffuseColor, material.specularF90, singleScatteringMetallic, multiScatteringMetallic );
#endif`);
  cut('vec3 singleScattering = mix( singleScatteringDielectric, singleScatteringMetallic, material.metalness );', `#ifdef DULL
	vec3 singleScattering = singleScatteringDielectric, multiScattering = multiScatteringDielectric;
#else
	vec3 singleScattering = mix( singleScatteringDielectric, singleScatteringMetallic, material.metalness );`);
  cut('vec3 multiScattering = mix( multiScatteringDielectric, multiScatteringMetallic, material.metalness );', `vec3 multiScattering = mix( multiScatteringDielectric, multiScatteringMetallic, material.metalness );
#endif`); }

// Uniforms shared by every material in the world.
export const U = {
  uTime: { value: 0 }, uBend: { value: new THREE.Vector2(0, 0.0011) }, uFlip: { value: 1 },
  uOrigin: { value: new THREE.Vector2() }, uFwd: { value: new THREE.Vector2(0, -1) },
  uNight: { value: 0 }, uWet: { value: 0 }, uRain: { value: 0 }, uWind: { value: 0.5 },
  uFogCol: { value: new THREE.Color(0.7, 0.75, 0.8) }, uFogSun: { value: new THREE.Color(1, 0.8, 0.5) },
  uFog: { value: new THREE.Vector4(0.004, 1.0, 0.03, 20) }, // density, max, height falloff, start
  uSunDir: { value: new THREE.Vector3(0.3, 0.5, -1) }, uSunCol: { value: new THREE.Color(1, 1, 1) },
  uRefl: { value: null }, uReflS: { value: null }, uReflOn: { value: 0 }, uRes: { value: new THREE.Vector2(1, 1) }, uNoise: { value: null }, uFlash: { value: 0 }, uNeon: { value: 1 }, uFut: { value: 1 }, uGrid: { value: 1 }, uHead: { value: 0 }, uLamp: { value: 0 }, uCloud: { value: 0 }, uSoft: { value: 0 }, uRun: { value: .12 }, uDust: { value: new THREE.Vector4(.3, .24, .17, .5) }, uTown: { value: 1 }, uMoss: { value: 0 }, uDet: { value: 0 }, uHaze: { value: 0 },   // how soft shadows may be, whether close things show their finer surface, how much hangs in the air
  uSurf: { value: null }, uPro: { value: Array.from({ length: 28 }, () => new THREE.Vector3()) }, uRo: { value: new THREE.Vector2() }, uRf: { value: new THREE.Vector2(0, -1) },   // the lie of the land ahead (src/terrain.js), the runner's place on the centre line, and the way the street runs
  // street power, and the runner's headlight
};

export const BEND = /* glsl */`
uniform vec2 uBend; uniform float uFlip; uniform vec2 uOrigin; uniform vec2 uFwd; uniform vec3 uPro[28]; uniform vec2 uRo; uniform vec2 uRf;
vec3 land(float d){ float t = clamp(d / 9. + 3., 0., 26.999); int i = int(t); float f = t - float(i); vec3 a = uPro[max(i - 1, 0)], b = uPro[i], c = uPro[i + 1], e = uPro[min(i + 2, 27)]; return b + .5 * f * (c - a + f * (2. * a - 5. * b + 4. * c - e + f * (3. * (b - c) + e - a))); }
vec3 bendWorld(vec3 p){
  vec2 rq = p.xz - uRo, rr = vec2(-uRf.y, uRf.x); vec3 L = land(dot(rq, uRf)); p.y += (L.y - L.z * smoothstep(4.35, 4.75, abs(dot(rq, rr)))) * uFlip; p.xz += rr * L.x;
  float d = dot(p.xz - uOrigin, uFwd); float a = max(0., d - 6.); float s = a * a;
  p.y -= uBend.y * s * uFlip; p.xz += vec2(-uFwd.y, uFwd.x) * uBend.x * s; return p; }
`;
/** The sixteen surfaces painted by blender/surfaces.py: how many metres one picture covers, how rough it is, how deep its bumps are, and its second colour (mortar, moss, rust) with how strongly that shows. */
export const SURF = [['plaster', 4, .9, .5, '#8f8878', .42], ['brick', 2.4, .9, 1, '#b9b0a2', .85], ['ashlar', 3.2, .85, 1.1, '#6f6a5c', .6], ['rubble', 3, .92, 1.6, '#a39c8e', .85], ['concrete', 4, .88, .6, '#6d6a62', .5], ['planks', 2, .72, .7, '#2a1c12', .7], ['tiles', 2.4, .82, 1.6, '#4d4a34', .6], ['shutter', 1.6, .5, 1.1, '#7a4a2c', .7],
  ['rock', 7, .93, 2.2, '#5f6350', .5], ['bark', 1.6, .95, 1.8, '#6f7a55', .6], ['frieze', 3.2, .86, 1.9, '#4a4236', .5], ['tilefloor', 2.4, .3, .35, '#8a8377', .7], ['panel', 3, .35, .4, '#6d7076', .4], ['laterite', 2.4, .95, 1.3, '#7d5a48', .6], ['straw', 1.6, .95, 1.1, '#7a6a3e', .4], ['turf', 5, .97, 1.5, '#8a7a4a', .5]];
const vec = (c) => { const q = new THREE.Color(c); return `vec3(${q.r.toFixed(4)}, ${q.g.toFixed(4)}, ${q.b.toFixed(4)})`; }, tab = (n, k) => `const float ${n}[16] = float[16](${SURF.map((s) => s[k].toFixed(3)).join(', ')});`;
export const FOG = /* glsl */`
uniform vec3 uFogCol; uniform vec3 uFogSun; uniform vec4 uFog; uniform vec3 uSunDir;
vec3 applyFog(vec3 c, vec3 wp){
  vec3 v = wp - cameraPosition; float d = length(v); vec3 r = v / max(d, .001);
  float h = exp(-max(wp.y, 0.) * uFog.z);
  float f = min(uFog.y, 1. - exp(-pow(max(0., d - uFog.w) * uFog.x, 1.35) * (.35 + .65 * h)));
  float s = max(dot(r, uSunDir), 0.); s *= s; s *= s * s;
  return mix(c, mix(uFogCol, uFogSun, s * .85), f); }
`;
const HASH = /* glsl */`
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
`;

export function noiseTexture() {
  // tileable multi-octave value noise: R broad, G mid, B fine, A cells
  const N = 256, data = new Uint8Array(N * N * 4);
  const rnd = (s) => { let a = s; return () => ((a = (a * 16807) % 2147483647) / 2147483647); };
  const layer = (freq, seed) => { const r = rnd(seed), g = new Float32Array(freq * freq).map(() => r());
    return (x, y) => { const u = x / N * freq, v = y / N * freq, i = Math.floor(u), j = Math.floor(v); let a = u - i, b = v - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b);
      const q = (m, n) => g[((n + freq) % freq) * freq + (m + freq) % freq]; return (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b; }; };
  const L = [4, 8, 16, 32, 64, 128, 256].map((f, i) => layer(f, 11 + i * 97));
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const o = (y * N + x) * 4;
    data[o] = 255 * (L[0](x, y) * .5 + L[1](x, y) * .28 + L[2](x, y) * .15 + L[3](x, y) * .07);
    data[o + 1] = 255 * (L[2](x, y) * .45 + L[3](x, y) * .3 + L[4](x, y) * .25); data[o + 2] = 255 * (L[5](x, y) * .5 + L[6](x, y) * .5); data[o + 3] = 255 * L[6](x, y); }
  const t = new THREE.DataTexture(data, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.needsUpdate = true; return t;
}

/** People on foot: legs swing from the hip and bend at the knee, arms swing against them. The stride comes in an unused corner of the matrix. */
const WALK = `
        #ifdef USE_BATCHING
          float fl = batchingMatrix[0][3]; if (fl > .0005) { float rn = step(.039, fl); fl -= rn * .04; float pn = step(.0205, fl); fl -= pn * .02; float lg = step(.0105, fl), ph = (fl - .001 - lg * .01) * 1000., y = transformed.y, sd = clamp(transformed.x / .07, -1., 1.), sw = sin(ph) * sd;
            if (y < .9) { float q = .9 - y, a = sw * mix(mix(.46, .15, lg), mix(.92, .4, lg), rn); transformed.z += q * sin(a); transformed.y += q * (1. - cos(a)); float kn = max(0., cos(ph) * sd) * max(0., .52 - y) * (1. - lg * .6); transformed.z -= kn * mix(.55, 1.25, rn); transformed.y += kn * mix(.28, .75, rn); }
            else if (y < 1.34) { float w = smoothstep(.17, .215, abs(transformed.x)); if (pn > .5) { float r_ = (1.32 - y), a_ = 2.75 + .3 * sin(ph * 2. + sd); transformed.y = mix(y, 1.36 - r_ * cos(a_), w); transformed.z += r_ * sin(a_) * w; transformed.x += sd * .1 * w * r_; } else transformed.z += (1.32 - y) * sin(-sw * mix(mix(.5, .3, lg), 1.15, rn)) * w; }
            if (rn > .5) { transformed.z += max(0., transformed.y - .8) * .2; transformed.y += abs(cos(ph)) * .05; }
            transformed.y += abs(cos(ph)) * .022; }
        #endif`;
/** Whether the graphics chip can cut at a plane by itself (set in gfx.js before the first material is made). */
export const CUT = { on: false };
/** Patch a standard/physical material with curved world, packed attributes, AO, wetness and fog. */
export function patch(mat, kind, opt = {}) { if (CUT.on) mat.extensions = { clipCullDistance: true };
  mat.vertexColors = opt.vc !== false;
  mat.customProgramCacheKey = () => 'nbr-' + kind + (opt.spin ? 's' : '') + (opt.vc === false ? 'n' : '') + (opt.world === false ? 'w' : '') + (opt.weave ? 'v' : '') + (opt.cut ? 'c' : '') + (opt.silk ? 'k' : '') + (opt.thin ? 't' : '') + (opt.trim ? 'g' : '') + (opt.peek ? 'p' : '');
  mat.onBeforeCompile = (s) => {
    for (const k in U) s.uniforms[k] = U[k]; if (opt.weave) { s.uniforms.uC2 = { value: new THREE.Color(opt.weave[0]) }; s.uniforms.uC3 = { value: new THREE.Color(opt.weave[1]) }; }
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      ${BEND} uniform float uTime, uWind, uFut; varying vec3 vWP; varying vec2 vPk; varying float vSeed; varying vec3 vWN; varying vec3 vBP; varying vec3 vOP;`)
      .replace('#include <beginnormal_vertex>', `#include <beginnormal_vertex>
        ${opt.spin ? `float sa = uTime * 3.2 + instanceMatrix[3].z * .35 + instanceMatrix[3].x * .35; mat2 sm = mat2(cos(sa), -sin(sa), sin(sa), cos(sa)); objectNormal.xz = sm * objectNormal.xz;` : ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        vPk = uv; vOP = position; ${opt.spin ? 'transformed.xz = sm * transformed.xz; transformed.y += sin(uTime * 2.6 + instanceMatrix[3].z * .6) * .07;' : ''}
        ${kind === 'uber' && !opt.spin ? WALK : ''}`)
      .replace('#include <project_vertex>', `
        vec4 mvPosition = vec4(transformed, 1.); vSeed = 0.;
        #ifdef USE_BATCHING
          mvPosition = batchingMatrix * mvPosition; mvPosition.w = 1.; vSeed = fract(dot(floor(batchingMatrix[3].xz), vec2(.1371, .7133)));
        #endif${opt.peek ? '\n vSeed = fract(dot(floor(modelMatrix[3].xz), vec2(.1371, .7133)));' : ''}
        #ifdef USE_INSTANCING
          mvPosition = instanceMatrix * mvPosition;
        #endif
        mvPosition = modelMatrix * mvPosition; vWP = mvPosition.xyz;
        ${kind === 'uber' ? 'if (uFut < .5 && uv.y > 2. && abs(uv.x - .3) < .06) mvPosition.xyz = vec3(0., -999., 0.);' : ''}
        ${kind === 'leaf' ? `float gust = sin(uTime * 1.3 + vWP.x * .16 + vWP.z * .13) * .6 + sin(uTime * 2.9 + vWP.x * .5 + uv.y * 6.28) * .4;
          mvPosition.xyz += vec3(gust, sin(uTime * 4.1 + uv.y * 20. + vWP.z) * .35, gust * .6) * (uv.x > 31. ? uv.x - 32. : uv.x > 15. ? uv.x - 16. : uv.x > 7. ? uv.x - 8. : uv.x) * uWind * .2;` : ''}
        mvPosition.xyz = bendWorld(mvPosition.xyz); vBP = mvPosition.xyz;
        vWN = normalize((vec4(transformedNormal, 0.) * viewMatrix).xyz);
        mvPosition = viewMatrix * mvPosition; gl_Position = projectionMatrix * mvPosition;`);
    let f = s.fragmentShader.replace('#include <common>', `#include <common>
      ${opt.weave ? 'uniform vec3 uC2, uC3;' : ''}
      ${FOG}${HASH} uniform float uTime, uNight, uWet, uRain, uReflOn, uFlash, uFlip, uGrid, uHead, uLamp, uNeon, uFut, uCloud, uDet, uTown, uMoss, uRun; uniform vec4 uDust; uniform vec2 uOrigin, uFwd; uniform vec3 uSunCol; uniform sampler2D uRefl, uReflS, uNoise; uniform vec2 uRes; varying vec3 vWP; varying vec2 vPk; varying float vSeed; varying vec3 vWN; varying vec3 vBP; varying vec3 vOP; float pkAO = 1.; float shOnly = 1.;
      /* a bump from a height, worked out from how it changes between neighbouring points */ vec3 bumpBy(vec3 N, float h, float k){ vec2 g = vec2(dFdx(h), dFdy(h)); vec3 px = dFdx(vBP), py = dFdy(vBP), vx = (viewMatrix * vec4(px, 0.)).xyz, vy = (viewMatrix * vec4(py, 0.)).xyz, R1 = cross(vy, N), R2 = cross(N, vx); float dt = dot(vx, R1); vec3 r = abs(dt) * N - sign(dt) * (g.x * R1 + g.y * R2) * k; float l = dot(r, r); return l > 0. ? r * inversesqrt(l) : N; } vec3 pkRefl = vec3(0.); float cloudSh(vec3 p){ if (uCloud < .01) return 1.; vec2 q = (p.xz - uSunDir.xz / max(uSunDir.y, .25) * p.y) * .0043 + uTime * vec2(.0052, .0031); float n = textureLod(uNoise, q, 0.).r; return 1. - uCloud * (1. - smoothstep(.40, .55, n)); } vec3 neonC(float h){ h = fract(h); return h < .3 ? vec3(1., .56, .1) : h < .55 ? vec3(.86, 1., .9) : h < .75 ? vec3(.52, .28, 1.) : h < .9 ? vec3(1., .16, .28) : vec3(.12, .85, .7); }`);
    if (opt.world !== false) f = f.replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', `getDirectionalLightInfo( directionalLight, directLight );
#ifdef USE_CLEARCOAT
 bool lt_ = true;
#else
 bool lt_ = dot(geometryNormal, directLight.direction) > 0.;
#endif
 if (lt_) directLight.color *= cloudSh(vWP);`).replace('( directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap', '( lt_ && directLight.visible && receiveShadow ) ? getShadow( directionalShadowMap'));   // shadows of drifting clouds
    if (opt.world !== false && (kind === 'leaf' || opt.silk || opt.thin)) {   // sunlight that comes through: leaves and petals glow from behind, and so does the edge of a saree
      const at = 'RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );', p = f.indexOf('vDirectionalShadowCoord[ i ] )'), q = f.indexOf(at, p);
      if (p > 0 && q > 0) f = f.slice(0, q) + (kind === 'leaf' ? `{ vec3 dc = diffuseColor.rgb; float vw = pow(max(dot(-geometryViewDir, directLight.direction), 0.), 4.), bk = max(-dot(geometryNormal, directLight.direction), 0.); reflectedLight.directDiffuse += directLight.color * dc * dc / max(max(dc.r, max(dc.g, dc.b)), .04) * (bk * .2 + vw * .5) * pkAO; }\n` : `{ vec3 dc = diffuseColor.rgb; float vw = pow(max(dot(-geometryViewDir, directLight.direction), 0.), 3.), e = pow(1. - abs(dot(geometryNormal, geometryViewDir)), 1.6); reflectedLight.directDiffuse += directLight.color * dc * dc / max(max(dc.r, max(dc.g, dc.b)), .04) * vw * (.06 + .5 * e) * pkAO; }\n`) + f.slice(q); else console.warn('light through leaves: library changed');
      f = f.replace('bool lt_ = dot(geometryNormal, directLight.direction) > 0.;', 'bool lt_ = true;');
    }
    if (opt.vc !== false) f = f.replace('#include <color_fragment>', 'diffuseColor.rgb *= vColor.rgb; pkAO = vColor.a;');
    const wet = `float up = smoothstep(.35, .9, vWN.y); float wt = uWet * up; diffuseColor.rgb *= 1. - .35 * wt; roughnessFactor = mix(roughnessFactor, .16, wt * .8);`;
    if (kind === 'uber') {
      f = f.replace('#include <roughnessmap_fragment>', `float bld = vPk.y < 1.5 ? floor(vPk.x / 4. + .02) : 0.; float roughnessFactor = clamp(vPk.x - bld * 4., .04, 1.); float grime = texture2D(uNoise, (vWP.xz + vWP.y) * .11).r;
          float uH = 0.; if (vWP.y > .0045 && vWP.y < .0115 && vWN.y > .8 && abs(roughnessFactor - .6) < .015 && vPk.y < .5) { vec2 wq = vWP.xz; vec4 a = textureLod(uNoise, wq * .9, clamp(length(vBP - cameraPosition) * .09, 0., 5.)), b = textureLod(uNoise, wq * .13, 0.); float bare = smoothstep(.5, .62, a.g * .55 + a.b * .25 + b.g * .42 - .08); diffuseColor.rgb = mix(diffuseColor.rgb * (.82 + .16 * a.r), vec3(.12, .122, .13), bare * .78); roughnessFactor = mix(.55, .9, bare); }   // painted lines, rubbed away by tyres
          if (vPk.y > 1.5) roughnessFactor = .4; else { if (uDet > .5) { float dC = length(vBP - cameraPosition), k = smoothstep(34., 12., dC) * smoothstep(.1, .32, roughnessFactor); if (k > .01) { vec3 aw = abs(vWN); vec2 q = aw.y > .6 ? vOP.xz : aw.x > aw.z ? vOP.zy : vOP.xy; vec4 a = textureLod(uNoise, q * .31 + vSeed * 7., 0.), b = textureLod(uNoise, q * vec2(1.7, .9) + a.g * .1, clamp(dC * .16 - 1., 0., 5.)); float wear = smoothstep(.56, .74, a.g + (b.b - .5) * .35), mt = step(.02, vPk.y), low = smoothstep(.85, .05, vWP.y + (a.r - .5) * .5) * step(aw.y, .7); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * .72 + vec3(.05, .042, .032), low * .55 * k); diffuseColor.rgb *= 1. - .1 * wear * k; roughnessFactor = clamp(roughnessFactor + k * (wear * .2 + low * .3 - (1. - wear) * .05 * step(roughnessFactor, .5)), .04, 1.); uH = (a.g * .5 + (b.g - .5) * .12 * step(.4, roughnessFactor) * smoothstep(12., 5., dC)) * k; } } diffuseColor.rgb *= .9 + .2 * grime; roughnessFactor = clamp(roughnessFactor + (grime - .5) * .16, .04, 1.); } ${opt.world === false ? '' : wet}`)
        .replace('#include <normal_fragment_maps>', 'if (uDet > .5 && uH > .001) normal = bumpBy(normal, uH, .007);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vPk.y < 1.5 ? vPk.y : 0.;')
        .replace('#include <emissivemap_fragment>', 'if (vPk.y > 1.5) { float lm_ = .72 + .42 * abs(dot(normalize(vWN), normalize(cameraPosition - vBP))); totalEmissiveRadiance += diffuseColor.rgb * (vPk.y - 2.) * (vPk.x < .2 ? 1. : vPk.x < .5 ? uGrid : uNight * 1.6 * uGrid * lm_); }' + (opt.world === false ? '' : ` if (bld > .5 && uNeon > .01) { float wall = step(abs(vWN.y), .4), sd = floor(vSeed * 997.), nt = .1 + 1.9 * uNight; if (bld < 1.5) { float hh = h21(vec2(sd, 3.)), stp = 3.1 + 2.6 * h21(vec2(sd, 9.)), yy = mod(vWP.y - 2.6, stp), ln = smoothstep(.075, .03, abs(yy - .3)) + .16 * exp(-abs(yy - .3) * 2.6); ln *= .8 * step(.62, hh) * step(2.7, vWP.y) * wall; totalEmissiveRadiance += neonC(hh * 7.3) * ln * uNeon * uGrid * nt; }
          else totalEmissiveRadiance += diffuseColor.rgb * vec3(1.5, .82, .34) * uGrid * uNight * (.95 * exp(-max(vWP.y, 0.) * .13) + .12); }`));
    } else if (kind === 'sign') {
      f = f.replace('#include <roughnessmap_fragment>', 'float roughnessFactor = roughness;').replace('#include <emissivemap_fragment>', 'float sl = .82 + .18 * sin(vBP.y * 90. - uTime * 5.); totalEmissiveRadiance += diffuseColor.rgb * (.06 + uNight * .4 * uGrid) + pow(diffuseColor.rgb, vec3(.8)) * uNeon * sl * uGrid * (.18 + 1.25 * uNight);');
    } else if (kind === 'leaf') {
      // up close every plate of a tree's crown is a spray of small leaves: almond shapes in two layers, each with its own green and a midrib. Far away, where they would only flicker, the plate stays whole
      f = f.replace('diffuseColor.rgb *= vColor.rgb; pkAO = vColor.a;', `diffuseColor.rgb *= vColor.rgb; pkAO = vColor.a;
        #ifndef USE_INSTANCING
        if (vPk.x > 7.) { vec3 px = dFdx(vOP), py = dFdy(vOP), ng = normalize(cross(px, py)); ng *= sign(ng.y + ng.x * .013 + .0007); bool hrt = vPk.x > 31.; float gk = vPk.x > 15. && !hrt ? 1.75 : 1., fw = max(length(px), length(py)) * gk, nr = smoothstep(.05, .024, fw);
          if (nr > .01) { vec3 t = normalize(cross(ng, vec3(.31, .2, .93))), b = cross(ng, t); vec2 q = vec2(dot(vOP, t), dot(vOP, b)) * gk; float cv = 0., sh = 1., ew = fw * 4.;
            for (int i = 0; i < 2; i++) { vec2 u = q * (i < 1 ? 6.4 : 5.3) + (i < 1 ? vec2(0.) : vec2(.47, .23)); u.y += .5 * mod(floor(u.x), 2.); vec2 c = floor(u); float r = h21(c + float(i) * 17. + floor(vPk.y * 64.)), an = (r - .5) * 1.5 + (i < 1 ? .5 : -.7); vec2 l = fract(u) - .5; l = mat2(cos(an), -sin(an), sin(an), cos(an)) * l; float w = .3 * (1. - pow(abs(l.y) * 1.92, 2.)) * (l.y > 0. ? 1. - l.y * .7 : 1.); float a = smoothstep(ew, -ew, abs(l.x) - w); if (a > cv) { cv = a; sh = (.74 + .5 * r) * (1. - .28 * smoothstep(.05 + ew, .0, abs(l.x))) * (i < 1 ? 1. : .84) * (.86 + .28 * step(0., l.x)); } }
            if (hrt) sh = cv < .5 ? .5 : sh * 1.25; else if (cv < .5 * nr) discard; diffuseColor.rgb *= mix(1., sh, nr); } }
        #endif`);
      f = f.replace('#include <normal_fragment_begin>', THREE.ShaderChunk.normal_fragment_begin.replace('gl_FrontFacing ? 1.0 : - 1.0', '1.0'))
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = .62; roughnessFactor = mix(roughnessFactor, .3, uWet);').replace('#include <emissivemap_fragment>', `
          float tl = pow(max(dot(normalize(vBP - cameraPosition), normalize(uSunDir)), 0.), 3.); totalEmissiveRadiance += diffuseColor.rgb * uSunCol * (tl * .2 + .05) * pkAO * pkAO;`);
    } else if (kind === 'window') {   // glass with fake rooms behind it (interior mapping)
      f = f.replace('#include <roughnessmap_fragment>', 'float roughnessFactor = .15;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = 0.;')
        .replace('#include <emissivemap_fragment>', `
          vec3 wn = normalize(vWN); vec3 tx = normalize(cross(vec3(0., 1., 0.), wn)); vec3 vd = normalize(vBP - cameraPosition);
          vec2 cs = vec2(2.3, 2.9); vec2 id = floor(vPk / cs); vec2 q = fract(vPk / cs) * cs; vec3 rd = vec3(dot(vd, tx), vd.y, -dot(vd, wn)); rd.z = max(rd.z, .02);
          vec3 tt = vec3((rd.x > 0. ? cs.x - q.x : -q.x) / (abs(rd.x) < 1e-3 ? 1e-3 : rd.x), (rd.y > 0. ? cs.y - q.y : -q.y) / (abs(rd.y) < 1e-3 ? 1e-3 : rd.y), 2.6 / rd.z);
          float tm = min(tt.x, min(tt.y, tt.z)); vec3 hp = vec3(q, 0.) + rd * tm; float sd = floor(vSeed * 997. + .5); float r1 = h21(id + sd * 3.), r2 = h21(id * 2. + 31. + sd * 7.);
          vec3 wall = r2 < .62 ? mix(vec3(1., .62, .27), vec3(1., .8, .5), r1) : mix(vec3(.55, .78, 1.), vec3(.85, .92, 1.), r1); wall = mix(wall, neonC(r2 * 1.7 + sd * .01) * .9 + .12, uNeon * step(.8, r1)); bool bk = tt.z <= tt.x && tt.z <= tt.y; bool fy = !bk && tt.y < tt.x; float shade = fy ? (rd.y > 0. ? 1.25 : .5) : (bk ? .9 : .7);
          shade *= 1. - .45 * hp.z / 2.6; if (bk) { shade *= mix(1., .45, step(.35, fract(hp.x * 1.1 + r2)) * step(hp.y, .9 + r1)); }
          float cur = step(q.x, .5 * r2) + step(cs.x - .5 * r1, q.x); float lit = step(.42, r1) * (.55 + .45 * r2);
          vec3 room = wall * shade * mix(1., .75, cur); totalEmissiveRadiance += room * (lit * uGrid * uNight * .95 * smoothstep(.3, .8, uNight) + .16 * lit * uGrid * uNight + .055 * (1. - uNight)); diffuseColor.rgb *= .5;
          { float day = 1. - uNight; vec3 rr = reflect(vd, wn); float az = dot(rr, tx), sk = .05 + .2 * h21(vec2(floor(az * 6. + sd * .3), 3.)) , up = clamp(rr.y * 1.5 + .1, 0., 1.), fr = pow(1. - clamp(dot(-vd, wn), 0., 1.), 3.);   /* by day glass shows the sky and the roofs across the street, and pale curtains behind it */
            vec3 sky = mix(uFogCol, uFogCol * vec3(.5, .74, 1.12), up); sky = mix(sky * vec3(.42, .4, .4), sky, smoothstep(sk - .012, sk + .012, rr.y + (r2 - .5) * .05)); totalEmissiveRadiance += (sky * (.17 + .5 * fr) + min(cur, 1.) * mix(vec3(.62, .56, .47), vec3(.5, .56, .6), r2) * .17 * (1. - fr)) * day; }`);
    } else if (kind === 'tex') {   // walls, stone, wood and roofs with a real surface
      f = f.replace('#include <common>', `#include <common>
        precision highp sampler2DArray; uniform sampler2DArray uSurf; ${tab('S_M', 1)} ${tab('S_R', 2)} ${tab('S_H', 3)} ${tab('S_K', 5)} const vec3 S_C[16] = vec3[16](${SURF.map((s) => vec(s[4])).join(', ')}); float txH = 0., txA = 1.;`)
        .replace('#include <roughnessmap_fragment>', `
          float sid = floor(vPk.x / 64. + .5); int si = int(clamp(sid, 0., 15.)); float lit = floor((vPk.y + 512.) / 1024.); vec2 su = vec2(vPk.x - sid * 64., vPk.y - lit * 1024.) / S_M[si]; vec3 tx, dWx = dFdx(vWP), dWy = dFdy(vWP); vec2 dPx = dFdx(vPk), dPy = dFdy(vPk);
          if (si == 8 || si == 15) { vec3 w = pow(abs(normalize(vWN)), vec3(4.)); w /= w.x + w.y + w.z; vec3 q = vWP / S_M[si]; vec3 qx = dWx / S_M[si], qy = dWy / S_M[si]; tx = vec3(0.); if (w.x > .004) tx += textureGrad(uSurf, vec3(q.zy, sid), qx.zy, qy.zy).rgb * w.x; if (w.y > .004) tx += textureGrad(uSurf, vec3(q.xz, sid), qx.xz, qy.xz).rgb * w.y; if (w.z > .004) tx += textureGrad(uSurf, vec3(q.xy, sid), qx.xy, qy.xy).rgb * w.z; } else tx = textureGrad(uSurf, vec3(su, sid), dPx / S_M[si], dPy / S_M[si]).rgb;
          float gr = texture2D(uNoise, (vWP.xz + vWP.y * .7) * .045).r, up0 = abs(vWN.y); vec3 dc = diffuseColor.rgb * (.5 + tx.r); dc = mix(dc, S_C[si] * (.5 + tx.r), clamp(tx.b * S_K[si] * (.25 + .7 * gr), 0., .9)); dc *= (.98 + .22 * gr) * vec3(1.08, 1.04, .97); dc *= mix(1., .82 + .18 * smoothstep(-.1, .5 + gr, vWP.y), step(up0, .5));   // splashes along the foot of a wall
          diffuseColor.rgb = dc; txH = tx.g * S_H[si]; txA = .82 + .18 * smoothstep(.05, .5, tx.g); float roughnessFactor = clamp(S_R[si] + (tx.g - .5) * -.12, .1, 1.); if (uDet > .5) { float sk = textureLod(uNoise, vec2((vWP.x + vWP.z) * .5, vWP.y * .035), clamp(length(vBP - cameraPosition) * .07, 0., 5.)).g; float str = smoothstep(.52, .72, sk) * step(up0, .5) * smoothstep(0., 3., vWP.y); diffuseColor.rgb *= 1. - .16 * str; roughnessFactor = clamp(roughnessFactor - smoothstep(.55, .95, tx.g) * .2 + tx.b * .16 + (gr - .5) * .22 - str * .1, .16, 1.); } ${wet}`)
        .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = 0.;')
        .replace('#include <emissivemap_fragment>', `if (lit > 1.5) totalEmissiveRadiance += diffuseColor.rgb * vec3(1.5, .82, .34) * uGrid * uNight * (.95 * exp(-max(vWP.y, 0.) * .13) + .12);
          else if (lit > .5 && uNeon > .01) { float wall = step(abs(vWN.y), .4), sd = floor(vSeed * 997.), hh = h21(vec2(sd, 3.)), stp = 3.1 + 2.6 * h21(vec2(sd, 9.)), yy = mod(vWP.y - 2.6, stp), ln = smoothstep(.075, .03, abs(yy - .3)) + .16 * exp(-abs(yy - .3) * 2.6); totalEmissiveRadiance += neonC(hh * 7.3) * ln * .8 * step(.62, hh) * step(2.7, vWP.y) * wall * uNeon * uGrid * (.1 + 1.9 * uNight); }`)
        .replace('#include <normal_fragment_maps>', `{ float dF = length(vBP - cameraPosition), amp = smoothstep(70., 6., dF); if (amp > .01) { vec2 g = vec2(dFdx(txH), dFdy(txH)); vec3 px = dFdx(vBP), py = dFdy(vBP), N = normal; vec3 vx = (viewMatrix * vec4(px, 0.)).xyz, vy = (viewMatrix * vec4(py, 0.)).xyz, R1 = cross(vy, N), R2 = cross(N, vx); float dt = dot(vx, R1); normal = normalize(abs(dt) * N - sign(dt) * (g.x * R1 + g.y * R2) * .035 * (1. + .5 * uDet) * amp); } }`)
        .replace('pkAO = vColor.a;', 'pkAO = vColor.a;');
      f = f.replace('#include <aomap_fragment>', 'pkAO *= txA;\n#include <aomap_fragment>');
    } else if (kind === 'road') {
      f = f.replace('#include <roughnessmap_fragment>', `
          float ty = floor(vPk.x + .5); vec2 wp = vWP.xz, wx = dFdx(wp), wy = dFdy(wp); vec4 n1 = texture2D(uNoise, wp * .035), n2 = texture2D(uNoise, wp * .21), n3 = texture2D(uNoise, wp * .9);
          float roughnessFactor = .9, hgt = 0., gloss = 0.; vec3 dc = diffuseColor.rgb; float pud = smoothstep(.5, .62, n1.r + (n2.g - .5) * .16);
          /* a road that has been used: tyres polish and darken their tracks, trenches and holes are filled with newer asphalt, old asphalt cracks, and dust creeps in from the edge */
          float pf = max(length(wx), length(wy)), la = abs(vPk.y), dK = uDust.w * (1. - .75 * uWet); vec2 dl = vec2(dFdx(vPk.y), dFdy(vPk.y)), lg = vec2(dl.x * wy.y - dl.y * wx.y, dl.y * wx.x - dl.x * wy.x); float ln = abs(lg.x) >= abs(lg.y) ? wp.y : wp.x;
          vec4 nk = vec4(.95), nf = nk; if (uDet > .5 && (ty < .5 || ty > 5.5)) { nk = textureGrad(uNoise, (wp + (n2.rg - .5) * .45) * .058, wx * .07, wy * .07); nf = textureGrad(uNoise, wp * .27 + (n3.rg - .5) * .02, wx * .29, wy * .29); }
          if (ty < .5) { dc *= .8 + .32 * n2.r + .2 * (n3.b - .5); dc *= vec3(.98, .9, .8); dc *= 1. + .5 * (n3.a - .5) * smoothstep(.03, .006, pf); dc = mix(dc, dc * 1.9 + .02, smoothstep(.8, .92, n3.a) * .5 * smoothstep(.02, .004, pf)); hgt = n3.b * .4 + n3.a * .3; roughnessFactor = .92 - .08 * n2.g;
            if (la < 4.6) { float q = abs(mod(la + 1.2, 2.4) - 1.2), trk = smoothstep(.42, .1, abs(q - .7)) * (.45 + .8 * n1.g), oil = smoothstep(.34, .0, q) * smoothstep(.42, .62, n1.b * .4 + n2.g * .6); dc *= 1. - .3 * trk - .24 * oil; roughnessFactor -= .12 * trk + .08 * oil; pud += .035 * trk + .05 * smoothstep(3.2, 4.1, la);
              float cl = floor((vPk.y + 1.2) / 2.4), av = ln / 11. + cl * .37, ce = floor(av), h1 = h21(vec2(ce, cl + 5.)), h2 = h21(vec2(ce + 3., cl * 7. + 1.)), h3 = h21(vec2(ce * 5. + 1., cl + 9.)); vec2 pp = vec2((fract(av) - .5) * 11. - (h2 - .5) * 5., mod(vPk.y + 1.2, 2.4) - 1.2 - (h3 - .5) * .5), hs = vec2(.7 + 2.1 * h2, .5 + .45 * h3); float wob = (n2.g - .5) * .16 + (n3.g - .5) * .035, d = max(abs(pp.x) - hs.x, abs(pp.y) - hs.y) + wob + step(h1, .66) * 9.;
              float tv = floor(ln / 63.), tr = h21(vec2(tv, 2.)); d = min(d, abs(fract(ln / 63.) * 63. - 12. - 38. * tr) - .28 - .14 * tr + wob * .7 + step(tr, .35) * 9.);   // a filled trench, right across
              float aa = max(pf, .012), pin = smoothstep(aa, -aa, d), rim = smoothstep(.055 + aa, .02, abs(d)) * min(1., .05 / aa); dc = mix(dc, dc * mix(vec3(.6, .61, .64), vec3(1.22, 1.2, 1.16), step(.86, h1)), pin * .85); dc *= 1. - .45 * rim; roughnessFactor = mix(roughnessFactor, .95, pin * .6) - .3 * rim; hgt += pin * .55;
              if (uDet > .5) { float g0 = .55, wa = max(.009, pf * .6), wide = max(.02, pf * .6), zone = smoothstep(.54, .7, n1.r + (n2.r - .5) * .25) * (1. - pin * .85);
                float c1 = smoothstep(wa * g0 * 2., wa * g0 * .3, abs(nk.g - .5)) * min(1., .009 / wa) * zone, c2 = smoothstep(wa * 2.4 * 2., wa * 2.4 * .3, abs(nf.g - .5)) * min(1., .009 / wa) * smoothstep(.62, .74, n1.r + (n2.g - .5) * .3) * (.15 + .85 * trk) * (1. - pin), tar = smoothstep(wide * .42 * 2., wide * .42 * .8, abs(nk.r - .5)) * min(1., .03 / wide) * smoothstep(.5, .6, n1.g) * (1. - pin * .6);
                dc *= 1. - .62 * max(c1, c2); hgt -= max(c1, c2) * 1.6; dc = mix(dc, vec3(.018, .018, .021), tar * .8); roughnessFactor = mix(roughnessFactor, .6, tar * .8);
                if (uDust.w > 0. && uTown > .5 && la < 3.6) { float mv = floor(ln / 41.), mr = h21(vec2(mv, 17.)), mc = floor(mr * 2.99) - 1.; vec2 mp = vec2(fract(ln / 41.) * 41. - 8. - 24. * mr, vPk.y - mc * 2.4 - .35); float r = length(mp); if (r < .5) { float lid = smoothstep(.33 + aa, .33 - aa, r), fr = smoothstep(.46 + aa, .46 - aa, r) - lid; vec2 mg = abs(fract(mp * 11.) - .5); float st = smoothstep(.2, .32, max(mg.x, mg.y)) * smoothstep(.03, .008, pf); dc = mix(dc, vec3(.17, .165, .155) * (.8 + .4 * n3.b), fr * .8); dc = mix(dc, vec3(.1, .092, .085) * (.7 + .5 * st) * (.8 + .5 * n3.g), lid); roughnessFactor = mix(roughnessFactor, .5, lid); hgt = mix(hgt, st * .7, lid) - smoothstep(.02, .0, abs(r - .33)) * .8; } } }   // a manhole cover
            }
            float ds = smoothstep(2.7, 4.15, min(la, 4.6) + (n2.r - .5) * 2.2 + (n3.g - .5) * .6) * step(la, 5.) * dK; dc = mix(dc, uDust.rgb * (.62 + .5 * n3.b + .25 * (n3.a - .5)), min(ds, .86)); roughnessFactor = mix(roughnessFactor, .97, ds * .8); hgt += ds * n3.a * .7; }
          else if (ty < 1.5) { vec2 p = wp * vec2(4.2, 2.1); p.x += step(1., mod(p.y, 2.)) * .5; vec2 c = floor(p), e = abs(fract(p) - .5); float j = smoothstep(.5, .44, max(e.x, e.y * 1.02)); float r = h21(c); dc *= (.72 + .28 * j) * (.82 + .36 * r); dc = mix(dc, dc * vec3(.8, .92, 1.12), step(.72, r)); hgt = j * .8 + n3.b * .25; roughnessFactor = .84; vec2 lc = fract(p) - .5; float r5 = h21(c + 31.), near = smoothstep(.09, .02, pf); hgt += dot(lc, vec2(r5 - .5, r - .5)) * 1.7 * step(.45, r5) * near; float gone = step(.988, r5) * j; dc = mix(dc, uDust.rgb * (.5 + .4 * n3.b), gone * .9); hgt -= gone * .9; dc *= 1. - .3 * smoothstep(.56, .7, n2.g + (n3.r - .5) * .2) * near; dc = mix(dc, vec3(.09, .13, .05), (1. - j) * smoothstep(.5, .66, n1.g) * uMoss * near); dc = mix(dc, uDust.rgb * (.7 + .4 * n3.b), dK * .5 * smoothstep(.46, .72, n1.r * .5 + n2.r * .5)); }
          else if (ty < 2.5) { vec2 p = wp * vec2(.9, .62); p.x += floor(p.y) * .37; vec2 c = floor(p), e = abs(fract(p) - .5); float j = smoothstep(.5, .485, max(e.x, e.y)); float r = h21(c + 7.); dc *= (.62 + .38 * j) * (.84 + .3 * r + .12 * (n3.b - .5)); hgt = j + n2.g * .3; roughnessFactor = .74 - .15 * r; vec2 lc = fract(p) - .5; float r5 = h21(c + 31.), near = smoothstep(.12, .03, pf), a5 = r5 * 40.; hgt += dot(lc, vec2(r5 - .5, r - .5)) * 1.3 * step(.5, r5) * near; float ck = smoothstep(.016 + pf, .002, abs(dot(lc, vec2(cos(a5), sin(a5))) + (n3.g - .5) * .16 + (r - .5) * .3)) * step(.74, r5) * near; dc *= 1. - .55 * ck; hgt -= ck; dc *= 1. - .26 * smoothstep(.56, .72, n2.g + (n3.r - .5) * .2) * near; dc = mix(dc, vec3(.09, .13, .05), (1. - j) * smoothstep(.48, .64, n1.g) * uMoss * near); dc = mix(dc, uDust.rgb * (.7 + .4 * n3.b), dK * (.42 * smoothstep(.46, .72, n1.r * .5 + n2.r * .5) + .4 * smoothstep(3.1, 4.2, la + (n2.r - .5) * 1.6) * step(la, 4.25))); }
          else if (ty < 3.5) { dc *= .62 + .7 * n2.r + .3 * (n3.g - .5); dc = mix(dc, dc * vec3(1.25, 1.12, .6), smoothstep(.45, .7, n1.g)); hgt = n3.b + n2.g; pud *= .25; roughnessFactor = .95; }
          else if (ty < 4.5) { vec2 e = abs(fract(wp * .8) - .5); float j = smoothstep(.5, .49, max(e.x, e.y)); dc *= .8 + .2 * j; gloss = .55; roughnessFactor = .16; }
          else if (ty < 5.5) { vec2 p = wp * 6.; float r = h21(floor(p * 2.2 + n3.gb * .9)); dc *= .5 + .75 * r; hgt = r * 1.6 + n3.b; roughnessFactor = .95; pud *= .3; }
          else if (ty > 7.5) { dc *= .8 + .3 * n2.r + .16 * (n3.b - .5); hgt = n2.g * 1.4 + n3.b * .5; roughnessFactor = .95; pud *= .15; float wl = smoothstep(-19., -23.5, vPk.y); dc *= 1. - .4 * wl; roughnessFactor = mix(roughnessFactor, .3, wl); }
          else if (ty > 6.5) { vec2 q = wp * .16; float t = uTime; float a = textureGrad(uNoise, q * .5 + vec2(t * .018, t * .011), wx * .08, wy * .08).r, b = textureGrad(uNoise, q * 1.3 - vec2(t * .021, -t * .017), wx * .208, wy * .208).g; hgt = (a + b) * 5.; float sh = -vPk.y - 22.; float wv = sin(sh * .42 + t * 1.1 + a * 5.) * .5 + .5; float fm = smoothstep(.86, .98, wv) * smoothstep(34., 0., sh) + smoothstep(3.4 + sin(t * .8 + wp.y * .05) * 1.6, .4, sh); dc = mix(dc * vec3(1.25, 1.2, 1.05), dc * .5, smoothstep(0., 60., sh)); dc = mix(dc, vec3(.92, .97, 1.), clamp(fm * (.55 + .6 * b), 0., .9)); roughnessFactor = mix(.12, .7, clamp(fm, 0., 1.)); pud = 0.; }
          else { dc *= .8 + .32 * n1.r + .14 * (n2.g - .5); hgt = n3.b * .25; roughnessFactor = .85; float wa = max(.008, pf * .6), c1 = smoothstep(wa * 1.1, wa * .2, abs(nk.g - .5)) * min(1., .008 / wa) * smoothstep(.45, .6, n1.g); dc *= 1. - .5 * c1; hgt -= c1; dc *= 1. - .24 * smoothstep(.56, .72, n2.g); dc = mix(dc, uDust.rgb * (.7 + .4 * n3.b), dK * .5 * smoothstep(.44, .7, n1.r * .5 + n2.r * .5)); }
          float wt = uWet; pud *= smoothstep(.15, .75, wt); dc *= mix(1., .58, wt); dc = mix(dc, dc * .45, pud); roughnessFactor = mix(roughnessFactor, .32, wt * .75); roughnessFactor = mix(roughnessFactor, .05, smoothstep(.55, 1., pud)); diffuseColor.rgb = dc; gloss = max(gloss, max(pud, wt * .32)); gloss = max(gloss, uNeon * uNight * .22 * step(ty, .5));`)
        .replace('#include <emissivemap_fragment>', `float lx = abs(vPk.y); if (uNeon > .01 && ty < 3.) { float e = smoothstep(.07, .03, abs(lx - 3.95)) + .22 * exp(-abs(lx - 3.95) * 3.); totalEmissiveRadiance += mix(vec3(1., .56, .12), vec3(.8, 1., .88), step(0., vPk.y)) * e * uNeon * uGrid * (.12 + .85 * uNight); }
          if (uFut > .5 && vPk.x < .1) { float al = dot(vWP.xz, uFwd), md = min(abs(lx), abs(lx - 2.4)), t = fract((al - uTime * 9.) / 22.); float ch = smoothstep(.05, .02, abs(mod(al + md * 1.1, 1.1) - .3)) * step(md, .42) * smoothstep(0., .02, t) * smoothstep(.17, .13, t); totalEmissiveRadiance += vec3(.3, .95, .8) * ch * uGrid * (.35 + .75 * uNight); }`)
        .replace('#include <normal_fragment_maps>', `
          { float dF = length(vBP - cameraPosition); float amp = ty > 6.5 && ty < 7.5 ? 1. : (1. - smoothstep(0., .45, pud)) * (1. - .55 * wt) * smoothstep(60., 8., dF) * .9; vec2 g = vec2(dFdx(hgt), dFdy(hgt)); vec3 dpx = dFdx(vBP), dpy = dFdy(vBP);
            vec3 N = normalize(vWN); vec3 R1 = cross(dpy, N), R2 = cross(N, dpx); float dt = dot(dpx, R1); vec3 gr = sign(dt) * (g.x * R1 + g.y * R2); vec3 wn = normalize(abs(dt) * N - gr * .012 * amp);
            if (uRain > .01 && dF < 26.) { for (int i = 0; i < 3; i++) { vec2 p = vWP.xz * (1.1 + float(i) * .37) + float(i) * 7.3; vec2 c = floor(p); float r = h21(c + float(i)); float tt = fract(uTime * (1.1 + r * .5) + r * 9.); vec2 o = fract(p) - .5 - (vec2(r, fract(r * 17.)) - .5) * .5; float l = length(o); float w = sin((l - tt * .42) * 46.) * smoothstep(.07, .0, abs(l - tt * .42)) * (1. - tt); wn.xz += normalize(o + 1e-4) * w * .3 * uRain * max(pud, .35); } wn = normalize(wn); }
            normal = normalize((viewMatrix * vec4(wn, 0.)).xyz);
            if (uReflOn > .5 && gloss > .01) { vec2 sc = gl_FragCoord.xy / uRes; vec2 ro = clamp(sc + wn.xz * vec2(.05, .12), .002, .998); vec3 rf = mix(textureLod(uReflS, ro, 0.).rgb, textureLod(uRefl, ro, 0.).rgb, max(smoothstep(.35, .9, pud) * .85, step(3.5, ty))); /* rough wet asphalt smears what it shows; only a puddle is clear */ vec3 vv = normalize(cameraPosition - vBP); float fr = .05 + .95 * pow(1. - max(dot(vv, wn), 0.), 4.); pkRefl = rf * clamp(fr * 1.7, 0., .95) * gloss; } }`);
    } else if (kind === 'char') {
      f = f.replace('#include <roughnessmap_fragment>', `float roughnessFactor = roughness; ${opt.world === false ? '' : 'roughnessFactor = mix(roughnessFactor, .12, uWet * .4);'}`);
      if (opt.world !== false) f = f.replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
        { vec3 rv = normalize(cameraPosition - vBP); float rm = pow(1. - max(dot(rv, normalize(vWN)), 0.), 2.6); totalEmissiveRadiance += diffuseColor.rgb * uNight * uNight * .13 * pkAO + mix(vec3(1., .72, .42), vec3(.45, .7, 1.), uNight) * rm * (.1 + .5 * uNight * uNight) * pkAO${opt.silk || opt.thin ? ' * (diffuseColor.rgb * 1.5 + .05)' : ''}; }`);
      if (opt.silk) f = f.replace('diffuseColor.rgb *= vColor.rgb; pkAO = vColor.a;', `pkAO = vColor.a; vec2 su = vPk; float ed = texture2D(map, su).r; vec3 gold = vec3(.95, .62, .16); ${opt.weave ? 'vec3 wv = texture2D(map, su).rgb; ed = wv.r; vec3 cl = mix(mix(diffuse, uC2, wv.g), uC3, wv.b) * vColor.rgb; { vec2 th = su * vec2(230., 205.); float fw = max(fwidth(th.x), fwidth(th.y)), k = smoothstep(.55, .12, fw); cl *= 1. + k * .16 * (sin(th.x * 6.283) * .6 + sin(th.y * 6.283) * .4); }' : 'vec3 cl = diffuse * vColor.rgb;'} diffuseColor.rgb = mix(cl, gold, ed); float silkG = ed; float clH = 0.; if (uDet > .5) { vec2 tq = su * vec2(230., 205.); float fq = max(fwidth(tq.x), fwidth(tq.y)), kq = smoothstep(.62, .16, fq); clH = ed * .9 + kq * .16 * (sin(tq.x * 6.283) * .5 + sin(tq.y * 6.283) * .5); }`)
        .replace('#include <map_fragment>', '').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = mix(.12, .95, silkG); roughnessFactor = mix(roughnessFactor, .26, silkG); roughnessFactor = clamp(roughnessFactor + uDet * (texture2D(uNoise, vPk * 3.1).b - .5) * .16, .1, 1.);').replace('#include <normal_fragment_maps>', 'if (uDet > .5) { normal = bumpBy(normal, clH, .0016); float rp = textureLod(uNoise, vec2(vOP.x * .5 + vOP.z * .35, vOP.y * .28 - uTime * .34), 0.).r + .35 * sin(vOP.y * 21. - uTime * 9. + vOP.x * 16.) * uRun; normal = bumpBy(normal, rp, .0065 * min(uRun, 1.)); }   // folds that run down the cloth in the wind').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance = totalEmissiveRadiance - emissive * (1. - silkG * uNeon * (.06 + .8 * uNight * uNight));'); if (opt.trim) f = f.replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n totalEmissiveRadiance = totalEmissiveRadiance - emissive * (1. - uNeon * (.08 + uNight * uNight));');
    }
    if (['tex', 'road', 'leaf', 'window', 'sign'].includes(kind)) f = '#define DULL\n' + f;
    // Only the mirror picture must lose what lies under the road. The chip cuts it off itself where it can: a "discard" anywhere in a shader keeps it from skipping hidden points early. Chips that cannot get a second set of materials (M.low) for the mirror alone.
    if (CUT.on) s.vertexShader = s.vertexShader.replace('gl_Position = projectionMatrix * mvPosition;', 'gl_Position = projectionMatrix * mvPosition; gl_ClipDistance[0] = vWP.y + .03;'); else if (opt.cut) f = f.replace('#include <logdepthbuf_fragment>', 'if (vWP.y < -.03) discard;');
    f = f.replace('#include <aomap_fragment>', `
        reflectedLight.indirectDiffuse *= pkAO; reflectedLight.indirectSpecular *= mix(pkAO, 1., .25) * smoothstep(0., .6, pkAO + .1); reflectedLight.directDiffuse *= mix(1., pkAO, .4);
        #ifdef USE_CLEARCOAT
          clearcoatSpecularIndirect *= smoothstep(.2, .9, pkAO);
        #endif`)
      .replace('#include <opaque_fragment>', `outgoingLight += pkRefl; outgoingLight += diffuseColor.rgb * uFlash * .5 * pkAO;${opt.world === false ? '' : ` if (uLamp > .01) { vec2 hd = vBP.xz - uOrigin; float sd = abs(dot(hd, vec2(-uFwd.y, uFwd.x))); outgoingLight += diffuseColor.rgb * vec3(1., .84, .62) * uLamp * smoothstep(10., 4.5, sd) * exp(-max(vBP.y - 2.6, 0.) * .5) * pkAO; } if (uHead > .01) { vec2 hd = vBP.xz - uOrigin; float al = dot(hd, uFwd), sd = dot(hd, vec2(-uFwd.y, uFwd.x)); float wd = 1.1 + max(al, 0.) * .26; float cn = smoothstep(.2, 2.5, al) * exp(-sd * sd / (wd * wd)) * exp(-max(vBP.y - 1.4 - al * .12, 0.) * .5) / (1. + al * al * .0016); outgoingLight += diffuseColor.rgb * vec3(1., .95, .82) * cn * uHead * .95; }`}
        #include <opaque_fragment>`)
      .replace('#include <fog_fragment>', opt.world === false ? '' : 'gl_FragColor.rgb = applyFog(gl_FragColor.rgb, vBP);');
    s.fragmentShader = f;
  };
  return mat;
}

/** Holograms, tower screens and glows. Light is added to the picture; by day it also dims what is behind it, so it stays readable. */
function holoMaterial(map) {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { ...U, uMap: { value: map } }, vertexShader: `
    #include <common>
    #include <batching_pars_vertex>
    ${BEND} attribute vec4 color; uniform float uTime; varying vec2 vU; varying vec3 vP, vC; varying float vS;
    void main(){ vU = uv; vC = color.rgb; vec4 p = vec4(position, 1.); vS = 0.;
      #ifdef USE_BATCHING
        mat4 bm = getBatchingMatrix(getIndirectIndex(gl_DrawID)); p = bm * p; vS = fract(dot(floor(bm[3].xz), vec2(.1371, .7133)));
      #endif
      p = modelMatrix * p; p.xyz = bendWorld(p.xyz); vP = p.xyz; gl_Position = projectionMatrix * viewMatrix * p; }`, fragmentShader: `
    ${FOG}${HASH} uniform sampler2D uMap; uniform float uTime, uNight, uGrid, uNeon, uFlip; varying vec2 vU; varying vec3 vP, vC; varying float vS;
    void main(){ if (uFlip < 0. && vP.y < -.03) discard; vec2 u = vU; bool scr = u.y < .499; float flick = 1.;
      if (scr) { float c = mod(floor(uTime * .2 + vS * 4.), 4.), f = fract(uTime * .2 + vS * 4.); u += vec2(mod(c, 2.) * .5, floor(c * .5) * .25); flick = smoothstep(0., .05, f) * smoothstep(1., .95, f); }
      vec2 dx = dFdx(vU), dy = dFdy(vU); vec3 t = textureGrad(uMap, u, dx, dy).rgb * vC; bool low = vU.y > .874 && vU.x > .2505, chev = vU.y > .874 && !low;
      if (chev) flick = .55 + .75 * step(.5, fract(uTime * 1.6 - vU.x * 11.)); else if (!scr && !low) { float sl = .8 + .2 * sin(vP.y * 70. - uTime * 6.); flick = sl * (1. - .35 * step(.985, h21(vec2(floor(uTime * 14.), vS * 90.)))); }
      float k = (scr ? mix(.8, 1.15, uNight) : low ? mix(.28, .95, uNight) : mix(.95, 1.7, uNight)) * flick * max(uGrid, .25) * uNeon; vec3 col = t * k; float tr = applyFog(vec3(1.), vP).r - applyFog(vec3(0.), vP).r; col *= tr;
      float lum = max(t.r, max(t.g, t.b)); float a = scr ? 1. : low ? 0. : lum * (1. - uNight) * .75; gl_FragColor = vec4(col, a * tr * min(1., uNeon * 3.));
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }` });
}
export const M = {};
/** Put the sixteen pictures into one stack on the graphics chip. Smaller pictures on weaker devices. */
export async function loadSurfaces(get, size) {
  const n = SURF.length, all = new Uint8Array(size * size * 4 * n), c = document.createElement('canvas'); c.width = c.height = size; const x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingQuality = 'high';
  for (let i = 0; i < n; i++) { const im = await get(SURF[i][0]); x.drawImage(im, 0, 0, size, size); all.set(x.getImageData(0, 0, size, size).data, i * size * size * 4); im.close?.(); }
  const t = new THREE.DataArrayTexture(all, size, size, n); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = size > 600 ? 8 : 4; t.needsUpdate = true; t.onUpdate = () => { t.image.data = null; t.onUpdate = null; }; U.uSurf.value = t; return t;
}
/** The same surface, see-through: for a vehicle that stands in the way of the camera. Each twin has its own, because each fades by itself. */
export function ghostly(k) {
  const Std = THREE.MeshStandardMaterial, o = { transparent: true, opacity: 1, depthWrite: false }; const m = k === 'sign' ? new Std({ ...o, map: M.signs, roughness: .42 }) : k === 'window' ? new Std({ ...o, roughness: .06, envMapIntensity: 1.7 }) : k === 'uber' ? new Std({ ...o, roughness: 1, metalness: 1 }) : k === 'leaf' ? new Std({ ...o, side: THREE.DoubleSide, roughness: .6 }) : new Std({ ...o, roughness: .9 }); return patch(m, k, { peek: 1 });
}
export function buildMaterials(signs, silk, holo, weave) {
  holo.colorSpace = THREE.SRGBColorSpace; holo.flipY = false; holo.anisotropy = 4; M.holo = holoMaterial(holo);
  U.uNoise.value = noiseTexture();
  signs.colorSpace = THREE.SRGBColorSpace; signs.anisotropy = 8; signs.flipY = false; signs.repeat.set(1, 4736 / 5248);   // the sheet has grown downwards since the older models were made
  silk.wrapS = silk.wrapT = THREE.RepeatWrapping; silk.flipY = false; silk.anisotropy = 8;
  const Std = THREE.MeshStandardMaterial;
  M.uber = patch(new Std({ roughness: 1, metalness: 1 }), 'uber'); M.sign = patch(new Std({ map: signs, roughness: .42 }), 'sign');
  M.window = patch(new Std({ roughness: .06, envMapIntensity: 1.7 }), 'window'); M.leaf = patch(new Std({ side: THREE.DoubleSide, roughness: .6 }), 'leaf'); M.road = patch(new Std({ roughness: .9 }), 'road'); M.tex = patch(new Std({ roughness: .9 }), 'tex');
  M.uberSpin = patch(new Std({ roughness: 1, metalness: 1, envMapIntensity: 1.5 }), 'uber', { spin: true }); M.signSpin = patch(new Std({ map: signs, roughness: .4 }), 'sign', { spin: true });
  M.low = CUT.on ? null : { uber: patch(new Std({ roughness: 1, metalness: 1 }), 'uber', { cut: 1 }), sign: patch(new Std({ map: signs, roughness: .42 }), 'sign', { cut: 1 }), window: patch(new Std({ roughness: .06, envMapIntensity: 1.7 }), 'window', { cut: 1 }), leaf: patch(new Std({ side: THREE.DoubleSide, roughness: .6 }), 'leaf', { cut: 1 }), tex: patch(new Std({ roughness: .9 }), 'tex', { cut: 1 }) };
  M.silkTex = silk; M.weave = weave.image; M.wv = {}; M.signs = signs;
}
/** Material set for one runner skin. studio = showroom (no fog or weather). */
const WEAVES = ['mysuru', 'mysuruP', 'dasara', 'dasaraP', 'ilkal', 'ilkalP', 'udupi', 'lungi', 'panche', 'chele', 'kasuti', 'khana', 'jari', 'langa', 'achkan', 'towel', 'valli', 'jersey'];
/** One tile cut from the sheet of handloom patterns (tools/weaves.mjs), made the first time an outfit needs it. */
function weaveTex(k) {
  if (M.wv[k]) return M.wv[k]; const c = document.createElement('canvas'); c.width = c.height = 512; c.getContext('2d').drawImage(M.weave, 0, WEAVES.indexOf(k) * 512, 512, 512, 0, 0, 512, 512);
  const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; t.anisotropy = 8; return M.wv[k] = t;
}
export function skinMaterials(sk, studio) {
  const o = { world: studio ? false : undefined }, Ph = THREE.MeshPhysicalMaterial;
  const mk = (p, extra = {}) => patch(new Ph(p), 'char', { ...o, ...extra }), lift = (c, k) => new THREE.Color(c).lerp(new THREE.Color('#fff'), k);
  // cloth is either a plain colour with the old silk print, or [weave, own colour, second colour, third colour, shine]
  const silk = (c) => { const w = Array.isArray(c) ? c : null, col = w ? w[1] : c, sh = w ? w[4] ?? 1 : 1; return mk({ emissive: '#ffb040', emissiveIntensity: .8, color: col, map: w ? weaveTex(w[0]) : M.silkTex, roughness: w ? .72 - .3 * sh : .42, specularIntensity: .12, sheen: w ? .1 + .1 * sh : .35, sheenRoughness: w ? .5 : .35, sheenColor: lift(col, w ? .12 : .35), side: THREE.DoubleSide, shadowSide: THREE.BackSide }, { silk: true, ...(w ? { weave: [w[2] || w[1], w[3] || '#fff'] } : {}) }); };
  const cloth = (c) => mk({ color: c, roughness: .78, specularIntensity: .15, sheen: .25, sheenRoughness: .5, sheenColor: lift(c, .3), side: THREE.DoubleSide }, { thin: 1 });
  return {
    c_shell: mk({ color: sk.shell, roughness: sk.sr ?? .34, metalness: sk.sm ?? 0, clearcoat: .9, clearcoatRoughness: .12, envMapIntensity: 1.1 }),
    c_shell2: mk({ color: sk.shell2, roughness: .36, metalness: sk.s2m ?? .05, clearcoat: .8, clearcoatRoughness: .15 }),
    c_dark: mk({ color: sk.dark ?? '#1d2028', roughness: .42, metalness: .55 }), c_gold: mk({ color: sk.gold ?? '#f0a62c', roughness: .22, metalness: 1, envMapIntensity: 1.5, emissive: new THREE.Color(sk.glow).lerp(new THREE.Color(sk.gold ?? '#f0a62c'), .85), emissiveIntensity: .55 }, { trim: true }),
    silk: silk(sk.silk), silk2: silk(sk.silk2 ?? sk.silk), silk3: silk(sk.silk3 ?? sk.silk2 ?? sk.silk), c_cloth: sk.slick ? mk({ color: sk.cloth, roughness: .3, clearcoat: .8, clearcoatRoughness: .25, side: THREE.DoubleSide }) : cloth(sk.cloth ?? '#2456c9'), c_top: cloth(sk.top ?? '#f3ecdc'), c_low: cloth(sk.low ?? '#2a3040'),
    c_visor: mk({ color: '#04050a', roughness: .06, metalness: .2, clearcoat: 1, clearcoatRoughness: .02, envMapIntensity: 1.6 }),
    c_glow: mk({ color: '#000', emissive: sk.glow, emissiveIntensity: studio ? 2.2 : 2.8 }), c_hair: mk({ color: sk.hair ?? '#15101c', roughness: .28, metalness: .1, clearcoat: .7, clearcoatRoughness: .2 }), c_white: mk({ color: sk.white ?? '#fffaf0', roughness: .6 }),
  };
}
/** Make a plain three.js material follow the bend of the road like everything else. */
export function bent(mat) {
  mat.onBeforeCompile = (s) => { for (const k of ['uBend', 'uFlip', 'uOrigin', 'uFwd', 'uPro', 'uRo', 'uRf']) s.uniforms[k] = U[k]; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\n' + BEND).replace('#include <project_vertex>', 'vec4 wB = modelMatrix * vec4(transformed, 1.); wB.xyz = bendWorld(wB.xyz); vec4 mvPosition = viewMatrix * wB; gl_Position = projectionMatrix * mvPosition;'); };
  mat.customProgramCacheKey = () => 'nbr-bent'; return mat;
}
