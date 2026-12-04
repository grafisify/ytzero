/* ---------------- [G4] BLOK BAWAH TANAH 3D · Arjuno → Lusi (Ep 5, objek kunci) ----------------
   Dinding depan = bidang tegak melalui kawah Lusi dan puncak G. Arjuno (searah Sesar Watukosek, TL–BD).
   Permukaan atas: DATA KETINGGIAN ASLI (SRTM). Tegak dilebihkan ×1,5 (sama untuk tinggi gunung dan kedalaman).
   Lapisan (kedalaman di bawah Lusi, Mazzini dkk. 2025, Commun. Earth Environ. 6:854): Kalibeng Atas 0,9–1,87 km (sumber lumpur),
   Tuban 2,83–3,25 km, Ngimbang 3,8–5,0 km (serpih hitam kaya organik, ±4,5 km). Lapisan digambar datar: SKEMA.
   Lorong lambat (koridor) ±3 km lebar di kedalaman 4–6 km & kolom hidrotermal berakar ≥6 km di bawah Lusi: Fallahi dkk. 2017 (JGR).
   Dapur magma: letak & ukuran SKEMA. Nama global: BK blokRender kameraBlok blokP keLayarB blokCatat blokPenggaris */
const BK = (function () {
  const SV = 1.5, DMAX = 8, U0 = -5, U1 = 35, WB = 10;
  const ax = wx(112.590) / Math.hypot(wx(112.590), wz(-7.766)), az = wz(-7.766) / Math.hypot(wx(112.590), wz(-7.766));   /* sumbu Lusi -> Arjuno */
  const bx = -az, bz = ax;                                                                                                   /* ke belakang (barat laut) */
  const UARJ = Math.hypot(wx(112.590), wz(-7.766));
  const P = (u, w, y) => new THREE.Vector3(u * ax + w * bx, y, u * az + w * bz);
  const yAt = (u, w) => { const x = u * ax + w * bx, z = u * az + w * bz; return Math.max(0, elev(x, z)) / 1000 * SV; };
  const sc = new THREE.Scene();
  const UNI = {uT: {value: 0}, uBuka: {value: 1}, uKoridor: {value: 0}, uPlume: {value: 0}, uMagma: {value: 0}, uSorot: {value: -1}, uSorotK: {value: 0}, uRes: {value: 0}, uSegel: {value: 0}, uPanggang: {value: 0}, uUarj: {value: UARJ}};
  const GLSL = `uniform float uT, uBuka, uKoridor, uPlume, uMagma, uSorot, uSorotK, uRes, uSegel, uPanggang, uUarj;
    float h1(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
    float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), f.x), f.y); }
    float fbm(vec2 p){ float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++){ s += a * vn(p); p *= 2.03; a *= 0.5; } return s; }
    vec3 s2l(vec3 c){ return pow(c, vec3(2.2)); }
    /* d = kedalaman km (negatif = di atas muka laut), u = jarak sepanjang sumbu dari Lusi (km) */
    vec3 batuan(float d, float u, float w){
      float n = fbm(vec2(u * 1.3 + w * 0.7, d * 7.0)), g = fbm(vec2(u * 9.0, d * 40.0));
      vec3 c; float id;
      if (d < 0.0)       { c = vec3(0.36, 0.33, 0.31); id = -1.0; }
      else if (d < 0.9)  { c = vec3(0.45, 0.39, 0.31); id = 0.0; }
      else if (d < 1.87) { c = vec3(0.40, 0.44, 0.48); id = 1.0; }
      else if (d < 2.83) { c = vec3(0.31, 0.33, 0.37); id = 2.0; }
      else if (d < 3.25) { c = vec3(0.45, 0.42, 0.36); id = 3.0; }
      else if (d < 3.8)  { c = vec3(0.27, 0.29, 0.33); id = 4.0; }
      else if (d < 5.0)  { c = vec3(0.17, 0.16, 0.16); id = 5.0; }
      else               { c = mix(vec3(0.20, 0.21, 0.25), vec3(0.12, 0.13, 0.17), clamp((d - 5.0) / 3.0, 0.0, 1.0)); id = 6.0; }
      c *= 0.80 + 0.32 * n + 0.10 * (g - 0.5);
      float bed = abs(sin(d * 38.0 + 1.7 * fbm(vec2(u * 0.6, d)))); c *= 0.93 + 0.07 * smoothstep(0.0, 0.25, bed);   /* perlapisan halus */
      float kontak = min(min(abs(d - 0.9), abs(d - 1.87)), min(min(abs(d - 2.83), abs(d - 3.25)), min(abs(d - 3.8), abs(d - 5.0))));
      if (d > 0.0) c += vec3(0.55, 0.62, 0.70) * 0.22 * (1.0 - smoothstep(0.0, 0.018, kontak));
      float s = uSorotK * (1.0 - step(0.5, abs(id - uSorot)));
      c = mix(c, c * 1.55 + vec3(0.05, 0.04, 0.02), s * (0.75 + 0.25 * sin(uT * 3.0)));
      /* Ngimbang dipanggang: memerah dari bawah Lusi, merambat dari koridor */
      if (id == 5.0) { float k = uPanggang * smoothstep(9.0, 0.0, abs(u - 1.0)) * (0.6 + 0.4 * fbm(vec2(u * 2.0 - uT * 0.3, d * 6.0)));
        c = mix(c, vec3(0.95, 0.38, 0.12), k * 0.75); }
      /* reservoir karbonat menurut Tingay & Davies (2,5–3,5 km) */
      float r = uRes * smoothstep(2.45, 2.55, d) * (1.0 - smoothstep(3.45, 3.55, d));
      c = mix(c, vec3(0.16, 0.42, 0.66) * (0.85 + 0.3 * fbm(vec2(u * 2.0 + uT * 0.2, d * 9.0))), r * 0.7);
      float sg = uSegel * (1.0 - smoothstep(0.0, 0.05, abs(d - 2.45)));
      c = mix(c, vec3(0.95, 0.85, 0.55), sg * 0.8 * step(1.6, abs(u)));
      return s2l(c); }
    vec3 panas(float d, float u, float w){
      vec3 e = vec3(0.0);
      /* koridor 4–6 km dari bawah Arjuno-Welirang ke bawah Lusi; aliran bergerak ke arah Lusi */
      float kd = 1.0 - smoothstep(0.75, 1.15, abs(d - 5.0));
      float ku = smoothstep(-0.5, 1.0, u) * (1.0 - smoothstep(uUarj + 1.0, uUarj + 3.0, u));
      float fl = fbm(vec2(u * 0.9 + uT * 1.4, d * 3.0 + w * 0.5));
      e += vec3(1.0, 0.42, 0.12) * kd * ku * uKoridor * (0.55 + 0.75 * fl);
      /* kolom hidrotermal di bawah Lusi, berakar >= 6 km, melebar ke atas */
      float lb = mix(0.55, 1.05, smoothstep(6.5, 0.0, d)), kp = (1.0 - smoothstep(lb * 0.7, lb, abs(u))) * smoothstep(7.2, 6.2, d) * step(-0.05, d);
      float fp = fbm(vec2(u * 3.0, d * 2.2 + uT * 1.8));
      e += mix(vec3(1.0, 0.45, 0.14), vec3(0.95, 0.80, 0.55), smoothstep(3.0, 0.5, d)) * kp * uPlume * (0.5 + 0.8 * fp);
      /* dapur magma di bawah Arjuno-Welirang + saluran ke puncak (SKEMA) */
      vec2 q = vec2((u - uUarj) / 4.2, (d - 7.6) / 1.4); float km = 1.0 - smoothstep(0.75, 1.0, length(q));
      float sal = (1.0 - smoothstep(0.10, 0.22, abs(u - uUarj))) * smoothstep(7.0, 6.0, d);
      e += vec3(1.0, 0.30, 0.08) * max(km, sal * 0.35) * uMagma * (0.6 + 0.6 * fbm(vec2(u * 1.5, d * 2.0 - uT * 0.6)));
      return e * 1.6; }`;
  const VS = `attribute float aBawah; uniform float uBuka; varying vec3 vL;
    void main(){ vec3 p = position; if (aBawah > 0.5) p.y = -${(DMAX * SV).toFixed(2)} * uBuka - 0.004; vL = p; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.0); }`;
  const FS = (sisi) => GLSL + `
    varying vec3 vL;
    void main(){ float u = dot(vL.xz, vec2(${ax.toFixed(6)}, ${az.toFixed(6)})), w = dot(vL.xz, vec2(${bx.toFixed(6)}, ${bz.toFixed(6)}));
      float d = -vL.y / ${SV.toFixed(2)};
      vec3 c = batuan(d, u, w) * ${sisi.toFixed(2)};
      c += s2l(panas(d, u, w)) * mix(1.0, 0.35, smoothstep(0.0, 3.0, w));
      gl_FragColor = vec4(pow(c, vec3(1.0 / 2.2)), 1.0); }`;
  function dinding(uA, wA, uB, wB, n, sisi) {
    const pos = new Float32Array((n + 1) * 2 * 3), bw = new Float32Array((n + 1) * 2), idx = [];
    for (let i = 0; i <= n; i++) { const k = i / n, u = lerp(uA, uB, k), w = lerp(wA, wB, k), a = P(u, w, yAt(u, w)), b = P(u, w, 0);
      pos.set([a.x, a.y, a.z], i * 6); pos.set([b.x, 0, b.z], i * 6 + 3); bw[i * 2] = 0; bw[i * 2 + 1] = 1;
      if (i < n) { const o = i * 2; idx.push(o, o + 1, o + 2, o + 2, o + 1, o + 3); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('aBawah', new THREE.BufferAttribute(bw, 1)); g.setIndex(idx);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({uniforms: UNI, vertexShader: VS, fragmentShader: FS(sisi), side: THREE.DoubleSide})); m.frustumCulled = false; sc.add(m); return m; }
  dinding(U0, 0, U1, 0, 800, 1.0);           /* depan */
  dinding(U0, WB, U0, 0, 200, .78);          /* ujung timur laut (dekat Lusi) */
  dinding(U1, 0, U1, WB, 200, .62);          /* ujung barat daya */
  dinding(U1, WB, U0, WB, 400, .5);          /* belakang */
  /* permukaan atas: data ketinggian + tekstur relief */
  (function () { const nu = 320, nw = 80, pos = new Float32Array((nu + 1) * (nw + 1) * 3), uv = new Float32Array((nu + 1) * (nw + 1) * 2), idx = [];
    for (let j = 0, p = 0, q = 0; j <= nw; j++) for (let i = 0; i <= nu; i++) { const u = lerp(U0, U1, i / nu), w = lerp(0, WB, j / nw), v = P(u, w, yAt(u, w) + .004);
      pos[p++] = v.x; pos[p++] = v.y; pos[p++] = v.z; uv[q++] = (v.x / KX + LON0 - RL.lon0) / (RL.lon1 - RL.lon0); uv[q++] = (LAT0 - v.z / KZ - RL.lat0) / (RL.lat1 - RL.lat0);
      if (i < nu && j < nw) { const a = j * (nu + 1) + i; idx.push(a, a + nu + 1, a + 1, a + 1, a + nu + 1, a + nu + 2); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(idx);
    const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({map: TEX})); m.frustumCulled = false; sc.add(m); })();
  /* alas: kisi tipis di bawah blok */
  const kisi = new THREE.GridHelper(120, 60, 0x2a3c55, 0x16243a); kisi.position.y = -DMAX * SV - .02; kisi.material.transparent = true; kisi.material.opacity = .55; sc.add(kisi);
  /* partikel: fluida panas di koridor + gas (CO2, hidrokarbon) naik di kolom Lusi. Sedikit di depan dinding depan supaya terlihat. */
  const NP = 700, pp = new Float32Array(NP * 3), pc = new Float32Array(NP * 3), pa = new Float32Array(NP), r = rng(529), fase = [], jenis = [];
  for (let i = 0; i < NP; i++) { fase.push(r()); jenis.push(i < 260 ? 0 : 1); }
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pp, 3)); pg.setAttribute('color', new THREE.BufferAttribute(pc, 3)); pg.setAttribute('aA', new THREE.BufferAttribute(pa, 1));
  const pm = new THREE.ShaderMaterial({transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexColors: true, uniforms: {uSk: {value: H * 2}},
    vertexShader: 'attribute float aA; varying float vA; varying vec3 vC; uniform float uSk; void main(){ vC = color; vA = aA; vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv; gl_PointSize = clamp(uSk * 0.16 / -mv.z, 2.5, 14.0); }',
    fragmentShader: 'varying float vA; varying vec3 vC; void main(){ float r = length(gl_PointCoord - 0.5) * 2.0; float a = exp(-r * r * 4.0) * vA; gl_FragColor = vec4(vC * a, a); }'});
  const titik = new THREE.Points(pg, pm); titik.frustumCulled = false; sc.add(titik);
  /* uap di atas kawah */
  const NU = 90, up = new Float32Array(NU * 3), ua = new Float32Array(NU), ufase = []; for (let i = 0; i < NU; i++) ufase.push(r());
  const ug = new THREE.BufferGeometry(); ug.setAttribute('position', new THREE.BufferAttribute(up, 3)); ug.setAttribute('aA', new THREE.BufferAttribute(ua, 1));
  const um = new THREE.ShaderMaterial({transparent: true, depthWrite: false, uniforms: {uSk: {value: H * 2}},
    vertexShader: 'attribute float aA; varying float vA; uniform float uSk; void main(){ vA = aA; vec4 mv = modelViewMatrix * vec4(position, 1.0); gl_Position = projectionMatrix * mv; gl_PointSize = clamp(uSk * (1.2 + 2.2 * (1.0 - aA)) / -mv.z, 6.0, 160.0); }',
    fragmentShader: 'varying float vA; void main(){ float r = length(gl_PointCoord - 0.5) * 2.0; float a = exp(-r * r * 2.6) * vA * 0.32; gl_FragColor = vec4(vec3(0.86, 0.89, 0.93), a); }'});
  const uap = new THREE.Points(ug, um); uap.frustumCulled = false; uap.renderOrder = 5; sc.add(uap);
  const C1 = [1.0, .55, .2], C2 = [.85, .93, 1.0];
  function partikel(t, o) { const ka = o.aliran || 0, kg = o.gas || 0;
    for (let i = 0; i < NP; i++) { const f = (fase[i] + t * (jenis[i] ? .05 : .035)) % 1; let u, d, a, c;
      if (!jenis[i]) { u = lerp(UARJ - 1, .3, f); d = 5 + (fase[(i * 7) % NP] - .5) * 1.7 * (1 - .6 * sstep(.85, 1, f)); a = ka * sstep(0, .08, f) * (1 - sstep(.9, 1, f)); c = C1; }
      else { const s = fase[(i * 13) % NP]; u = (s - .5) * lerp(1.1, 1.8, f) + .25 * Math.sin(t * 2 + i); d = lerp(4.6 + (fase[(i * 3) % NP] - .5) * .8, .05, f); a = kg * sstep(0, .06, f) * (1 - sstep(.92, 1, f)); c = d > 2 ? C2 : [.92, .86, .74]; }
      const v = P(u, -.05, -d * SV); pp[i * 3] = v.x; pp[i * 3 + 1] = v.y; pp[i * 3 + 2] = v.z; pa[i] = a * .9; pc.set(c, i * 3); }
    pg.attributes.position.needsUpdate = pg.attributes.color.needsUpdate = pg.attributes.aA.needsUpdate = true;
    const ku = o.uap == null ? 1 : o.uap, y0 = yAt(0, .3);
    for (let i = 0; i < NU; i++) { const f = (ufase[i] + t * .07) % 1, s = ufase[(i * 5) % NU] - .5, v = P(s * (.4 + 1.6 * f) + .6 * f, .4 + s * .8 + 1.2 * f, y0 + .05 + f * 2.6);
      up[i * 3] = v.x; up[i * 3 + 1] = v.y; up[i * 3 + 2] = v.z; ua[i] = ku * sstep(0, .12, f) * (1 - f); }
    ug.attributes.position.needsUpdate = ug.attributes.aA.needsUpdate = true; }
  return {sc, UNI, P, yAt, SV, DMAX, U0, U1, WB, UARJ, partikel, ax, az, bx, bz};
})();
/* kamera blok: kunci [t, azimut°, elevasi°, jarak km, u, yKedalaman(km, + ke bawah), w]; azimut 0 = tepat di depan dinding depan */
function kameraBlok(t, K) { const k = kurvaKunci(K, t), a = k[0] * DEG, e = k[1] * DEG, T = BK.P(k[3], k[5], -k[4] * BK.SV);
  const fx = -BK.bx, fz = -BK.bz, sx = BK.ax, sz = BK.az;                       /* depan (tenggara) dan samping (sepanjang sumbu) */
  kam.position.set(T.x + k[2] * Math.cos(e) * (Math.cos(a) * fx + Math.sin(a) * sx) + nz(t * .3, 3) * .12, T.y + k[2] * Math.sin(e) + nz(t * .27, 7) * .08, T.z + k[2] * Math.cos(e) * (Math.cos(a) * fz + Math.sin(a) * sz));
  kam.lookAt(T); kam.updateMatrixWorld(); kam.updateProjectionMatrix(); }
