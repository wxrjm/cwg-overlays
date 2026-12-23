/* CWG winter precipitation explainers. Created by Ricky Matthews for the Carolina Weather Group.
   Everything is a function of time t, so the page loops cleanly and can be filmed frame by frame. */
const Precip = (() => {
const T = THREE, PI = Math.PI, TOP = 12, LOOP = 20, LOOP_ALL = 12;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const ss = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * k * (k * (6 * k - 15) + 10); };
const mix = (a, b, k) => a + (b - a) * k;
const frac = x => x - Math.floor(x);
function rng(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

/* ---------- The science: temperature layers and what each does to a falling flake ----------
   layers: [bottom, top, warm?]   prof: [height, deg F]   melt/freeze: [start height, depth]     */
const TYPES = {
  fzra: { title: 'HOW FREEZING RAIN FORMS', name: 'FREEZING RAIN', layers: [[0, 2.1, 0], [2.1, 8.6, 1], [8.6, TOP, 0]],
    prof: [[0, 28], [1, 28], [2.1, 32], [5, 45], [8.6, 32], [TOP, 17]], melt: [8.6, 2.6], ground: 'ice', heroX: 4.3, heroZ: .93, land: 1.74,
    caps: [['c', 'SNOW'], ['w', 'MELTS TO RAIN'], ['c', 'SUPERCOOLED RAIN'], ['c', 'FREEZES ON CONTACT']], capY: [8.5, 2.1] },
  sleet: { title: 'HOW SLEET FORMS', name: 'SLEET', layers: [[0, 5.4, 0], [5.4, 8.4, 1], [8.4, TOP, 0]],
    prof: [[0, 23], [2.6, 20], [5.4, 32], [6.9, 37], [8.4, 32], [TOP, 17]], melt: [8.4, 2.4], freeze: [5.3, 2.3], ground: 'sleet', heroX: 3.2, heroZ: 2.75, land: .13,
    caps: [['c', 'SNOW'], ['w', 'PARTLY MELTS'], ['c', 'REFREEZES'], ['c', 'SLEET']], capY: [8.3, 5.3] },
  mix: { title: 'HOW RAIN AND SNOW MIX', name: 'RAIN & SNOW', layers: [[0, 3, 1], [3, TOP, 0]],
    prof: [[0, 36], [3, 32], [7, 24], [TOP, 14]], melt: [3, 1.9], ground: 'slush', heroX: 3.2, heroZ: 2.75, land: .1,
    caps: [['c', 'SNOW'], ['w', 'SOME FLAKES MELT'], ['w', 'SOME FLAKES MELT'], ['w', 'RAIN AND SNOW']], capY: [2.9, 0] },
  rain: { title: "WHY IT'S ALL RAIN", name: 'RAIN', layers: [[0, 8.2, 1], [8.2, TOP, 0]],
    prof: [[0, 47], [8.2, 32], [TOP, 17]], melt: [8.2, 2.5], ground: 'wet', heroX: 3.2, heroZ: 2.75, land: .06,
    caps: [['c', 'SNOW'], ['w', 'MELTS'], ['w', 'STAYS LIQUID'], ['w', 'RAIN']], capY: [8.1, 5.2] },
  snow: { title: "WHY IT'S ALL SNOW", name: 'SNOW', layers: [[0, TOP, 0]],
    prof: [[0, 28], [2.5, 27], [7, 20], [TOP, 11]], ground: 'snow', heroX: 3.2, heroZ: 1.2, land: .3,
    caps: [['c', 'SNOW'], ['c', 'STAYS FROZEN'], ['c', 'STAYS FROZEN'], ['c', 'SNOW PILES UP']], capY: [8.2, 0] }
};
const ORDER = ['snow', 'mix', 'sleet', 'fzra', 'rain'];
const COLD = 0x3d8bff, WARM = 0xff5c2e;
const meltAt = (d, y) => d.melt ? ss(0, 1, (d.melt[0] - y) / d.melt[1]) : 0;
const freezeAt = (d, y) => d.freeze ? ss(0, 1, (d.freeze[0] - y) / d.freeze[1]) : 0;

/* time -> height, with flakes drifting down and drops falling faster */
function fallTable(d, melts, y0, y1) {
  const n = 300, h = (y0 - y1) / n, at = [0];
  for (let i = 0; i < n; i++) at.push(at[i] + h / mix(1.55, 3.7, melts ? meltAt(d, y0 - (i + .5) * h) : 0));
  const total = at[n];
  return { total, y(k) {
    const s = clamp(k) * total; let a = 0, b = n;
    while (b - a > 1) { const m = (a + b) >> 1; at[m] <= s ? a = m : b = m; }
    return y0 - h * (a + (s - at[a]) / (at[b] - at[a]));
  } };
}

/* ---------- geometry helpers ---------- */
function merge(list) {
  const pos = [], nor = [];
  for (let g of list) { if (g.index) g = g.toNonIndexed(); pos.push(...g.attributes.position.array); nor.push(...g.attributes.normal.array); }
  const o = new T.BufferGeometry();
  o.setAttribute('position', new T.Float32BufferAttribute(pos, 3)); o.setAttribute('normal', new T.Float32BufferAttribute(nor, 3));
  return o;
}
function bar(x0, y0, x1, y1, w, th) {
  const len = Math.hypot(x1 - x0, y1 - y0), g = new T.CylinderGeometry(w * .72, w, len, 6, 1);
  g.scale(1, 1, th); g.rotateZ(Math.atan2(y1 - y0, x1 - x0) - PI / 2); g.translate((x0 + x1) / 2, (y0 + y1) / 2, 0); return g;
}
function flakeGeo(fine) {
  const out = [], hex = new T.CylinderGeometry(.2, .2, fine ? .07 : .09, 6); hex.rotateX(PI / 2); out.push(hex);
  for (let a = 0; a < 6; a++) {
    const t = a * PI / 3, c = Math.cos(t), s = Math.sin(t), w = fine ? .042 : .065;
    out.push(bar(0, 0, c, s, w, .8));
    for (const [r, l] of fine ? [[.34, .2], [.52, .33], [.7, .25], [.85, .13]] : [[.55, .36]])
      for (const q of [-1, 1]) out.push(bar(c * r, s * r, c * r + Math.cos(t + q * PI / 3) * l, s * r + Math.sin(t + q * PI / 3) * l, w * .8, .8));
  }
  return merge(out);
}
function box(w, h, d, x, y, z, r = .04) {
  const s = new T.Shape(), a = w / 2 - r, b = h / 2 - r;
  s.moveTo(-a, -b - r); s.lineTo(a, -b - r); s.quadraticCurveTo(a + r, -b - r, a + r, -b); s.lineTo(a + r, b); s.quadraticCurveTo(a + r, b + r, a, b + r);
  s.lineTo(-a, b + r); s.quadraticCurveTo(-a - r, b + r, -a - r, b); s.lineTo(-a - r, -b); s.quadraticCurveTo(-a - r, -b - r, -a, -b - r);
  const g = new T.ExtrudeGeometry(s, { depth: d - 2 * r, bevelEnabled: true, bevelSize: 0, bevelThickness: r, bevelSegments: 2, curveSegments: 3 });
  g.translate(x, y, z - d / 2 + r); return g;
}
function limb(a, b, r0, r1) {
  const v = new T.Vector3().subVectors(b, a), g = new T.CylinderGeometry(r1, r0, v.length(), 6);
  g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0, 1, 0), v.normalize())); g.translate((a.x + b.x) / 2, (a.y + b.y) / 2, (a.z + b.z) / 2); return g;
}
function treeParts(fat, tips) {
  const R = rng(11), out = [];
  (function grow(p, dir, len, r, k) {
    const q = p.clone().addScaledVector(dir, len); out.push(limb(p, q, r + fat, r * .7 + fat));
    if (k === 0) return;
    if (tips && k < 3) tips.push(p.clone().lerp(q, .5), q.clone());
    for (let i = 0, n = k > 2 ? 3 : 2; i < n; i++) {
      const a = i / n * 2 * PI + R() * 1.4, sp = .55 + R() * .35;
      grow(q, dir.clone().add(new T.Vector3(Math.cos(a) * sp, .12, Math.sin(a) * sp)).normalize(), len * (.68 + R() * .12), r * .64, k - 1);
    }
  })(new T.Vector3(), new T.Vector3(0, 1, 0), .72, .085, 4);
  return merge(out);
}

