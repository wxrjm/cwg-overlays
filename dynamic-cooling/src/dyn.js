/* Dynamic cooling scene. build.py drops this inside the precip engine, so it uses the same block of air, cloud, flakes and ground.
   Lift cools the whole column, the freezing level sinks to the ground, and rain turns to snow. */
const DYN = 20;
TYPES.dyn = { title: 'DYNAMIC COOLING: RAIN TO SNOW', layers: [], melt: [4, 1.9], ground: 'snow', heroX: 999, heroZ: 2.75, land: .1, prof: [[0, 36], [TOP, 24]] };
const dynCool = t => ss(6, 13.6, t), dynLift = t => ss(4.2, 6.2, t) * (1 - ss(17.2, 19, t));
const dynTemp = (h, t) => 36 - h - dynCool(t) * mix(5, 8, ss(0, 7, h));
function dynLevel(t) { let a = -3, b = TOP; for (let i = 0; i < 30; i++) { const m = (a + b) / 2; (m < 0 ? dynTemp(0, t) - m : dynTemp(m, t)) > 32 ? a = m : b = m; } return a; }
function dynLoad() {
  clear(); scene = new T.Scene(); scene.background = shared.sky; S = 'dyn';
  scene.add(new T.HemisphereLight(0xdcebff, 0x5b6250, 1.25));
  const sun = new T.DirectionalLight(0xfff4e2, 1.9); sun.position.set(-9, 17, 13); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -15, right: 15, top: 11, bottom: -9, near: 1, far: 50 }); sun.shadow.bias = -.0006; sun.shadow.normalBias = .02; scene.add(sun);
  const W = 22, D = 9, c = build('dyn', { W, D, full: true, n: 560, loop: DYN });
  c.hero.items.forEach(h => h.grp.visible = false); c.hero.splash.visible = false; c.hero.rings.forEach(r => r.visible = false);
  c.parts.forEach((q, i) => { q.s0 = q.s * 1.12; q.thr = i / c.parts.length; q.rain = q.t; q.snow = c.tab[0]; q.t = { y: k => mix(q.rain.y(k), q.snow.y(k), c.cool) }; });
  c.dr.geometry = shared.drop.clone().scale(1.35, 1.75, 1.35); c.dr.material.color.setHex(0x1f86ff); c.dr.material.emissive.setHex(0x1a7bff); c.dr.material.emissiveIntensity = .6; c.dr.material.envMapIntensity = .6; c.dr.renderOrder = 22;   /* rain has to read against the warm layer */
  c.box = [COLD, WARM].map((color, w) => {
    const G = new T.BoxGeometry(W, 1, D), q = { all: [] };
    for (const [side, op, ro] of [[T.BackSide, w ? .66 : .3, 1], [T.FrontSide, w ? .16 : .09, 20]]) {
      const mk = o => new T.MeshBasicMaterial({ color, transparent: true, opacity: o, side, depthWrite: false, toneMapped: false }), wall = mk(op), flat = mk(Math.min(op, .2));
      const m = new T.Mesh(G, [wall, wall, flat, flat, wall, wall]); m.renderOrder = ro; c.g.add(m); q.all.push(m);
    }
    const e = new T.LineSegments(new T.EdgesGeometry(G), new T.LineBasicMaterial({ color: w ? 0xffb39e : 0xb9d8ff, transparent: true, opacity: .75, toneMapped: false })); e.renderOrder = 21; c.g.add(e); q.all.push(e);
    q.t = textPlane(w ? 'ABOVE FREEZING' : 'BELOW FREEZING', 1.12, '#ffffff'); q.t.position.set(-W / 2 + .3 + 1.12 * 4, 0, D / 2 + .02); c.g.add(q.t); return q;
  });
  /* lift arrows: grow (expand) and go from warm to cold on the way up */
  const s = new T.Shape(); [[-.42, -1.1], [.42, -1.1], [.42, .1], [.98, .1], [0, 1.25], [-.98, .1], [-.42, .1]].forEach((p, i) => i ? s.lineTo(...p) : s.moveTo(...p));
  const face = new T.ShapeGeometry(s), rim = new T.ExtrudeGeometry(s, { depth: .01, bevelEnabled: true, bevelSize: .13, bevelThickness: .01, bevelSegments: 1 });
  c.arrows = [];
  [-1.2, 2.2, 5.6, 9].forEach((x, i) => { for (let k = 0; k < 2; k++) {
    const mk = col => new T.MeshBasicMaterial({ color: col, transparent: true, depthWrite: false, toneMapped: false }), a = new T.Group(), r = new T.Mesh(rim, mk(0xffffff)), f = new T.Mesh(face, mk(WARM));
    f.position.z = .06; r.renderOrder = 27; f.renderOrder = 28; a.add(r, f); c.g.add(a); c.arrows.push({ a, r, f, x, p: frac(i * .37 + k / 2) });
  } });
  cam.setViewOffset(1920, 922, 178, 0, 1920, 922); cam.updateProjectionMatrix();
}
const cW = new T.Color(WARM), cM = new T.Color(0xffc9a8), cC = new T.Color(0x1f6dff);
function dynDraw(t, yaw = 0) {
  const c = col[0], a = .13 * Math.sin(2 * PI * t / DYN) + yaw, L = dynLevel(t), Lc = Math.max(0, L), lift = dynLift(t);
  c.cool = dynCool(t); c.d.melt[0] = L; c.d.melt[1] = 1.9;
  cam.position.set(Math.sin(a) * 36.6 + .3, 7.1, Math.cos(a) * 36.6); cam.lookAt(.3, 4.85, 0); cam.updateMatrixWorld();
  const heavy = mix(.6, 1, ss(4.5, 9, t)); c.parts.forEach(q => q.s = q.s0 * clamp((heavy - q.thr) * 12));
  drawColumn(c, t, DYN, ss(11.8, 19, t) * .72); c.u.uGloss.value = .55 * (1 - ss(12, 15, t));
  const put = (q, lo, hi) => { const h = hi - lo; q.all.forEach(m => { m.visible = h > .03; m.scale.y = Math.max(h, .001); m.position.y = (lo + hi) / 2; }); };
  put(c.box[0], Lc || -.03, TOP); put(c.box[1], -.03, Lc);
  c.box[0].t.position.y = 8.4; c.box[1].t.position.y = Math.max(.75, Lc / 2); c.box[1].t.material.opacity = .96 * ss(1.1, 2, Lc);
  c.arrows.forEach(q => {
    const f = frac(q.p + t / 5), y = mix(.9, 10.6, f), k = mix(.62, 1.35, f), on = lift * ss(0, .1, f) * (1 - ss(.86, 1, f)), T0 = dynTemp(y, t);
    q.a.visible = on > .01; q.a.position.set(q.x, y, 3.2); q.a.quaternion.copy(cam.quaternion); q.a.scale.setScalar(k);
    q.r.material.opacity = on * .95; q.f.material.opacity = on; const w = clamp((36 - T0) / 8);
    w < .5 ? q.f.material.color.lerpColors(cW, cM, w * 2) : q.f.material.color.lerpColors(cM, cC, w * 2 - 1);
  });
  R3.render(scene, cam); return L;
}