const blokP = (u, d, w = 0) => BK.P(u, w, -d * BK.SV);
const keLayarB = (u, d, w = 0) => { const v = blokP(u, d, w); return keLayar(v.x, v.y, v.z); };
/* render: o = {buka, koridor, plume, magma, sorot (indeks lapisan), sorotK, res, segel, panggang, aliran, gas, uap} */
function blokRender(t, o = {}) { const U = BK.UNI; U.uT.value = t; U.uBuka.value = o.buka == null ? 1 : o.buka;
  ['koridor', 'plume', 'magma', 'res', 'segel', 'panggang'].forEach(k => { U['u' + ({koridor: 'Koridor', plume: 'Plume', magma: 'Magma', res: 'Res', segel: 'Segel', panggang: 'Panggang'})[k]].value = o[k] || 0; });
  U.uSorot.value = o.sorot == null ? -1 : o.sorot; U.uSorotK.value = o.sorotK || 0; BK.partikel(t, o);
  REN.setClearColor('#060b14', 1); REN.render(BK.sc, kam); }
/* catatan berpenunjuk pada titik blok: teks di (tx,ty) layar, garis ke titik */
function blokCatat(teks, u, d, w, tx, ty, al, warna = '#F4EEE3', uk = 30, sub) { if (al <= .01) return; const s = keLayarB(u, d, w); if (!s.ok) return;
  OVC.globalAlpha = al; OVC.strokeStyle = 'rgba(244,238,227,.7)'; OVC.lineWidth = 1.6; OVC.beginPath(); OVC.moveTo(s.x, s.y); OVC.lineTo(tx, ty + 8); OVC.stroke();
  OVC.fillStyle = warna; OVC.beginPath(); OVC.arc(s.x, s.y, 5, 0, 6.2832); OVC.fill(); OVC.globalAlpha = 1;
  const kiri = tx > s.x; OVC.font = `800 ${uk}px 'Montserrat'`; const lw = OVC.measureText(teks).width;
  if (!kiri && tx - lw < 70) tx = 70 + lw; if (kiri && tx + lw > W - 70) tx = W - 70 - lw;   /* jangan terpotong tepi layar */
  teksOV(teks, tx, ty, `800 ${uk}px 'Montserrat'`, warna, al, kiri ? 'left' : 'right');
  if (sub) teksOV(sub, tx, ty + uk * .95, `600 ${Math.round(uk * .7)}px 'Open Sans'`, '#C9DAE8', al, kiri ? 'left' : 'right'); }