/* ---------- textures ---------- */
function noise2(seed) {
  const R = rng(seed), g = Array.from({ length: 4096 }, R), at = (x, y) => g[(x & 63) + (y & 63) * 64];
  const v = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let a = x - i, b = y - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); return mix(mix(at(i, j), at(i + 1, j), a), mix(at(i, j + 1), at(i + 1, j + 1), a), b); };
  return (x, y) => { let s = 0, w = .5; for (let o = 0; o < 5; o++) { s += w * v(x, y); x = x * 2.03 + 7; y = y * 2.03 + 3; w *= .5; } return s; };
}
function canvasTex(w, h, fn) { const c = document.createElement('canvas'); c.width = w; c.height = h; fn(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t; }
function puffTex(seed) {
  const f = noise2(seed);
  return canvasTex(192, 192, (g, w) => {
    const im = g.createImageData(w, w), d = im.data;
    for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) {
      const u = x / w * 2 - 1, v = y / w * 2 - 1, r = Math.hypot(u, v), n = f(x / 30, y / 30), i = (y * w + x) * 4;
      const a = clamp((1 - r) * 1.7 + (n - .5) * 1.9 - .18), up = f(x / 30, y / 30 - .28);
      const l = clamp(.83 + (n - up) * 1.5 - v * .17);
      d[i] = d[i + 1] = d[i + 2] = 255 * l; d[i + 3] = 255 * a * a * (3 - 2 * a) * clamp((1 - r) * 5);
    }
    g.putImageData(im, 0, 0);
  });
}
const FONT = "'Barlow CWG','Arial Narrow',sans-serif";
function textPlane(txt, h, color, alpha = 1) {
  let W; const t = canvasTex(1024, 128, (g, w, hh) => { g.font = `800 112px ${FONT}`; g.textBaseline = 'middle'; g.fillStyle = color; g.fillText(txt, 6, hh / 2 + 6); W = g.measureText(txt).width; });
  const m = new T.Mesh(new T.PlaneGeometry(h * 8, h), new T.MeshBasicMaterial({ map: t, transparent: true, opacity: alpha, depthWrite: false, toneMapped: false }));
  m.userData.w = W / 1024 * h * 8; m.renderOrder = 30; return m;
}

/* ---------- renderer ---------- */
let R3, scene, cam, env, col = [], S = null, puffs, shared = {};
function init(canvas) {
  R3 = new T.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  R3.toneMapping = T.ACESFilmicToneMapping; R3.toneMappingExposure = 1.08; R3.shadowMap.enabled = true; R3.shadowMap.type = T.PCFSoftShadowMap;
  cam = new T.PerspectiveCamera(30, 1920 / 922, .1, 200);
  const es = new T.Scene(), sph = new T.Mesh(new T.SphereGeometry(20, 24, 16), new T.ShaderMaterial({ side: T.BackSide, vertexShader: 'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 p;void main(){float h=normalize(p).y;vec3 c=mix(vec3(.32,.42,.55),vec3(.75,.88,1.1),smoothstep(-.1,.6,h));c=mix(vec3(.12,.15,.2),c,smoothstep(-.25,.02,h));gl_FragColor=vec4(c,1.);}' }));
  es.add(sph);
  for (const [x, y, z, i] of [[-8, 12, 9, 9], [11, 8, 4, 4]]) { const m = new T.Mesh(new T.PlaneGeometry(7, 5), new T.MeshBasicMaterial({ color: new T.Color(i, i, i), side: T.DoubleSide })); m.position.set(x, y, z); m.lookAt(0, 0, 0); es.add(m); }
  env = new T.PMREMGenerator(R3).fromScene(es, .02).texture;
  puffs = [puffTex(3), puffTex(8)];
  shared.flake = flakeGeo(false); shared.flakeFine = flakeGeo(true);
  shared.drop = new T.SphereGeometry(1, 12, 9); shared.pellet = new T.IcosahedronGeometry(1, 1);
  shared.sky = canvasTex(8, 512, (g, w, h) => { const q = g.createLinearGradient(0, 0, 0, h); q.addColorStop(0, '#0c2f63'); q.addColorStop(.55, '#4478b4'); q.addColorStop(1, '#a9c6e4'); g.fillStyle = q; g.fillRect(0, 0, w, h); });
}
const std = (color, o = {}) => new T.MeshStandardMaterial({ color, roughness: .8, envMap: env, envMapIntensity: .55, ...o });

