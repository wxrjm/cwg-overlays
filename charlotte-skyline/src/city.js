// Uptown Charlotte in metres. x runs northeast along Tryon Street, z runs southeast (toward the camera), y is up.
// Tower heights and most positions are the published ones; shapes are simplified from the real buildings.
const City = (() => {
  const V = [];                                          // pos3 normal3 uv2 color3 mat1 seed1  (13 floats per vertex)
  const LAT0 = 35.2262, LON0 = -80.8445;
  const geo = (lat, lon) => { const E = (lon - LON0) * 90930, N = (lat - LAT0) * 110940; return [(E + N) / Math.SQRT2, (E - N) / Math.SQRT2] };
  const dirXZ = (E, N) => [(E + N) / Math.SQRT2, (E - N) / Math.SQRT2];
  let sd = 7; const R = () => (sd = (sd * 16807) % 2147483647) / 2147483647;
  const M = { SOLID: 0, GLASS: 1, PUNCH: 2, CROWN: 3, RIB: 4, GROUND: 5, ROAD: 6, BEACON: 7 };
  const hex = h => [1, 3, 5].map(i => Math.pow(parseInt(h.slice(i, i + 2), 16) / 255, 2.2));
  const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]], crs = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]],
    nrm = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l) };
  function vert(p, n, uv, c, m, s) { V.push(p[0], p[1], p[2], n[0], n[1], n[2], uv[0], uv[1], c[0], c[1], c[2], m, s) }
  function tri(a, b, c, col, m, s, n, ua, ub, uc) { n = n || nrm(crs(sub(b, a), sub(c, a))); vert(a, n, ua || [0, 0], col, m, s); vert(b, n, ub || [0, 0], col, m, s); vert(c, n, uc || [0, 0], col, m, s) }
  // footprints, listed so that walls face outward
  const rect = (w, d) => [[-w / 2, -d / 2], [-w / 2, d / 2], [w / 2, d / 2], [w / 2, -d / 2]];
  const cham = (w, d, c) => [[-w / 2, -d / 2 + c], [-w / 2, d / 2 - c], [-w / 2 + c, d / 2], [w / 2 - c, d / 2], [w / 2, d / 2 - c], [w / 2, -d / 2 + c], [w / 2 - c, -d / 2], [-w / 2 + c, -d / 2]];
  const oval = (w, d, n = 20) => Array.from({ length: n }, (_, i) => { const a = -Math.PI / 2 - i * 2 * Math.PI / n; return [Math.cos(a) * w / 2, -Math.sin(a) * d / 2 * -1] }).reverse().map(p => [p[0], p[1]]);
  const bow = (w, b, n = 5) => { const P = [], c = [[-1, -1], [-1, 1], [1, 1], [1, -1]]; for (let s = 0; s < 4; s++) for (let i = 0; i < n; i++) { const A = c[s], B = c[(s + 1) % 4], t = i / n, k = b * 4 * t * (1 - t), nx = -(B[1] - A[1]) / 2 * -1, nz = (B[0] - A[0]) / 2; const mx = (A[0] + B[0]) / 2, mz = (A[1] + B[1]) / 2; P.push([(A[0] + (B[0] - A[0]) * t) * w / 2 + mx * k, (A[1] + (B[1] - A[1]) * t) * w / 2 + mz * k]) } return P };
  const ccw = P => { let a = 0; P.forEach((p, i) => { const q = P[(i + 1) % P.length]; a += p[0] * q[1] - q[0] * p[1] }); return a > 0 ? P.slice().reverse() : P };
  class B {                                              // one building; every part shares a position, rotation and seed
    constructor(x, z, rot = 0) { this.x = x; this.z = z; this.c = Math.cos(rot); this.s = Math.sin(rot); this.seed = Math.floor(R() * 997) + 1 }
    w(p, y) { return [this.x + p[0] * this.c - p[1] * this.s, y, this.z + p[0] * this.s + p[1] * this.c] }
    // walls from footprint P at y0 to footprint Q at y1 (a number, or one height per corner), then a roof
    up(P, y0, Q, y1, col, m, o = {}) {
      P = ccw(P); Q = Q ? ccw(Q) : P; const n = P.length, H = Array.isArray(y1) ? y1 : P.map(() => y1), c = hex(col); let u = 0;
      for (let i = 0; i < n; i++) { const j = (i + 1) % n, L = Math.hypot(P[j][0] - P[i][0], P[j][1] - P[i][1]);
        const a = this.w(P[i], y0), b = this.w(P[j], y0), e = this.w(Q[j], H[j]), f = this.w(Q[i], H[i]);
        const N = nrm(crs(sub(b, a), sub(f, a))); let N2 = N;
        const mx = (P[i][0] + P[j][0]) / 2, mz = (P[i][1] + P[j][1]) / 2, out = this.w([mx, mz], 0); if (N[0] * (out[0] - this.x) + N[2] * (out[2] - this.z) < 0) N2 = N.map(v => -v);
        tri(a, b, e, c, m, this.seed, N2, [u, y0], [u + L, y0], [u + L, H[j]]); tri(a, e, f, c, m, this.seed, N2, [u, y0], [u + L, H[j]], [u, H[i]]); u += L }
      if (!o.open) { const r = hex(o.roof || '#6d6f72'), k = this.w([Q.reduce((s, p) => s + p[0], 0) / n, Q.reduce((s, p) => s + p[1], 0) / n], H.reduce((s, v) => s + v, 0) / n);
        for (let i = 0; i < n; i++) { const j = (i + 1) % n, a = this.w(Q[i], H[i]), b = this.w(Q[j], H[j]); let N = nrm(crs(sub(b, a), sub(k, a))); if (N[1] < 0) N = N.map(v => -v); tri(a, b, k, r, o.rm ?? M.SOLID, this.seed, N) } }
      return this }
    box(w, d, y0, y1, col, m, o) { return this.up(rect(w, d), y0, null, y1, col, m, o) }
    // a front-view outline (x, y) pushed through depth z0..z1
    slab(S, z0, z1, col, m) { const c = hex(col), n = S.length; let cx = 0, cy = 0; S.forEach(p => { cx += p[0] / n; cy += p[1] / n });
      for (const [z, sg] of [[z1, 1], [z0, -1]]) { const N = nrm(sub(this.w([0, sg], 0), this.w([0, 0], 0))); for (let i = 1; i < n - 1; i++)tri(this.w([S[0][0], z], S[0][1]), this.w([S[i][0], z], S[i][1]), this.w([S[i + 1][0], z], S[i + 1][1]), c, m, this.seed, N, S[0], S[i], S[i + 1]) }
      for (let i = 0; i < n; i++) { const p = S[i], q = S[(i + 1) % n]; let nx = q[1] - p[1], ny = p[0] - q[0]; if (nx * ((p[0] + q[0]) / 2 - cx) + ny * ((p[1] + q[1]) / 2 - cy) < 0) { nx = -nx; ny = -ny } const l = Math.hypot(nx, ny) || 1, N = [nx / l * this.c, ny / l, nx / l * this.s];
        const a = this.w([p[0], z0], p[1]), b = this.w([p[0], z1], p[1]), e = this.w([q[0], z1], q[1]), f = this.w([q[0], z0], q[1]); tri(a, b, e, c, m, this.seed, N, [z0, p[1]], [z1, p[1]], [z1, q[1]]); tri(a, e, f, c, m, this.seed, N, [z0, p[1]], [z1, q[1]], [z0, q[1]]) }
      return this }
    beacon(y, x = 0, z = 0) { const b = new B(...[this.w([x, z], 0)].map(p => [p[0], p[2]])[0]); b.seed = this.seed; b.box(2.6, 2.6, y, y + 3, '#ff2010', M.BEACON); return this }
    mast(y0, y1, w = 1.4) { return this.up(rect(w, w), y0, rect(.3, .3), y1, '#c9ced4', M.SOLID) }
  }
  const sc = (P, k, kz = k) => P.map(p => [p[0] * k, p[1] * kz]);
  const spots = [];
  const at = (lat, lon, r, rot = 0) => { const [x, z] = geo(lat, lon); spots.push([x, z, r]); return new B(x, z, rot) };

  // --- landmarks ---
  { // Bank of America Corporate Center, 265 m: bowed granite shaft, setbacks, lit crown of rods
    const b = at(35.227306, -80.842111, 46), P = bow(43, .075), c = '#c9b9a6';
    b.box(66, 62, 0, 24, '#bcae9d', M.PUNCH).up(P, 24, null, 158, c, M.RIB).up(sc(P, .92), 158, null, 194, c, M.RIB).up(sc(P, .82), 194, null, 217, c, M.RIB).up(sc(P, .69), 217, null, 232, c, M.RIB);
    for (const [k, y0, y1, n] of [[.80, 194, 223, 9], [.67, 217, 239, 8], [.52, 230, 250, 7], [.36, 236, 259, 5], [.2, 240, 265, 3]]) {
      const w = 43 * k; for (let s = 0; s < 4; s++)for (let i = 0; i < n; i++) { const t = (i / n - .5) * w, e = w / 2 * (1 + .1 * (1 - 4 * (i / n - .5) ** 2)), q = [[t, e], [e, -t], [-t, -e], [-e, t]][s], a = b.w(q, 0), r = new B(a[0], a[2]); r.seed = b.seed; r.up(rect(1.3, 1.3), y0, rect(.7, .7), y1, '#e9eef5', M.CROWN) } }
    b.up(sc(P, .5), 232, sc(P, .3), 248, '#dfe6ee', M.CROWN).beacon(264);
  }
  { // 550 South Tryon, 240 m: glass blade with the open handle at the top
    const b = at(35.22389, -80.848528, 44), c = '#b9c8d4', g = '#8fa9bd';
    b.box(74, 50, 0, 22, '#c9c6bf', M.PUNCH).box(54, 36, 22, 138, c, M.GLASS);
    b.slab([[-27, 138], [-5, 138], [-19, 231], [-27, 231]], -18, 18, c, M.GLASS).slab([[27, 138], [27, 231], [19, 231], [5, 138]], -18, 18, c, M.GLASS);
    b.slab([[-5, 138], [5, 138], [15, 205], [-15, 205]], -9, 9, g, M.GLASS).slab([[-27, 230], [27, 230], [27, 240], [-27, 240]], -18, 18, '#e8eef4', M.CROWN);
    b.slab([[-6, 138], [-4.4, 138], [-18.2, 231], [-19.8, 231]], 17.8, 18.6, '#ffffff', M.CROWN).slab([[4.4, 138], [6, 138], [19.8, 231], [18.2, 231]], 17.8, 18.6, '#ffffff', M.CROWN).beacon(240, -25).beacon(240, 25);
  }
  { // Truist Center, 201 m: narrow waist that flares out toward the top
    const b = at(35.227556, -80.840806, 40), P = cham(40, 40, 5), c = '#a9b7bd', s = '#cbbfae';
    b.box(60, 56, 0, 20, s, M.PUNCH).up(sc(P, .94), 20, null, 62, s, M.PUNCH).up(sc(P, .86), 62, sc(P, .88), 120, c, M.RIB).up(sc(P, .92), 120, sc(P, .96), 152, c, M.RIB).up(sc(P, 1.0), 152, sc(P, 1.1), 184, c, M.RIB).up(sc(P, .8), 184, sc(P, .74), 192, '#dfe8ef', M.CROWN).up(sc(P, .5), 192, sc(P, .4), 201, '#dfe8ef', M.CROWN).beacon(201);
  }
  { const b = at(35.2232, -80.8497, 40, .06); b.box(70, 60, 0, 26, '#8d99a3', M.GLASS).up(cham(56, 38, 3), 26, null, [188, 188, 188, 193, 193, 193, 193, 188], '#7f9db4', M.GLASS).beacon(191) }   // Bank of America Tower
  { const b = at(35.2235, -80.8472, 40); b.box(68, 58, 0, 24, '#9aa7b0', M.GLASS).up(rect(50, 44), 24, null, 150, '#86a6b8', M.GLASS).up(rect(50, 44), 150, [[-22, -20], [-25, 22], [25, 22], [21, -18]], [172, 180, 192, 184], '#a3c0cf', M.GLASS).beacon(190, 20, 14) } // Duke Energy Plaza
  { // 301 South College, 179 m: arched top
    const b = at(35.223861, -80.844528, 40), c = '#8f8378', arc = (r, y, n = 14) => Array.from({ length: n + 1 }, (_, i) => [r * Math.cos(Math.PI * i / n), y + r * Math.sin(Math.PI * i / n)]);
    b.box(62, 58, 0, 20, '#a3968a', M.PUNCH).box(46, 46, 20, 136, c, M.RIB).box(34, 50, 20, 148, '#6f8796', M.GLASS).slab([...arc(17, 152), [-17, 136], [17, 136]], -23, 23, '#7f97a6', M.GLASS).slab([...arc(23, 136), [-23, 120], [23, 120]], -16, 16, c, M.RIB).slab([...arc(9, 170)], -10, 10, '#d8e2ea', M.CROWN).beacon(179);
  }
  { const b = at(35.231, -80.844806, 26, .5); b.up(oval(40, 24), 0, null, 162, '#cfd9df', M.PUNCH).up(oval(37, 21), 162, oval(30, 15), 176, '#e6edf2', M.CROWN).beacon(176) }                      // The Vue
  { const b = at(35.2188, -80.8535, 34); b.box(60, 50, 0, 24, '#a7a59e', M.PUNCH).box(44, 38, 24, 160, '#9db4c2', M.GLASS).box(38, 32, 160, 169, '#dbe4ea', M.CROWN).beacon(169) }                       // Queensbridge Collective
  { const b = at(35.226611, -80.843278, 36), P = [[-29, -20], [-23, 20], [29, 20], [23, -20]]; b.box(62, 54, 0, 14, '#5b6570', M.GLASS).up(P, 14, null, 153, '#3e5a72', M.GLASS).beacon(153, 20, 14) }    // One South
  { const b = at(35.226472, -80.840667, 34); b.box(60, 50, 0, 20, '#aeb4b6', M.PUNCH).box(48, 38, 20, 140, '#93b1c0', M.GLASS).box(40, 30, 140, 148, '#a9c2cf', M.GLASS).beacon(148) }
  { const b = at(35.226, -80.846194, 32); b.box(52, 46, 0, 18, '#b9ad9c', M.PUNCH).box(44, 36, 18, 128, '#8aa4b4', M.GLASS).box(38, 30, 128, 141, '#d9e3ea', M.CROWN) }
  { const b = at(35.227389, -80.844056, 32), c = '#b8a796'; b.box(50, 46, 0, 40, c, M.PUNCH).box(40, 38, 40, 108, c, M.RIB).box(32, 30, 108, 122, c, M.RIB).up(rect(32, 30), 122, rect(5, 5), 141, '#6e9488', M.SOLID).beacon(141) }   // 121 West Trade
  { const b = at(35.22444, -80.846306, 32), c = '#c3b6a5'; b.box(48, 42, 0, 104, c, M.PUNCH).box(38, 34, 104, 124, c, M.RIB).box(26, 24, 124, 140, '#d5dde2', M.CROWN) }
  { const b = at(35.22475, -80.84861, 24); b.box(40, 22, 0, 136, '#d5d3cc', M.PUNCH) }
  { const b = at(35.22861, -80.841806, 32), c = '#b3bcc0'; b.box(50, 44, 0, 96, c, M.RIB).box(40, 36, 96, 114, c, M.RIB).up(rect(40, 36), 114, rect(10, 8), 136, '#7fa09c', M.SOLID).beacon(136) }          // 201 North Tryon
  { const b = at(35.22525, -80.845222, 32); b.box(52, 34, 0, 132, '#6b5a4c', M.RIB) }
  { const b = at(35.229083, -80.842306, 22); b.box(34, 26, 0, 130, '#d9d6cf', M.PUNCH) }
  { const b = at(35.224944, -80.847111, 28); b.box(38, 38, 0, 130, '#cfcdc6', M.RIB) }
  { const b = at(35.2285, -80.845333, 28), c = '#c2b29d'; b.box(46, 40, 0, 82, c, M.PUNCH).box(34, 30, 82, 96, c, M.RIB).up(rect(34, 30), 96, rect(7, 7), 111, '#5f8c7c', M.SOLID).mast(111, 120, 2.2) }     // Carillon
  { const b = at(35.224889, -80.843306, 30); b.up(cham(50, 38, 8), 0, null, 108, '#7896a8', M.GLASS).up(cham(38, 28, 7), 108, null, 118, '#7896a8', M.GLASS) }
  for (const [la, lo, w, d, h, c, m] of [
    [35.2293, -80.8385, 38, 28, 117, '#cdd3d6', 2], [35.2224, -80.8484, 44, 38, 115, '#8ea8b8', 1], [35.2272, -80.8497, 40, 32, 113, '#a9b8c0', 1], [35.225972, -80.848083, 34, 26, 103, '#c9b8a5', 2], [35.227417, -80.846917, 36, 26, 103, '#c7cdd0', 2],
    [35.2225, -80.8520, 46, 36, 101, '#8fa9b8', 1], [35.231083, -80.838139, 46, 36, 100, '#a89c90', 4], [35.229, -80.845694, 30, 28, 99, '#d3d6d6', 2], [35.226861, -80.84425, 36, 32, 98, '#8c7f74', 4], [35.2232, -80.8509, 36, 28, 97, '#c5cbd0', 2],
    [35.2206, -80.8446, 48, 36, 85, '#8ba3b1', 1], [35.2218, -80.8463, 54, 24, 91, '#c4b7a4', 2], [35.2221, -80.8428, 34, 28, 80, '#d6d3cb', 2], [35.2257, -80.8425, 44, 34, 91, '#97a3a8', 1], [35.2243, -80.8420, 60, 26, 72, '#bfb09c', 2], [35.2303, -80.8405, 38, 30, 76, '#b9a996', 2]]) {
    const b = at(la, lo, Math.max(w, d) * .75), k = R(); b.box(w, d, 0, h, c, m); if (k > .35) b.box(w * .6, d * .6, h, h + 5, '#8b8f92', M.SOLID); if (h > 98) b.beacon(h + 5) }
  { const [x, z] = geo(35.2251, -80.8392); spots.push([x, z, 80]); new B(x, z).up(oval(128, 104, 28), 0, null, 26, '#b7a692', M.PUNCH).up(oval(122, 98, 28), 26, oval(80, 60, 28), 35, '#d5d8da', M.SOLID) }                     // Spectrum Center
  { const [x, z] = geo(35.2209, -80.8437); spots.push([x, z, 50]); new B(x, z).up(oval(86, 52, 24), 0, oval(94, 60, 24), 20, '#d8dee2', M.GLASS) }

  // --- the freeway loop in front of Uptown ---
  const way = (P, n = 90) => { const o = []; for (let i = 0; i < P.length - 1; i++) { const p = [P[Math.max(0, i - 1)], P[i], P[i + 1], P[Math.min(P.length - 1, i + 2)]], k = Math.round(n / (P.length - 1)); for (let j = 0; j < k; j++) { const t = j / k; o.push([0, 1, 2].map(a => { const [q0, q1, q2, q3] = p.map(v => v[a]); return .5 * (2 * q1 + (q2 - q0) * t + (2 * q0 - 5 * q1 + 4 * q2 - q3) * t * t + (3 * q1 - q0 - 3 * q2 + q3) * t * t * t) })) } } o.push(P[P.length - 1]); return o };
  const roads = [];
  function road(P, w, col = '#6a6c6f') {
    const L = way(P); roads.push([L, w]); let s = 0; const c = hex(col), sd = roads.length * 31;
    for (let i = 0; i < L.length - 1; i++) { const a = L[i], b = L[i + 1], pr = L[Math.max(0, i - 1)], nx = L[Math.min(L.length - 1, i + 2)], side = (p, q) => { const dx = q[0] - p[0], dz = q[2] - p[2], l = Math.hypot(dx, dz) || 1; return [-dz / l * w / 2, dx / l * w / 2] }, u = side(pr, b), v = side(a, nx), len = Math.hypot(b[0] - a[0], b[2] - a[2]);
      const A = [a[0] - u[0], a[1], a[2] - u[1]], A2 = [a[0] + u[0], a[1], a[2] + u[1]], C = [b[0] - v[0], b[1], b[2] - v[1]], C2 = [b[0] + v[0], b[1], b[2] + v[1]], N = [0, 1, 0];
      tri(A, A2, C2, c, M.ROAD, sd, N, [-w / 2, s], [w / 2, s], [w / 2, s + len]); tri(A, C2, C, c, M.ROAD, sd, N, [-w / 2, s], [w / 2, s + len], [-w / 2, s + len]);
      if (a[1] > 2.5) { const k = hex('#a9a69f'); for (const [p, q, sg] of [[A, C, -1], [A2, C2, 1]]) { const NN = nrm([sg * u[0], 0, sg * u[1]]), dn = (r, h) => [r[0], r[1] + h, r[2]]; tri(dn(p, -2.2), dn(q, -2.2), dn(q, 1), k, 0, 0, NN); tri(dn(p, -2.2), dn(q, 1), dn(p, 1), k, 0, 0, NN) } if (i % 6 === 3) new B(a[0], a[2]).box(3, 3, 0, a[1] - 2, '#96938c', 0) }
      s += len } }
  road([[-1500, 1, -60], [-1061, 1, 226], [-557, 1, 493], [-190, 1.5, 700], [153, 2, 812], [480, 2, 790], [802, 1, 677], [1200, 1, 330], [1500, 1, 0]], 40);
  road([[-420, 1, 1150], [-250, 5, 940], [-60, 9, 800], [60, 9, 640], [90, 4, 470], [95, 1, 330]], 15);
  road([[420, 1, 1330], [330, 1, 1060], [300, 7, 880], [235, 9, 740], [180, 5, 560], [175, 1, 400]], 17);
  road([[-1300, .6, 1010], [-800, .6, 990], [-330, .6, 1010], [150, .6, 1090], [700, .6, 1120], [1400, .6, 1080]], 14);
  const nearRoad = (x, z, m) => roads.some(([L, w]) => L.some(p => Math.hypot(p[0] - x, p[2] - z) < w / 2 + m));

  // --- everything else: mid-rises inside the loop, low buildings outside, tree canopy ---
  const pal = ['#b9a894', '#c9c3b7', '#a37f6a', '#8f9aa0', '#d2cec4', '#9b8876', '#7f8f99', '#b4b8b8', '#94604c'];
  const taken = []; const clash = (x, z, r) => spots.some(s => Math.hypot(s[0] - x, s[1] - z) < s[2] + r) || taken.some(s => Math.hypot(s[0] - x, s[1] - z) < s[2] + r) || nearRoad(x, z, r * .8);
  for (let i = 0; i < 2600; i++) {
    const inner = i < 700, x = inner ? (R() - .5) * 1700 - 50 : (R() - .5) * 4200, z = inner ? (R() - .5) * 1050 : R() * 2700 - 1700; if (z > 1080) continue;
    const c = Math.exp(-(((x + 80) / 620) ** 2 + (z / 330) ** 2)), w = 20 + R() * 34, d = 18 + R() * 28, r = Math.max(w, d) * .62; if (clash(x, z, r)) continue; if (!inner && R() > .45) continue;
    const h = inner ? 9 + R() * R() * 34 + c * R() * 62 : 5 + R() * R() * (z < 500 ? 26 : 15), b = new B(x, z, (R() < .12 ? R() : 0)); taken.push([x, z, r]);
    b.box(w, d, 0, h, pal[Math.floor(R() * pal.length)], [2, 2, 1, 4][Math.floor(R() * 4)]); if (h > 24 && R() > .5) b.box(w * .4, d * .4, h, h + 4, '#8a8d90', 0) }
  const g = hex('#6a7355'); { const S = 26000, n = 26; for (let i = 0; i < n; i++)for (let j = 0; j < n; j++) { const f = k => { const t = k / n * 2 - 1; return Math.sign(t) * Math.pow(Math.abs(t), 2.6) * S }, x0 = f(i), x1 = f(i + 1), z0 = f(j), z1 = f(j + 1); tri([x0, 0, z0], [x0, 0, z1], [x1, 0, z1], g, M.GROUND, 0, [0, 1, 0], [x0, z0], [x0, z1], [x1, z1]); tri([x0, 0, z0], [x1, 0, z1], [x1, 0, z0], g, M.GROUND, 0, [0, 1, 0], [x0, z0], [x1, z1], [x1, z0]) } }

  const T = [];                                          // trees: x, z, height, random
  const cam0 = [-375, 1400];
  for (let i = 0; i < 26000 && T.length < 4 * 5200; i++) {
    const near = i % 3 === 0, x = near ? (R() - .5) * 1700 - 200 : (R() - .5) * 4600, z = near ? 560 + R() * 640 : 1250 - R() * 3300, core = Math.abs(x + 60) < 640 && Math.abs(z) < 330;
    if (core && R() > .16) continue; if (Math.hypot(x - cam0[0], z - cam0[1]) < 190) continue; if (Math.sin(x * .011 + 1.3) * Math.cos(z * .013) + R() * 1.5 < .35) continue;
    if (clash(x, z, 5) || nearRoad(x, z, 7)) continue; T.push(x, z, 8 + R() * 11, R()) }
  // low-poly crown: a once-divided octahedron, pushed around in the shader
  const K = []; { const o = [[1, 0, 0], [0, 1, 0], [0, 0, 1], [-1, 0, 0], [0, -1, 0], [0, 0, -1]], F = [[0, 1, 2], [2, 1, 3], [3, 1, 5], [5, 1, 0], [2, 4, 0], [3, 4, 2], [5, 4, 3], [0, 4, 5]], mid = (a, b) => nrm([a[0] + b[0], a[1] + b[1], a[2] + b[2]]);
    for (const f of F) { const [a, b, c] = f.map(i => o[i]), ab = mid(a, b), bc = mid(b, c), ca = mid(c, a); for (const t of [[a, ab, ca], [ab, b, bc], [ca, bc, c], [ab, bc, ca]]) t.forEach(p => K.push(...p)) } }
  return { verts: new Float32Array(V), trees: new Float32Array(T), crown: new Float32Array(K), dirXZ, LAT0, LON0 };
})();