/* penggaris kedalaman di ujung timur laut blok (u = U0), 0..8 km */
function blokPenggaris(al, sorot) { if (al <= .01) return; const u = BK.U0 - .15, p0 = keLayarB(u, 0), p8 = keLayarB(u, BK.DMAX);
  OVC.globalAlpha = al; OVC.strokeStyle = 'rgba(228,236,244,.75)'; OVC.lineWidth = 2; OVC.beginPath(); OVC.moveTo(p0.x, p0.y); OVC.lineTo(p8.x, p8.y); OVC.stroke();
  for (let k = 0; k <= BK.DMAX; k++) { const p = keLayarB(u, k); OVC.globalAlpha = al; OVC.beginPath(); OVC.moveTo(p.x, p.y); OVC.lineTo(p.x + 16, p.y); OVC.stroke(); OVC.globalAlpha = 1;
    const ki = p0.x > W - 220; teksOV(k + ' km', ki ? p.x - 12 : p.x + 24, p.y + 7, "600 20px 'Open Sans'", 'rgba(228,236,244,.85)', al, ki ? 'right' : 'left'); }
  if (sorot) { const a = keLayarB(u, sorot[0]), b = keLayarB(u, sorot[1]); OVC.globalAlpha = al; OVC.strokeStyle = sorot[2] || '#FFD27A'; OVC.lineWidth = 7; OVC.beginPath(); OVC.moveTo(a.x - 4, a.y); OVC.lineTo(b.x - 4, b.y); OVC.stroke(); OVC.globalAlpha = 1; } }