/* snow, sleet or ice settles on whatever faces up */
function coat(m, u) {
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWN;varying vec3 vWP;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvWN=normalize(mat3(modelMatrix)*normal);vWP=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vWN;varying vec3 vWP;uniform float uCover,uGloss,uSoft;uniform vec3 uCol;
float h3(vec3 p){return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453);}
float n3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float cov(){float n=n3(vWP*2.3)*.6+n3(vWP*9.)*.4;return mix(smoothstep(.0,.25,uCover*1.35-n),uCover*(.75+.5*n),uSoft)*smoothstep(.15,.55,normalize(vWN).y);}`)
      .replace('#include <color_fragment>', '#include <color_fragment>\nfloat cv=cov();diffuseColor.rgb=mix(diffuseColor.rgb,uCol,cv);')
      .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=mix(roughnessFactor,.07,uGloss*smoothstep(.0,.5,normalize(vWN).y+.3));');
  };
  m.customProgramCacheKey = () => 'coat'; return m;
}

/* ---------- one block of atmosphere ---------- */
function build(key, o) {
  const d = TYPES[key], { W, D, x0 = 0, full, n, loop } = o, g = new T.Group(), R = rng(o.seed || 5), c = { d, key, g, o };
  g.position.x = x0; scene.add(g);
  const u = c.u = { uCover: { value: 0 }, uGloss: { value: 0 }, uSoft: { value: { ice: 1, sleet: .7, slush: .25 }[d.ground] || 0 }, uCol: { value: new T.Color({ ice: 0xcfe4f7, sleet: 0xe6eef7, slush: 0xdfe8f0, wet: 0x7d8f55, snow: 0xf6faff }[d.ground]) } };
  const add = (geo, mat, sh = true) => { const m = new T.Mesh(geo, mat); m.castShadow = m.receiveShadow = sh; g.add(m); return m; };
  const M = (color, op) => coat(std(color, op), u);

  /* ground */
  const fn = noise2(21), tex = canvasTex(512, 256, (q, w, h) => { const im = q.createImageData(w, h); for (let i = 0; i < w * h; i++) { const x = i % w, y = i / w | 0, a = fn(x / 16, y / 16) * .7 + fn(x / 3, y / 3) * .3; im.data.set([mix(74, 148, a), mix(92, 152, a), mix(46, 92, a), 255], i * 4); } q.putImageData(im, 0, 0); });
  add(new T.PlaneGeometry(W, D).rotateX(-PI / 2), M(0xffffff, { map: tex, roughness: .95 }));
  const soil = canvasTex(1024, 96, (q, w, h) => { const gr = q.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#6b533b'); gr.addColorStop(1, '#3a2c20'); q.fillStyle = gr; q.fillRect(0, 0, w, h); const r = rng(9); for (let i = 0; i < 900; i++) { q.fillStyle = `rgba(${r() < .5 ? '20,12,6' : '190,165,130'},${.05 + r() * .13})`; q.fillRect(r() * w, r() * h, 3 + r() * 22, 1 + r() * 3); } });
  const TH = full ? 1.1 : 1.5, base = add(new T.BoxGeometry(W, TH, D), std(0xffffff, { map: soil, roughness: 1 })); base.position.y = -TH / 2 - .01;
  let road, wires = [], ices = [], eaves = [];
  if (full) {
    road = add(new T.PlaneGeometry(W, 2.1).rotateX(-PI / 2), M(0x454c57, { roughness: d.ground === 'wet' ? .22 : .8, envMapIntensity: d.ground === 'wet' ? 1.1 : .5 })); road.position.set(0, .015, 2.75);
    const dash = []; for (let x = -W / 2 + .7; x < W / 2; x += 1.5) { const b = new T.PlaneGeometry(.75, .07).rotateX(-PI / 2); b.translate(x, .03, 2.75); dash.push(b); } add(merge(dash), M(0xffd23b));
    /* house */
    const hx = -4.1, hz = -1.9;
    add(box(2.9, 1.35, 2.1, hx, .67, hz), M(0xe9e2d2));
    const rf = new T.Shape(); rf.moveTo(-1.3, 0); rf.lineTo(0, 1.02); rf.lineTo(1.3, 0); rf.lineTo(1.3, .1); rf.lineTo(0, 1.14); rf.lineTo(-1.3, .1);
    const rg = new T.ExtrudeGeometry(rf, { depth: 3.3, bevelEnabled: false }); rg.rotateY(PI / 2); rg.translate(hx - 1.65, 1.3, hz); add(rg, M(0x7c3f36));
    const gb = new T.Shape(); gb.moveTo(-1.05, 0); gb.lineTo(0, .84); gb.lineTo(1.05, 0); const gg = new T.ExtrudeGeometry(gb, { depth: 2.86, bevelEnabled: false }); gg.rotateY(PI / 2); gg.translate(hx - 1.43, 1.33, hz); add(gg, M(0xe9e2d2));
    add(box(.4, .95, .4, hx + .8, 2.2, hz - .45), M(0x8d5548));
    const glow = new T.MeshStandardMaterial({ color: 0xffd58a, emissive: 0xffb347, emissiveIntensity: .95 });
    for (const x of [-.95, .95]) { add(box(.62, .6, .06, hx + x, .78, hz + 1.06, .02), M(0xffffff)); add(new T.BoxGeometry(.5, .48, .04), glow, false).position.set(hx + x, .78, hz + 1.09); }
    add(box(.5, .95, .08, hx, .5, hz + 1.06, .02), M(0x1f4f8f));
    for (let x = -1.6; x <= 1.6; x += .16) eaves.push([hx + x, 1.31, hz + 1.3, .5]);
    /* poles and wires */
    const wood = M(0x6b5440), px = [-W / 2 + .8, 0, W / 2 - .8];
    for (const x of px) { add(new T.CylinderGeometry(.06, .08, 2.05, 8), wood).position.set(x, 1.02, .55); add(new T.BoxGeometry(.09, .09, .95), wood).position.set(x, 1.88, .55); }
    for (const z of [.17, .93]) for (let i = 0; i < 2; i++) {
      const a = px[i], b = px[i + 1], pts = []; for (let k = 0; k <= 24; k++) { const f = k / 24; pts.push(new T.Vector3(mix(a, b, f), 1.94 - .24 * 4 * f * (1 - f), z)); }
      const cv = new T.CatmullRomCurve3(pts); wires.push(cv); add(new T.TubeGeometry(cv, 40, .017, 6), std(0x20242b));
    }
    /* trees */
    const tips = [], bare = add(treeParts(0, tips), M(0x5d4a3b)); bare.position.set(7.4, 0, -2.3); bare.scale.setScalar(.92); c.tips = tips.map(p => p.multiplyScalar(.92).add(bare.position));
    for (const [x, z, s] of [[-9.2, -3, 1.05], [-1.2, -3.1, .95], [3.4, -3.3, .8], [9.7, -3.4, 1]]) pine(add, M, x, z, s);
    /* car */
    const cx = -1.6, cz = 2.95, red = M(0xc4121f, { roughness: .3 });
    add(box(1.75, .34, .78, cx, .36, cz, .1), red); const cab = new T.Shape(); cab.moveTo(-.62, 0); cab.lineTo(-.38, .32); cab.lineTo(.3, .32); cab.lineTo(.56, 0); const cg = new T.ExtrudeGeometry(cab, { depth: .6, bevelEnabled: true, bevelSize: .03, bevelThickness: .04, bevelSegments: 2 }); cg.translate(cx - .06, .5, cz - .3); add(cg, M(0x1c2733, { roughness: .12 }));
    add(box(.66, .06, .64, cx - .1, .86, cz, .02), red);
    for (const x of [-.52, .52]) for (const z of [-.34, .34]) { const w = add(new T.CylinderGeometry(.18, .18, .13, 16).rotateX(PI / 2), std(0x15181d)); w.position.set(cx + x, .18, cz + z); }
  } else pine(add, M, -W / 2 + 1.1, -D / 2 + 1.2, 1.05), (() => { const h = box(1.5, .9, 1.2, .85, .45, -.7), rf = new T.Shape(); add(h, M(0xe9e2d2)); rf.moveTo(-.8, 0); rf.lineTo(0, .66); rf.lineTo(.8, 0); const r = new T.ExtrudeGeometry(rf, { depth: 1.74, bevelEnabled: false }); r.rotateY(PI / 2); r.translate(-.02, .88, -.7); add(r, M(0x7c3f36)); add(new T.BoxGeometry(.34, .34, .04), new T.MeshStandardMaterial({ color: 0xffd58a, emissive: 0xffb347 }), false).position.set(.85, .5, -.08); for (let x = 0; x <= 1.72; x += .15) eaves.push([x - .01, .89, .12, .45]); })();

  /* ice glaze, icicles, sleet and snow on the ground */
  const iceM = c.iceM = new T.MeshPhysicalMaterial({ color: 0xa9d6ff, roughness: .04, transparent: true, opacity: .5, envMap: env, envMapIntensity: 1.6, clearcoat: 1, emissive: 0x7fbdf5, emissiveIntensity: .1 });
  if (d.ground === 'ice') {
    const at = [...eaves]; const r = rng(4);
    c.sleeves = wires.map(w => { const m = add(new T.TubeGeometry(w, 40, .058, 8), iceM, false); for (let k = .02; k < .99; k += .034) { const p = w.getPoint(k + r() * .016); at.push([p.x, p.y - .02, p.z, .42]); } return m; });
    if (c.tips) { const t = add(treeParts(.022), iceM, false); t.position.set(7.4, 0, -2.3); t.scale.setScalar(.92); c.sleeves.push(t); for (const p of c.tips) at.push([p.x, p.y, p.z, .3]); }
    const cone = new T.ConeGeometry(.034, 1, 6); cone.rotateX(PI); cone.translate(0, -.5, 0);
    c.icicles = new T.InstancedMesh(cone, iceM, at.length); c.icicles.frustumCulled = false; c.icAt = at.map(a => [...a, .45 + r() * .75]); g.add(c.icicles);
  }
  if (d.ground === 'sleet') {
    const N = full ? 5200 : 700; c.grains = new T.InstancedMesh(new T.IcosahedronGeometry(.036, 0), std(0xf3f8ff, { roughness: .25, envMapIntensity: 1 }), N); const m4 = new T.Matrix4();
    for (let i = 0; i < N; i++) { m4.makeRotationY(R() * 6).setPosition(...(full && i % 5 < 2 ? [d.heroX + (R() - .5) * 7, .03 + R() * .03, d.heroZ + (R() - .5) * 3.2] : [(R() - .5) * W * .99, .03 + R() * .025, (R() - .5) * D * .98])); c.grains.setMatrixAt(i, m4); } c.grains.receiveShadow = true; c.grains.frustumCulled = false; g.add(c.grains);
  }
  if (d.ground === 'snow') {
    const p = new T.PlaneGeometry(W, D, 110, 44).rotateX(-PI / 2), q = p.attributes.position, f = noise2(33);
    for (let i = 0; i < q.count; i++) { const x = q.getX(i), z = q.getZ(i), rd = full ? ss(1.25, .85, Math.abs(z - 2.75)) : 0; q.setY(i, 1 + (f(x * .9 + 40, z * .9 + 40) - .5) * .5 - rd * .45); }
    p.computeVertexNormals(); c.snow = add(p, std(0xe2ecf9, { roughness: .9, envMapIntensity: .7 }));
    c.edge = add(new T.BoxGeometry(W - .02, 1, D - .02).translate(0, -.03, 0), std(0xe9f2fc, { roughness: 1 }), false);
  }

  /* air layers */
  c.air = [];
  d.layers.forEach(([a, b, w]) => {
    const lift = a ? 0 : .03, h = b - a, color = w ? WARM : COLD, G = new T.BoxGeometry(W, h + lift, D);
    for (const [side, op, ro] of [[T.BackSide, w ? .66 : .3, 1], [T.FrontSide, w ? .12 : .09, 20]]) {
      const mk = q => new T.MeshBasicMaterial({ color, transparent: true, opacity: q, side, depthWrite: false, toneMapped: false });
      const wall = mk(op), flat = mk(Math.min(op, .2)), m = new T.Mesh(G, [wall, wall, flat, flat, wall, wall]); m.position.y = a + (h - lift) / 2; m.renderOrder = ro; g.add(m); for (const q of [wall, flat]) c.air.push([q, q.opacity, side === T.FrontSide ? 0 : 1]);
    }
    const e = new T.LineSegments(new T.EdgesGeometry(G), new T.LineBasicMaterial({ color: w ? 0xffb39e : 0xb9d8ff, transparent: true, opacity: .75, toneMapped: false })); e.position.y = a + h / 2; e.renderOrder = 21; g.add(e); c.air.push([e.material, .75, .5]);
    if (full) { const t = textPlane(w ? 'ABOVE FREEZING' : 'BELOW FREEZING', 1.12, '#ffffff'); t.position.set(-W / 2 + .3 + 1.12 * 4, h > 11 ? 7.6 : b === TOP ? (h > 6 ? a + h / 2 : a + .95) : h > 4 && h < 7 && !w ? b - 1 : a + h / 2, D / 2 + .02); g.add(t); c.air.push([t.material, .96, 0]); }
  });
  if (!full) { let h = .92, t = textPlane(d.name, h, '#ffffff'); if (t.userData.w > W - .4) { const k = (W - .4) / t.userData.w; t.scale.setScalar(k); t.userData.w *= k; h *= k; } t.position.set(-t.userData.w / 2 + h * 4, -TH / 2 - .02, D / 2 + .02); g.add(t); }

  /* cloud */
  c.clouds = puffs.map((map, k) => {
    const N = full ? 95 : 26, m = new T.InstancedMesh(new T.PlaneGeometry(1, 1), new T.MeshBasicMaterial({ map, transparent: true, depthWrite: false, opacity: .9 }), N), it = [];
    for (let i = 0; i < N; i++) { const h = R(), x = (R() - .5) * (W * .98), e = 1 - Math.pow(Math.abs(x) / (W / 2), 3) * .6; it.push({ x, y: TOP + .35 + h * 1.9 * e, z: (R() - .5) * D * .85, s: mix(3.6, 2.3, h) * (full ? 1.15 : .8) * (.8 + R() * .5), f: R() < .5 ? -1 : 1, p: R() * 6.28 }); }
    it.sort((a, b) => a.z - b.z || b.y - a.y); const q = new T.Color();
    it.forEach((p, i) => { const k = clamp((p.y - TOP - .2) / 1.8); q.setRGB(mix(.33, .95, k), mix(.4, .97, k), mix(.52, 1, k)); m.setColorAt(i, q); });
    m.renderOrder = 24 + k; m.frustumCulled = false; g.add(m); m.userData.it = it; return m;
  });

  /* falling precipitation */
  c.tab = [fallTable(d, false, TOP + .5, .06), fallTable(d, true, TOP + .5, .06)];
  c.parts = Array.from({ length: n }, (_, i) => {
    const melts = !!d.melt && (key !== 'mix' || i % 2 === 0), t = c.tab[+melts], fall = t.total / (t.total + .7), kz = R();
    let x = (R() - .5) * (W - .5); const z = (kz - .5) * (D - .5);
    if (full && z > d.heroZ - 1.4 && Math.abs(x - d.heroX) < 1.7) x = d.heroX + (x < d.heroX ? -1 : 1) * (1.7 + R() * 2.5);
    return { melts, t, fall, x, z, p: R(), k: Math.max(1, Math.round(loop / (t.total + .7))), j: (R() - .5) * .7, a: R() * 6.28, b: R() * 6.28, w: 1 + (R() * 3 | 0), s: (full ? .19 : .2) * (.75 + R() * .5) };
  });
  const inst = (geo, mat, N = n) => { const m = new T.InstancedMesh(geo, mat, N); m.frustumCulled = false; m.renderOrder = 8; g.add(m); return m; };
  c.fl = inst(shared.flake, new T.MeshStandardMaterial({ color: 0xffffff, roughness: .4, envMap: env, envMapIntensity: .9, emissive: 0xbcd9ff, emissiveIntensity: .35 }));
  c.dr = inst(shared.drop, new T.MeshPhysicalMaterial({ color: 0x1f7dff, roughness: .06, envMap: env, envMapIntensity: 1, clearcoat: 1, emissive: 0x1974ff, emissiveIntensity: .3, transparent: true, opacity: .92 }));
  c.pe = inst(shared.pellet, new T.MeshPhysicalMaterial({ color: 0xf2f8ff, roughness: .22, envMap: env, envMapIntensity: 1.3, clearcoat: .6, emissive: 0xbcd9ff, emissiveIntensity: .22, flatShading: true }));
  c.ri = inst(new T.RingGeometry(.72, 1, 28).rotateX(-PI / 2), new T.MeshBasicMaterial({ color: 0xe8f4ff, transparent: true, opacity: .7, depthWrite: false, toneMapped: false }));
  if (full) hero(c);
  col.push(c); return c;
}
function pine(add, M, x, z, s) {
  add(new T.CylinderGeometry(.07 * s, .1 * s, .5 * s, 7), M(0x5b4331)).position.set(x, .25 * s, z);
  const L = []; for (let i = 0; i < 5; i++) { const g = new T.ConeGeometry((.86 - i * .155) * s, .72 * s, 11, 1); g.rotateY(i); g.translate(0, (.68 + i * .4) * s, 0); L.push(g); } add(merge(L), M(0x2f5b3a, { flatShading: true })).position.set(x, 0, z);
}

/* ---------- the one flake we follow ---------- */
function hero(c) {
  const { d } = c, H = c.hero = { t0: 4.6, t1: 14.2 }, y0 = 11.35;
  H.n = c.key === 'mix' ? 2 : 1; H.items = [];
  for (let i = 0; i < H.n; i++) {
    const melts = !!d.melt && i === 0, h = { melts, tab: fallTable(d, melts, y0, d.land), uR: { value: 1 }, dx: H.n > 1 ? (i ? -.62 : .62) : 0 };
    const fm = new T.MeshPhysicalMaterial({ color: 0xffffff, roughness: .25, envMap: env, envMapIntensity: 1.25, clearcoat: .5, emissive: 0xbcd9ff, emissiveIntensity: .3 });
    fm.onBeforeCompile = s => { s.uniforms.uR = h.uR; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uR;').replace('#include <begin_vertex>', '#include <begin_vertex>\nfloat rr=length(transformed.xy);transformed.xy*=min(1.,(uR+(rr-uR)*.12)/max(rr,1e-4));'); };
    h.flake = new T.Mesh(shared.flakeFine, fm); h.flake.renderOrder = 9;
    h.geo = new T.IcosahedronGeometry(1, 12); h.dir = h.geo.attributes.position.array.slice(); h.f = -1;
    h.blobM = new T.MeshPhysicalMaterial({ color: 0x1f7dff, roughness: .03, envMap: env, envMapIntensity: 1.15, clearcoat: 1, transparent: true, opacity: .6, emissive: 0x1974ff, emissiveIntensity: .22 });
    h.blob = new T.Mesh(h.geo, h.blobM); h.blob.renderOrder = 10; h.grp = new T.Group(); h.grp.add(h.flake, h.blob); c.g.add(h.grp); H.items.push(h);
  }
  H.noise = noise2(77);
  H.splash = new T.InstancedMesh(new T.SphereGeometry(1, 10, 8), H.items[0].blobM.clone(), 18); H.splash.material.opacity = .9; H.splash.renderOrder = 10; H.splash.frustumCulled = false; c.g.add(H.splash);
  H.rings = [0, 1, 2].map(() => { const m = new T.Mesh(new T.RingGeometry(.86, 1, 64).rotateX(-PI / 2), new T.MeshBasicMaterial({ color: 0xffffff, transparent: true, depthWrite: false, toneMapped: false })); m.renderOrder = 9; c.g.add(m); return m; });
  if (d.ground === 'ice') { H.glob = new T.Mesh(new T.SphereGeometry(1, 28, 20), c.iceM.clone()); H.glob.material.opacity = .6; c.g.add(H.glob); }
}
function icy(h, H, f) {              /* smooth drop -> lumpy ice pellet */
  if (Math.abs(f - h.f) < .004) return; h.f = f;
  const p = h.geo.attributes.position.array, q = h.dir;
  for (let i = 0; i < p.length; i += 3) { const x = q[i], y = q[i + 1], z = q[i + 2], n = H.noise(x * 1.7 + 9 + z, y * 1.7 + 9 - z * .6) - .5, k = 1 + f * n * .36; p[i] = x * k; p[i + 1] = y * k; p[i + 2] = z * k; }
  h.geo.attributes.position.needsUpdate = true; h.geo.computeVertexNormals();
}
const heroY = (h, H, t) => h.tab.y((t - H.t0) / (H.t1 - H.t0));

/* ---------- draw one moment ---------- */
const m4 = new T.Matrix4(), qa = new T.Quaternion(), eu = new T.Euler(), v3 = new T.Vector3(), sc = new T.Vector3(), Z = new T.Vector3(1e-5, 1e-5, 1e-5), V = (x, y, z) => new T.Vector3(x, y, z);
function drawColumn(c, t, loop, p) {
  const { d, u } = c, W = c.o.W;
  c.clouds.forEach(m => { m.userData.it.forEach((q, i) => { const k = q.s * (1 + .03 * Math.sin(2 * PI * t / loop + q.p)); m4.compose(v3.set(q.x + .18 * Math.sin(2 * PI * t / loop + q.p), q.y, q.z), cam.quaternion, sc.set(k * q.f, k * .72, 1)); m.setMatrixAt(i, m4); }); m.instanceMatrix.needsUpdate = true; });
  c.parts.forEach((q, i) => {
    const f = frac(q.p + q.k * t / loop), hit = clamp((f - q.fall) / (1 - q.fall)), y = q.t.y(f / q.fall), M = q.melts ? meltAt(d, y + q.j) : (c.key === 'mix' ? .3 * meltAt(d, y + q.j) : 0), F = q.melts ? freezeAt(d, y + q.j) : 0;
    const dead = f >= q.fall, sway = Math.sin(2 * PI * q.w * 2 * t / loop + q.a) * .22 * (1 - M), x = clamp(q.x + sway, -W / 2 + .2, W / 2 - .2), z = q.z;
    let s = dead ? 0 : (1 - M) * q.s; if (dead && !q.melts) s = q.s * (1 - hit);
    s > .012 ? m4.compose(v3.set(x, Math.max(y, .1), z), qa.setFromEuler(eu.set(q.a + 2 * PI * q.w * t / loop * 2, q.b + 2 * PI * q.w * t / loop, q.a)), sc.setScalar(s)) : m4.makeScale(0, 0, 0); c.fl.setMatrixAt(i, m4);
    s = dead ? 0 : q.s * .42 * M * (1 - F); s > .01 ? m4.compose(v3.set(x, y, z), qa.identity(), sc.set(s, s * mix(1, 2.7, M), s)) : m4.makeScale(0, 0, 0); c.dr.setMatrixAt(i, m4);
    s = q.s * .5 * F; let by = 0, bx = 0; if (dead && F > .5) { const b = hit * 1.6; by = b < 1 ? 4 * b * (1 - b) * .5 : 4 * (b - 1) * (1.6 - b) * .35; bx = hit * .5 * Math.cos(q.a); s *= clamp((1 - hit) * 6); }
    s > .01 ? m4.compose(v3.set(x + bx, y + by, z), qa.setFromEuler(eu.set(q.a + f * 20, q.b + f * 14, 0)), sc.setScalar(s)) : m4.makeScale(0, 0, 0); c.pe.setMatrixAt(i, m4);
    const rs = dead && M > .5 && F < .5 ? .3 * Math.sqrt(hit) * (hit < .85 ? 1 : (1 - hit) / .15) : 0; rs > .01 ? m4.compose(v3.set(x, .05, z), qa.identity(), sc.setScalar(rs)) : m4.makeScale(0, 0, 0); c.ri.setMatrixAt(i, m4);
  });
  for (const m of [c.fl, c.dr, c.pe, c.ri]) m.instanceMatrix.needsUpdate = true;
  /* what builds up on the ground */
  const G = d.ground;
  u.uCover.value = { ice: .34 * p, sleet: .6 * p, slush: .3 * p, wet: 0, snow: 1.05 * p }[G]; u.uGloss.value = { ice: p, sleet: .15 * p, slush: .55, wet: .9, snow: 0 }[G];
  if (c.sleeves) { c.iceM.opacity = .52 * ss(0, .3, p); c.sleeves.forEach(m => m.visible = p > .01); c.icAt.forEach(([x, y, z, l, r], i) => { const k = l * r * p; k > .004 ? m4.compose(v3.set(x, y, z), qa.identity(), sc.set(.5 + .6 * p, k, .5 + .6 * p)) : m4.makeScale(0, 0, 0); c.icicles.setMatrixAt(i, m4); }); c.icicles.instanceMatrix.needsUpdate = true; }
  if (c.grains) c.grains.count = Math.floor(c.grains.instanceMatrix.count * p);
  if (c.snow) { const h = .34 * p; c.snow.visible = c.edge.visible = p > .02; c.snow.scale.y = Math.max(h, .001); c.edge.scale.y = Math.max(h * .8, .001); c.edge.position.y = h * .42; }
}
function drawHero(c, t) {
  const H = c.hero, { d } = c, on = t > 3.2, after = t - H.t1;
  H.items.forEach((h, i) => {
    const y = heroY(h, H, t), M = h.melts ? meltAt(d, y) : (c.key === 'mix' ? .28 * meltAt(d, y) : 0), F = h.melts ? freezeAt(d, y) : 0;
    let S0 = mix(.62, .2, ss(3.4, .5, y)) * ss(3.2, 4.4, t), x = d.heroX + h.dx * mix(1, .75, ss(3.4, .5, y)) + Math.sin(t * 1.3 + i * 2) * .22 * (1 - M) * ss(1, 3, y - d.land), yy = y, z = d.heroZ, sq = 1;
    const core = c.key === 'sleet' ? .26 : 0;
    h.uR.value = Math.max(core, 1 - .97 * M); h.flake.visible = M < .97 || core > 0; const fs = c.key === 'sleet' ? mix(1, .85, M) : 1; h.flake.scale.set(fs, fs, fs * (1 + M * .8));
    h.flake.rotation.set(-.35 + .5 * Math.sin(t * .9 + i), .55 * Math.sin(t * .7 + 1 + i), t * .35);
    const b = mix(.12, .52, ss(.05, .95, M)); h.blob.visible = M > .03; icy(h, H, F);
    const wob = .035 * Math.sin(t * 9) * M * (1 - F), fl = .1 * M * (1 - F); h.blob.scale.set(b * (1 + fl + wob), b * (1 - fl - wob), b * (1 + fl + wob)); h.blob.rotation.set(F * t * 1.1, 0, F * t * .8);
    h.blobM.color.setHex(0x1f7dff).lerp(new T.Color(0xf4f9ff), F); h.blobM.emissive.setHex(0x1974ff).lerp(new T.Color(0xbcd9ff), F); h.blobM.roughness = mix(.03, .3, F); h.blobM.opacity = mix(.45 + .43 * M, .95, F);
    h.grp.visible = on;
    if (after > 0) {
      if (d.ground === 'ice' || (h.melts && (d.ground === 'wet' || d.ground === 'slush'))) h.grp.visible = after < .04;
      else if (d.ground === 'sleet') { const B = [[0, .55, .62], [.55, .97, .3], [.97, 1.25, .11]]; for (const [a, e, q] of B) if (after > a && after < e) { const k = (after - a) / (e - a); yy = d.land + 4 * k * (1 - k) * q; } x += .75 * ss(-1.2, 1.3, after) - .75 * ss(-1.2, 1.3, 0); h.blob.rotation.set(H.t1 * 1.1 + 5 * ss(-.2, 1.3, after), 0, H.t1 * .8 - 6 * ss(-.2, 1.3, after)); }
      else { const k = ss(0, .7, after); h.flake.rotation.set(mix(h.flake.rotation.x, -1.35, k), mix(h.flake.rotation.y, 0, k), H.t1 * .35); }
    }
    h.grp.position.set(x, yy, z); h.grp.scale.setScalar(Math.max(S0 * sq, 1e-4)); if (i === 0) { H.x = x; H.y = yy; H.landX = d.heroX + h.dx * .75; }
  });
  const wet = (d.ground === 'wet' || d.ground === 'slush') && after > 0;
  H.rings.forEach((r, i) => { const k = (after - i * .22) / 1.5; r.visible = wet && k > 0 && k < 1; if (r.visible) { r.position.set(H.landX, .045 + i * .002, d.heroZ); r.scale.setScalar(.06 + .75 * Math.sqrt(k)); r.material.opacity = .85 * (1 - k); } });
  H.splash.visible = after > 0 && after < .7 && d.ground !== 'snow' && d.ground !== 'sleet';
  if (H.splash.visible) { for (let i = 0; i < 18; i++) { const a = i / 18 * 6.283 + i * .3, vv = .45 + .5 * frac(i * .618), y = d.land + (1.5 + 1.1 * frac(i * .37)) * after - 5.4 * after * after; y > (d.ground === 'ice' ? .1 : .03) ? m4.compose(v3.set(H.landX + Math.cos(a) * vv * after, y, d.heroZ + Math.sin(a) * vv * after), qa.identity(), sc.setScalar(.03 * (1 - after * .8) * (.7 + .6 * frac(i * .77)))) : m4.makeScale(0, 0, 0); H.splash.setMatrixAt(i, m4); } H.splash.instanceMatrix.needsUpdate = true; }
  if (H.glob) { const k = ss(0, .55, after); H.glob.visible = after > 0; H.glob.position.set(H.landX, d.land - .035 * k, d.heroZ); H.glob.scale.set(mix(.1, .3, k), mix(.1, .085, k), mix(.1, .085, k)); }
}
/* camera: whole sky -> ride down with the flake -> close-up at the ground -> whole sky */
function camera(c, t, yaw) {
  const H = c.hero, { d } = c, a = .16 * Math.sin(2 * PI * t / LOOP) + yaw;
  const wp = V(Math.sin(a) * 33.5 + .3, 8.2, Math.cos(a) * 33.5), wl = V(.3, 6.1, 0);
  const y = heroY(H.items[H.n - 1], H, Math.min(t, H.t1)), yb = heroY(H.items[0], H, Math.min(t, H.t1)), yy = H.n > 1 ? Math.max(y, yb) * .5 + Math.min(y, yb) * .5 : y;
  const gap = Math.abs(y - yb), near = ss(3.6, .4, yy), dist = mix(5.6, 3.5, near) + gap * 1.5, fa = -.35 + .7 * ss(H.t0, H.t1 + 3, t) + yaw, up = mix(.35, d.ground === 'ice' ? .12 : .85, near);
  const fl = V(d.heroX, Math.max(yy, .12) + mix(0, .2, near), d.heroZ), fp = V(d.heroX + Math.sin(fa) * dist, Math.max(yy + up, .8), d.heroZ + Math.cos(fa) * dist);
  const k = ss(3.4, 5.4, t) * (1 - ss(16.6, 18.7, t));
  cam.position.lerpVectors(wp, fp, k); cam.lookAt(wl.lerp(fl, k)); return k;
}

function clear() {
  if (scene) scene.traverse(o => { if (o.geometry && !Object.values(shared).includes(o.geometry)) o.geometry.dispose(); for (const m of [].concat(o.material || [])) { if (m.map && !puffs.includes(m.map)) m.map.dispose(); m.dispose(); } if (o.isInstancedMesh) o.dispose(); });
  col = [];
}
function load(key) {
  clear(); scene = new T.Scene(); scene.background = shared.sky; S = key;
  scene.add(new T.HemisphereLight(0xdcebff, 0x5b6250, 1.25));
  const sun = new T.DirectionalLight(0xfff4e2, 1.9); sun.position.set(-9, 17, 13); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -15, right: 15, top: 11, bottom: -9, near: 1, far: 50 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = .02; scene.add(sun);
  if (key === 'all') { ORDER.forEach((k, i) => build(k, { W: 5, D: 4.6, x0: (i - 2) * 5.5, n: 46, loop: LOOP_ALL, seed: 5 + i })); cam.clearViewOffset(); }
  else { build(key, { W: 22, D: 9, full: true, n: 230, loop: LOOP }); cam.setViewOffset(1920, 922, 178, 0, 1920, 922); }
  cam.updateProjectionMatrix();
}
function draw(t, yaw = 0) {
  if (S === 'all') { const a = .15 * Math.sin(2 * PI * t / LOOP_ALL) + yaw; cam.position.set(Math.sin(a) * 32, 8.6, Math.cos(a) * 32); cam.lookAt(0, 5.75, 0); cam.updateMatrixWorld(); col.forEach(c => drawColumn(c, t, LOOP_ALL, 1)); R3.render(scene, cam); return { t }; }
  const c = col[0], k = camera(c, t, yaw); cam.updateMatrixWorld();
  drawColumn(c, t, LOOP, mix(ss(1, 13.5, t) * .42, 1, ss(13.8, 17.8, t))); drawHero(c, t);
  c.air.forEach(([m, o, q]) => { m.opacity = o * mix(1, q, k); }); R3.render(scene, cam);
  const h = c.hero, on = t > 4.2 && t < 17.4, y = heroY(h.items[0], h, t), q = c.d.capY, s = !on ? -1 : t > h.t1 - .05 ? 3 : y > q[0] ? 0 : y > q[1] ? 1 : 2;
  return { t, y: t < h.t0 ? null : y, stage: s, on };
}
return { TYPES, ORDER, LOOP, LOOP_ALL, TOP, init, load, draw, size(w) { R3.setPixelRatio(1); R3.setSize(Math.round(w), Math.round(w * 922 / 1920), false); }, get key() { return S; }, len: () => S === 'all' ? LOOP_ALL : LOOP };
})();
