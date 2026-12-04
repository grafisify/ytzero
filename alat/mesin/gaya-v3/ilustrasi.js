/* ---------------- [IL] ILUSTRASI 2D v2: penampang kawah berlapis paralaks ----------------
   Gaya: bidang datar bergradasi lembut, batas lapisan bergelombang, aliran lumpur berupa garis arus + gelembung
   (bukan ratusan titik), bola beton datar dengan bayang bulan sabit. Lapisan paralaks lewat PX:
   langit 0,08 · bukit jauh 0,18 · pepohonan 0,3 · penampang 0,55 · uap 0,62 · debu 0,3–1,4.
   SKEMA, tidak berskala. Nama global: IL */
const IL = (function () {
  const XC = 960, YS = 340, DT = .55, L = d => YS + d * 600;
  const kv = (w, h) => { const c = document.createElement('canvas'); c.width = w * 2; c.height = h * 2; const x = c.getContext('2d'); x.scale(2, 2); return [c, x]; };
  const X0 = -300, LW = 2520;   /* lebar gambar simpanan (lebih lebar dari layar, untuk geser kamera) */
  const gel = (x, d) => L(d) + 9 * Math.sin(x * .0042 + d * 11) + 4 * Math.sin(x * .013 + d * 5);
  const LAP = [[-.01, .24, '#665240', '#574535'], [.24, .62, '#58616D', '#47505B'], [.62, 1.4, '#3A3F49', '#262A31']];
  let SIM = null;
  function buat() { const S = {};
    /* langit senja tenang */
    let [c, x] = kv(LW, YS + 80); let g = x.createLinearGradient(0, 0, 0, YS + 80); g.addColorStop(0, '#0A1424'); g.addColorStop(.7, '#18283D'); g.addColorStop(1, '#22354C'); x.fillStyle = g; x.fillRect(0, 0, LW, YS + 80);
    g = x.createRadialGradient(1700, YS, 0, 1700, YS, 900); g.addColorStop(0, 'rgba(236,160,104,.16)'); g.addColorStop(1, 'rgba(236,160,104,0)'); x.fillStyle = g; x.fillRect(0, 0, LW, YS + 80); S.langit = c;
    /* punggung bukit jauh (generik, bukan gunung tertentu) */
    const bukit = (warna, dasar, A, f) => { const [c2, x2] = kv(LW, YS + 80); x2.fillStyle = warna; x2.beginPath(); x2.moveTo(0, YS + 80);
      for (let xx = 0; xx <= LW; xx += 8) x2.lineTo(xx, dasar - A * (.55 + .25 * Math.sin(xx * .0019 * f + 1) + .14 * Math.sin(xx * .0053 * f + 2) + .06 * Math.sin(xx * .013 + f))); x2.lineTo(LW, YS + 80); x2.closePath(); x2.fill(); return c2; };
    S.jauh = bukit('#1A2B41', YS + 10, 120, 1); S.dekat = bukit('#14233A', YS + 14, 60, 1.7);
    /* deret pepohonan & atap kampung di cakrawala */
    [c, x] = kv(LW, YS + 80); x.fillStyle = '#0F1C2E'; const r = rng(31);
    for (let xx = 0; xx < LW; xx += 10 + r() * 16) { if (r() < .16) { const w = 26 + r() * 22, h = 16 + r() * 8; x.fillRect(xx, YS + 4 - h, w, h); x.beginPath(); x.moveTo(xx - 4, YS + 4 - h); x.lineTo(xx + w / 2, YS - 6 - h - 10); x.lineTo(xx + w + 4, YS + 4 - h); x.fill(); xx += w; continue; }
      const R = 8 + r() * 15; x.beginPath(); x.arc(xx, YS + 2 - R * .8, R, 0, 6.2832); x.fill(); x.fillRect(xx - 1.5, YS - R * .4, 3, R * .6); }
    x.fillRect(0, YS, LW, 80); S.pohon = c;
    /* tanah berlapis (statis) */
    [c, x] = kv(LW, 1300); const ox = -X0;
    LAP.forEach(([a, b, c1, c2], i) => { const gg = x.createLinearGradient(0, L(a), 0, L(Math.min(b, 1.3))); gg.addColorStop(0, c1); gg.addColorStop(1, c2); x.fillStyle = gg; x.beginPath();
      for (let xx = 0; xx <= LW; xx += 10) { const y = i ? gel(xx - ox, a) : YS + 2 * Math.sin(xx * .01); x.lineTo(xx, y); } x.lineTo(LW, 1300); x.lineTo(0, 1300); x.closePath(); x.fill();
      /* tekstur halus: lensa kerikil & laminasi tipis */ const rr = rng(50 + i);
      for (let k = 0; k < 260; k++) { const px = rr() * LW, py = lerp(L(a) + 14, L(Math.min(b, 1.3)) - 10, rr()); x.fillStyle = rr() < .5 ? 'rgba(255,240,220,.05)' : 'rgba(0,0,0,.08)'; x.beginPath(); x.ellipse(px, py, 3 + 7 * rr(), 1.5 + 2.5 * rr(), 0, 0, 6.2832); x.fill(); }
      if (i === 1) { x.strokeStyle = 'rgba(255,255,255,.045)'; x.lineWidth = 1.5; for (let k = 0; k < 90; k++) { const px = rr() * LW, py = lerp(L(a) + 20, L(b) - 14, rr()), w = 40 + 140 * rr(); x.beginPath(); x.moveTo(px, py); x.quadraticCurveTo(px + w / 2, py + 3, px + w, py); x.stroke(); } }
      if (i) { x.lineWidth = 2; x.strokeStyle = 'rgba(255,236,214,.10)'; x.beginPath(); for (let xx = 0; xx <= LW; xx += 10) x.lineTo(xx, gel(xx - ox, a)); x.stroke();
        x.strokeStyle = 'rgba(0,0,0,.16)'; x.beginPath(); for (let xx = 0; xx <= LW; xx += 10) x.lineTo(xx, gel(xx - ox, a) + 3); x.stroke(); } });
    x.fillStyle = '#3E4A33'; x.fillRect(0, YS - 2, LW, 5);   /* pematang/rumput tipis */
    g = x.createLinearGradient(0, 0, LW, 0); g.addColorStop(0, 'rgba(4,8,14,.45)'); g.addColorStop(.25, 'rgba(4,8,14,0)'); g.addColorStop(.75, 'rgba(4,8,14,0)'); g.addColorStop(1, 'rgba(4,8,14,.45)'); x.fillStyle = g; x.fillRect(0, YS, LW, 1300);
    g = x.createLinearGradient(0, YS, 0, 1300); g.addColorStop(0, 'rgba(4,8,14,0)'); g.addColorStop(1, 'rgba(4,8,14,.55)'); x.fillStyle = g; x.fillRect(0, YS, LW, 1300); S.tanah = c;
    return S; }
  /* lebar setengah saluran pada kedalaman d (sama dengan penampangKawah lama supaya callout tetap pas) */
  const lebarFn = o => d => { const k = o.lebar || 0; return o.bor ? lerp(16, 70 + 120 * k * (1 - d * .4), k) + (1 - d) * 140 * k : 58 + 165 * Math.pow(clamp(1 - d), 2); };   /* corong melengkung (bukan V lurus) */
  /* fase aliran = integral kecepatan (agar melambat/berhenti tanpa lompatan) */
  function fase(t, a, fn) { let s = 0; const h = .05; for (let u = a; u < t; u += h) s += fn(Math.min(u + h / 2, t)) * Math.min(h, t - u); return s; }
  function rumah(x, s, nyala, t, i) { const y = YS; OVC.save(); OVC.translate(x, y); OVC.scale(s, s);
    OVC.fillStyle = '#2A3A50'; OVC.fillRect(-30, -34, 60, 34); OVC.fillStyle = '#8A4A3A'; OVC.beginPath(); OVC.moveTo(-38, -32); OVC.lineTo(0, -62); OVC.lineTo(38, -32); OVC.closePath(); OVC.fill();
    OVC.fillStyle = 'rgba(0,0,0,.25)'; OVC.fillRect(-30, -34, 60, 5);
    const k = nyala * (.85 + .15 * Math.sin(t * 2.3 + i * 2)); OVC.fillStyle = `rgba(255,206,120,${(.25 + .65 * k).toFixed(3)})`; OVC.fillRect(-20, -24, 13, 12); OVC.fillRect(7, -24, 13, 12);
    OVC.fillStyle = '#1A2636'; OVC.fillRect(-4, -18, 9, 18); OVC.restore(); }
  function bola(x, y, R, al) { OVC.save(); OVC.globalAlpha = al; OVC.fillStyle = '#C8CDD4'; OVC.beginPath(); OVC.arc(x, y, R, 0, 6.2832); OVC.fill();
    OVC.clip(); OVC.fillStyle = 'rgba(40,46,56,.38)'; OVC.beginPath(); OVC.arc(x + R * .45, y + R * .5, R * 1.05, 0, 6.2832); OVC.fill();
    OVC.fillStyle = 'rgba(255,255,255,.55)'; OVC.beginPath(); OVC.ellipse(x - R * .38, y - R * .42, R * .26, R * .16, -.6, 0, 6.2832); OVC.fill(); OVC.restore();
    OVC.save(); OVC.globalAlpha = al; OVC.strokeStyle = 'rgba(16,20,28,.55)'; OVC.lineWidth = 1.5; OVC.beginPath(); OVC.arc(x, y, R, 0, 6.2832); OVC.stroke(); OVC.restore(); }
  /* o = {untai 0..1, aliran 0..1, fase (opsional), lebar 0..1, bor, rumah [[x, skala]], nyala, panahRumah 0..1, panahGerus 0..1, latar 0..1} */
  function penampang(t, al, o) { if (al <= .01) return null; if (!SIM) SIM = buat(); const lb = lebarFn(o), ka = o.aliran == null ? 1 : o.aliran, fa = o.fase == null ? t * ka : o.fase, lbr = o.lebar || 0;
    OVC.save(); OVC.globalAlpha = al; OVC.fillStyle = '#0A1424'; OVC.fillRect(-200, -200, W + 400, H + 400);
    PX.lapis(.08, () => OVC.drawImage(SIM.langit, X0, 0, LW, YS + 80));
    PX.lapis(.18, () => OVC.drawImage(SIM.jauh, X0, 0, LW, YS + 80));
    PX.lapis(.26, () => OVC.drawImage(SIM.dekat, X0, 0, LW, YS + 80));
    PX.lapis(.34, () => OVC.drawImage(SIM.pohon, X0, 0, LW, YS + 80));
    PX.lapis(DT, () => { OVC.drawImage(SIM.tanah, X0, 0, LW, 1300);
      const top = lb(0), gw = d => 8 * Math.sin(d * 23 + t * 2) * lbr + 5 * Math.sin(d * 17 + 1) + 3 * Math.sin(d * 43);   /* dinding tidak rata, bukan garis penggaris */
      /* tanggul kecil di kiri-kanan kawah */
      [-1, 1].forEach(s => { const a0 = XC + s * (top + 6), a1 = XC + s * (top + 250); OVC.fillStyle = '#4A3C30'; OVC.beginPath(); OVC.moveTo(a0, YS + 2);
        for (let i = 0; i <= 20; i++) { const u = i / 20; OVC.lineTo(lerp(a0, a1, u), YS + 2 - 30 * Math.sin(Math.PI * Math.pow(u, .7))); } OVC.closePath(); OVC.fill();
        OVC.strokeStyle = 'rgba(255,230,200,.14)'; OVC.lineWidth = 2; OVC.beginPath(); for (let i = 0; i <= 20; i++) { const u = i / 20; OVC.lineTo(lerp(a0, a1, u), YS + 2 - 30 * Math.sin(Math.PI * Math.pow(u, .7))); } OVC.stroke(); });
      /* saluran: tiga lapis warna (tepi gelap → inti hangat) */
      const jalur = f => { OVC.beginPath(); for (let d = 0; d <= 1.32; d += .02) OVC.lineTo(XC - lb(d) * f - gw(d) * f, L(d)); for (let d = 1.32; d >= 0; d -= .02) OVC.lineTo(XC + lb(d) * f + gw(d + .3) * f, L(d)); OVC.closePath(); };
      jalur(1); OVC.fillStyle = '#2B2019'; OVC.fill(); OVC.strokeStyle = 'rgba(232,192,140,.32)'; OVC.lineWidth = 2.5; OVC.stroke();
      jalur(.62); OVC.fillStyle = 'rgba(104,76,54,.75)'; OVC.fill(); jalur(.28); OVC.fillStyle = 'rgba(150,112,78,.45)'; OVC.fill();
      OVC.save(); jalur(1); OVC.clip();
      /* garis arus naik */
      OVC.lineCap = 'round'; for (let i = 0; i < 9; i++) { const s = -.78 + i * .195; OVC.globalAlpha = al * Math.min(1, ka * 1.4) * (.22 + .18 * (1 - Math.abs(s))); OVC.strokeStyle = '#E6C9A0'; OVC.lineWidth = 3;
        OVC.setLineDash([26 + 10 * (i % 3), 70]); OVC.lineDashOffset = -fa * 150 - i * 37; OVC.beginPath();
        for (let d = 1.32; d >= -.02; d -= .03) OVC.lineTo(XC + s * lb(d) * .82 + 6 * Math.sin(d * 9 + t * 1.2 + i), L(d)); OVC.stroke(); } OVC.setLineDash([]);
      /* gelembung gas */
      const rg = rng(8); for (let i = 0; i < 16; i++) { const v = .7 + .6 * rg(), f = (rg() + fa * .16 * v) % 1, d = 1.3 - f * 1.34, s = (rg() - .5) * 1.4, R = 4 + 8 * rg(), x = XC + s * lb(d) * .7 + 5 * Math.sin(t * 3 + i), y = L(d);
        OVC.globalAlpha = al * Math.min(1, ka * 2) * sstep(0, .08, f) * (1 - sstep(.9, 1, f)); OVC.fillStyle = 'rgba(244,230,206,.16)'; OVC.strokeStyle = 'rgba(255,244,226,.5)'; OVC.lineWidth = 1.5;
        OVC.beginPath(); OVC.arc(x, y, R, 0, 6.2832); OVC.fill(); OVC.stroke(); OVC.fillStyle = 'rgba(255,255,255,.6)'; OVC.beginPath(); OVC.arc(x - R * .35, y - R * .35, R * .22, 0, 6.2832); OVC.fill(); }
      /* serpih dinding terkikis terbawa arus (saat saluran melebar) */
      if (lbr > .02 && lbr < .999 || o.gerus) { const rc = rng(21), kk = o.gerus == null ? 1 : o.gerus; for (let i = 0; i < 18; i++) { const sd = rc() < .5 ? -1 : 1, f = (rc() + t * .22) % 1, d0 = .15 + rc() * 1.0, d = d0 - f * .5, x = XC + sd * lb(d) * (1 - .5 * f), y = L(d), R = 3 + 5 * rc();
        OVC.globalAlpha = al * kk * Math.sin(Math.PI * f) * .9; OVC.fillStyle = i % 2 ? '#6C7480' : '#7B6754'; OVC.beginPath(); OVC.moveTo(x - R, y); OVC.lineTo(x, y - R * .8); OVC.lineTo(x + R, y + R * .3); OVC.lineTo(x - R * .2, y + R); OVC.closePath(); OVC.fill(); } }
      OVC.restore(); OVC.globalAlpha = al;
      /* kolam di mulut kawah + riak */
      const rx = top + 24; let gg = OVC.createLinearGradient(0, YS - 10, 0, YS + 16); gg.addColorStop(0, '#8A6C52'); gg.addColorStop(1, '#5A4434'); OVC.fillStyle = gg; OVC.beginPath(); OVC.ellipse(XC, YS + 2, rx, 14, 0, 0, 6.2832); OVC.fill();
      for (let q = 0; q < 3; q++) { const p = ((fa * .45 + q / 3) % 1 + 1) % 1; OVC.globalAlpha = al * (1 - p) * .45 * Math.min(1, ka * 2); OVC.strokeStyle = '#E8D2B4'; OVC.lineWidth = 1.5; OVC.beginPath(); OVC.ellipse(XC, YS + 2, rx * (.15 + .85 * p), 14 * (.15 + .85 * p), 0, 0, 6.2832); OVC.stroke(); }
      OVC.globalAlpha = al;
      /* rumah warga */
      (o.rumah || []).forEach(([x, s], i) => rumah(x, s, o.nyala == null ? 1 : o.nyala, t, i));
      /* untaian bola beton jatuh & tenggelam */
      const nU = Math.floor((o.untai || 0) * 14); for (let k = 0; k < nU; k++) { const f = ((t * .42 + k * .37) % 1.4), xk = XC + ((k * 37) % 7 - 3) * 22, dIn = Math.max(0, f - .32);
        const y0 = f < .32 ? YS - 300 + 300 * Math.pow(f / .32, 2) : YS + (1 - Math.exp(-dIn * 3.2)) * 380 * (1 - .45 * ka), sway = 4 * Math.sin(t * 2.2 + k), a = 1 - sstep(1.05, 1.4, f), dalam = y0 > YS - 40 ? .55 : 1;
        OVC.save(); OVC.globalAlpha = al * a * dalam; OVC.strokeStyle = 'rgba(20,22,26,.85)'; OVC.lineWidth = 2; OVC.beginPath(); OVC.moveTo(xk, y0 - 16); OVC.lineTo(xk + sway, y0 + 104); OVC.stroke(); OVC.restore();
        [[0, 9], [24, 9], [56, 17], [96, 17]].forEach(([dy, R]) => bola(xk + sway * dy / 104, y0 + dy, R, al * a * dalam)); }
      /* cipratan lumpur di atas kawah */
      if (ka > .05) { const rs = rng(5); for (let i = 0; i < 16; i++) { const P = .9 + .6 * rs(), f = ((t + rs() * 5) % P) / P, vx = (rs() - .5) * 260, vy = 220 + 220 * rs(), x = XC + (rs() - .5) * top + vx * f, y = YS - (vy * f - 300 * f * f) * ka;
        if (y > YS + 4) continue; OVC.globalAlpha = al * Math.min(1, ka * 1.5) * (1 - f) * .9; OVC.fillStyle = '#7C5F47'; OVC.beginPath(); OVC.arc(x, y, 3 + 4 * (1 - f), 0, 6.2832); OVC.fill(); } }
      OVC.globalAlpha = al;
      /* panah bahaya ke rumah (dalam koordinat ilustrasi) */
      if (o.panahRumah > 0) (o.panahTuju || []).forEach(([x0, y0, x1, y1], i) => { OVC.save(); OVC.setLineDash([12, 10]); OVC.lineDashOffset = -t * 30; panah2(x0, y0, x1, y1, E.io(clamp(o.panahRumah * 1.6 - i * .3)), UI.T.gelap.bahaya, 4, al * .95); OVC.restore(); });
      if (o.panahGerus > 0) [-1, 1].forEach(s => { const y = L(.47), x0 = XC + s * (lb(.47) + 18), dx = 70 + 10 * Math.sin(t * 4); panah2(x0, y, x0 + s * dx, y, o.panahGerus, UI.T.gelap.bahaya, 5, al); });
    });
    /* uap putih naik terbawa angin (lapisan sedikit di depan penampang) */
    PX.lapis(.62, () => { const kU = o.uap == null ? ka : o.uap; if (kU <= .02) return; for (let i = 0; i < 12; i++) { const f = (i / 12 + t * .07) % 1, x = XC + 50 * Math.sin(i * 2.3) + f * 220 + 20 * Math.sin(t * .6 + i), y = YS - 20 - f * 440 * (.5 + .5 * kU), R = 40 + f * 130;
      const g = OVC.createRadialGradient(x, y, 0, x, y, R); const a = Math.sin(Math.PI * f) * .30 * kU * al; g.addColorStop(0, `rgba(226,232,238,${a.toFixed(3)})`); g.addColorStop(.6, `rgba(226,232,238,${(a * .45).toFixed(3)})`); g.addColorStop(1, 'rgba(226,232,238,0)');
      OVC.fillStyle = g; OVC.beginPath(); OVC.arc(x, y, R, 0, 6.2832); OVC.fill(); } });
    OVC.restore();
    PX.debu(t, al * .9, {n: 40});
    return {XC, YS, L, lb, ke: (x, y) => PX.ke(x, y, DT)}; }
  /* latar generik (langit, bukit, pepohonan) berlapis paralaks, cakrawala di YS: untuk penampang lain (sumur, tanggul, lapisan) */
  function latar(al = 1) { if (!SIM) SIM = buat(); OVC.save(); OVC.globalAlpha = al; OVC.fillStyle = '#0A1424'; OVC.fillRect(-200, -200, W + 400, H + 400);
    PX.lapis(.08, () => OVC.drawImage(SIM.langit, X0, 0, LW, YS + 80)); PX.lapis(.18, () => OVC.drawImage(SIM.jauh, X0, 0, LW, YS + 80));
    PX.lapis(.26, () => OVC.drawImage(SIM.dekat, X0, 0, LW, YS + 80)); PX.lapis(.34, () => OVC.drawImage(SIM.pohon, X0, 0, LW, YS + 80)); OVC.restore(); }
  /* lapisan batuan generik bergradasi, batas bergelombang, tekstur samar; disimpan sekali per kunci.
     lap = [[yAtas, yBawah, warnaAtas, warnaBawah]] dalam px (lapisan pertama mulai di permukaan). Gambar di dalam PX.lapis(IL.DT). */
  const STR = {};
  const batas = (x, y, i) => i ? y + 7 * Math.sin(x * .0042 + i * 11) + 3 * Math.sin(x * .013 + i * 5) : y + 2 * Math.sin(x * .01);
  function strata(kunci, lap) { if (!STR[kunci]) { const [c, x] = kv(LW, 1300), ox = -X0;
      lap.forEach(([a, b, c1, c2], i) => { const g = x.createLinearGradient(0, a, 0, b); g.addColorStop(0, c1); g.addColorStop(1, c2); x.fillStyle = g; x.beginPath();
        for (let xx = 0; xx <= LW; xx += 10) x.lineTo(xx, batas(xx - ox, a, i)); x.lineTo(LW, 1300); x.lineTo(0, 1300); x.closePath(); x.fill();
        const rr = rng(70 + i); for (let k = 0; k < 160; k++) { const px = rr() * LW, py = lerp(a + 10, b - 8, rr()); x.fillStyle = rr() < .5 ? 'rgba(255,240,220,.05)' : 'rgba(0,0,0,.08)'; x.beginPath(); x.ellipse(px, py, 3 + 7 * rr(), 1.5 + 2.5 * rr(), 0, 0, 6.2832); x.fill(); }
        x.strokeStyle = 'rgba(255,255,255,.04)'; x.lineWidth = 1.5; for (let k = 0; k < 40; k++) { const px = rr() * LW, py = lerp(a + 12, b - 10, rr()), w = 40 + 140 * rr(); x.beginPath(); x.moveTo(px, py); x.quadraticCurveTo(px + w / 2, py + 3, px + w, py); x.stroke(); }
        if (i) { x.lineWidth = 2; x.strokeStyle = 'rgba(255,236,214,.10)'; x.beginPath(); for (let xx = 0; xx <= LW; xx += 10) x.lineTo(xx, batas(xx - ox, a, i)); x.stroke(); } });
      x.fillStyle = '#3E4A33'; x.fillRect(0, lap[0][0] - 2, LW, 5);
      let g = x.createLinearGradient(0, 0, LW, 0); g.addColorStop(0, 'rgba(4,8,14,.45)'); g.addColorStop(.25, 'rgba(4,8,14,0)'); g.addColorStop(.75, 'rgba(4,8,14,0)'); g.addColorStop(1, 'rgba(4,8,14,.45)'); x.fillStyle = g; x.fillRect(0, lap[0][0], LW, 1300);
      g = x.createLinearGradient(0, lap[0][0], 0, 1300); g.addColorStop(0, 'rgba(4,8,14,0)'); g.addColorStop(1, 'rgba(4,8,14,.5)'); x.fillStyle = g; x.fillRect(0, lap[0][0], LW, 1300); STR[kunci] = c; }
    OVC.drawImage(STR[kunci], X0, 0, LW, 1300); }
  /* gelembung bulat bening (gas) */
  function gelembung(x, y, R, al) { OVC.save(); OVC.globalAlpha = al; OVC.fillStyle = 'rgba(244,230,206,.16)'; OVC.strokeStyle = 'rgba(255,244,226,.55)'; OVC.lineWidth = 1.5;
    OVC.beginPath(); OVC.arc(x, y, R, 0, 6.2832); OVC.fill(); OVC.stroke(); OVC.fillStyle = 'rgba(255,255,255,.6)'; OVC.beginPath(); OVC.arc(x - R * .35, y - R * .35, R * .22, 0, 6.2832); OVC.fill(); OVC.restore(); }
  /* uap/asap lembut naik dari (x, y) */
  function uap(t, x, y, k, al = 1, n = 10, tinggi = 380) { if (k <= .02) return; for (let i = 0; i < n; i++) { const f = (i / n + t * .07) % 1, xx = x + 40 * Math.sin(i * 2.3) + f * 180 + 18 * Math.sin(t * .6 + i), yy = y - f * tinggi * (.5 + .5 * k), R = 34 + f * 110;
    const g = OVC.createRadialGradient(xx, yy, 0, xx, yy, R), a = Math.sin(Math.PI * f) * .28 * k * al; g.addColorStop(0, `rgba(226,232,238,${a.toFixed(3)})`); g.addColorStop(.6, `rgba(226,232,238,${(a * .45).toFixed(3)})`); g.addColorStop(1, 'rgba(226,232,238,0)');
    OVC.fillStyle = g; OVC.beginPath(); OVC.arc(xx, yy, R, 0, 6.2832); OVC.fill(); } }
  return {penampang, fase, latar, strata, batas, gelembung, uap, rumah, XC, YS, L, DT};
})();
