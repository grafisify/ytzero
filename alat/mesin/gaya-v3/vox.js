/* ---------------- [VX] KOLASE KERTAS ala Vox · v3 (Ep 6: tekstur kertas lebih kaya, getar lebih pelan, huruf tipis) ----------------
   Latar kertas, foto potong (warna/abu/titik halftone), selotip, label tempel, stabilo, coretan & lingkaran tangan,
   grafik satuan bergambar, untai bola beton versi tinta. Gerak khas: getar stop-motion 8×/detik.
   Nama global: VX */
const VX = (function () {
  const TINTA = '#1E2329', MERAH = '#D9442B', KUNING = '#FFD84A', KERTAS_W = '#EEE6D4';
  const kv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  const balik = k => { const c = 1.25; k = clamp(k) - 1; return 1 + (c + 1) * k * k * k + c * k * k; };   /* ease-out-back: masuk dengan pantulan kecil */
  /* getar stop-motion: posisi berganti 8×/detik, tetap sama di dalam satu langkah */
  /* v3: getar 3,5x/detik (v2: 8x) dan simpangan lebih kecil supaya tenang */
  function gy(t, s, amp = 1) { const r = rng(((Math.floor(t * 3.5) + 1) * 131 + s * 977) | 0), k = .55 * amp; return {x: (r() - .5) * 3 * k, y: (r() - .5) * 3 * k, a: (r() - .5) * .8 * k * DEG}; }
  let KT = null;
  /* derau halus berlapis: kanvas acak kecil diperbesar (interpolasi) = bercak lembut tanpa pola berulang */
  function derau(x, r, w, h, sel, al, warnaA, warnaB) { const c = kv(Math.ceil(w / sel), Math.ceil(h / sel)), cx = c.getContext('2d'), d = cx.createImageData(c.width, c.height);
    for (let i = 0; i < d.data.length; i += 4) { const v = r(), gelap = v < .5, a = Math.abs(v - .5) * 2; const [R, G, B] = gelap ? warnaA : warnaB; d.data[i] = R; d.data[i + 1] = G; d.data[i + 2] = B; d.data[i + 3] = a * 255; }
    cx.putImageData(d, 0, 0); x.save(); x.globalAlpha = al; x.imageSmoothingEnabled = true; x.imageSmoothingQuality = 'high'; x.drawImage(c, 0, 0, w, h); x.restore(); }
  function buatKertas() { const w = 2560, h = 1440, c = kv(w, h), x = c.getContext('2d'), r = rng(1207); x.fillStyle = KERTAS_W; x.fillRect(0, 0, w, h);
    /* bercak besar (serat kertas daur ulang), sedang, dan kecil */
    derau(x, r, w, h, 220, .10, [140, 118, 84], [255, 252, 240]); derau(x, r, w, h, 60, .08, [130, 110, 80], [255, 250, 236]); derau(x, r, w, h, 12, .07, [120, 100, 72], [255, 255, 248]);
    /* serat panjang & pendek */
    for (let i = 0; i < 2600; i++) { const sx = r() * w, sy = r() * h, a = r() * 6.28, L = 4 + r() * (r() < .1 ? 60 : 18); x.strokeStyle = `rgba(${r() < .7 ? '105,86,58' : '255,255,255'},${(.035 + r() * .07).toFixed(3)})`; x.lineWidth = .6 + r() * .9;
      x.beginPath(); x.moveTo(sx, sy); x.quadraticCurveTo(sx + Math.cos(a + .5) * L * .5, sy + Math.sin(a + .5) * L * .5, sx + Math.cos(a) * L, sy + Math.sin(a) * L); x.stroke(); }
    /* bintik tinta & debu */
    for (let i = 0; i < 26000; i++) { x.fillStyle = `rgba(${r() < .55 ? '80,66,48' : '255,255,255'},${(.03 + r() * .09).toFixed(3)})`; const z = .6 + r() * 1.6; x.fillRect(r() * w, r() * h, z, z); }
    for (let i = 0; i < 60; i++) { x.fillStyle = `rgba(60,48,34,${(.08 + r() * .14).toFixed(3)})`; x.beginPath(); x.arc(r() * w, r() * h, .8 + r() * 2.2, 0, 6.2832); x.fill(); }
    /* dua bekas lipatan samar: sisi terang + sisi gelap */
    [[.36, -.04, .43, 1.05], [-.03, .58, 1.04, .66]].forEach(([x0, y0, x1, y1]) => { const ax = x0 * w, ay = y0 * h, bx = x1 * w, by = y1 * h, nx = -(by - ay), ny = bx - ax, L = Math.hypot(nx, ny), ux = nx / L, uy = ny / L;
      [[3, 'rgba(255,255,255,.22)'], [-2, 'rgba(90,72,48,.13)']].forEach(([o, warna]) => { x.strokeStyle = warna; x.lineWidth = 2.2; x.beginPath();
        for (let k = 0; k <= 40; k++) { const u = k / 40, px = lerp(ax, bx, u) + ux * (o + (r() - .5) * 1.5), py = lerp(ay, by, u) + uy * (o + (r() - .5) * 1.5); k ? x.lineTo(px, py) : x.moveTo(px, py); } x.stroke(); });
      const g = x.createLinearGradient(ax - ux * 140, ay - uy * 140, ax + ux * 140, ay + uy * 140); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(.48, 'rgba(110,90,60,.05)'); g.addColorStop(.52, 'rgba(255,255,255,.05)'); g.addColorStop(1, 'rgba(0,0,0,0)');
      x.fillStyle = g; x.fillRect(0, 0, w, h); });
    const v = x.createRadialGradient(w / 2, h / 2, w * .22, w / 2, h / 2, w * .62); v.addColorStop(0, 'rgba(0,0,0,0)'); v.addColorStop(1, 'rgba(70,55,35,.26)'); x.fillStyle = v; x.fillRect(0, 0, w, h); return c; }
  /* butir cetak di ATAS isi kertas (multiply), berganti 3x/detik: foto, tinta, dan label tampak tercetak di kertas yang sama */
  const BUTIR = []; function buatButir(seed) { const w = 1280, h = 720, c = kv(w, h), x = c.getContext('2d'), d = x.createImageData(w, h), r = rng(seed);
    for (let i = 0; i < d.data.length; i += 4) { const v = 200 + r() * 55; d.data[i] = v; d.data[i + 1] = v * .985; d.data[i + 2] = v * .955; d.data[i + 3] = 255; } x.putImageData(d, 0, 0); return c; }
  function butir(t, al = 1) { if (al <= .01) return; if (!BUTIR.length) for (let i = 0; i < 3; i++) BUTIR.push(buatButir(91 + i * 17)); const c = BUTIR[Math.floor(t * 3) % 3];
    OVC.save(); OVC.globalAlpha = al * .32; OVC.globalCompositeOperation = 'multiply'; OVC.drawImage(c, 0, 0, W, H); OVC.restore(); }
  function kertas(al = 1) { if (!KT) KT = buatKertas(); OVC.save(); OVC.globalAlpha = al; OVC.drawImage(KT, -70, -40, W + 140, H + 80); OVC.restore(); }   /* berlebih 70/40 px: aman untuk geser kamera paralaks */
  /* foto halftone (titik) dua warna, disimpan sekali per gambar */
  const HT = new Map();
  function halftone(im, tinta = TINTA, latar = '#F7F2E7', sel = 7) { const kunci = im.src + tinta + sel; if (HT.has(kunci)) return HT.get(kunci);
    const w = Math.min(1600, im.width), h = Math.round(im.height * w / im.width), s = kv(Math.ceil(w / sel), Math.ceil(h / sel)), sx = s.getContext('2d'); sx.drawImage(im, 0, 0, s.width, s.height);
    let d; try { d = sx.getImageData(0, 0, s.width, s.height).data; } catch (e) { HT.set(kunci, im); return im; }   /* kanvas tercemar (file://): pakai foto asli */
    const c = kv(w, h), x = c.getContext('2d'); x.fillStyle = latar; x.fillRect(0, 0, w, h); x.fillStyle = tinta;
    for (let j = 0; j < s.height; j++) for (let i = 0; i < s.width; i++) { const k = (j * s.width + i) * 4, L = (.299 * d[k] + .587 * d[k + 1] + .114 * d[k + 2]) / 255, R = sel * .64 * Math.sqrt(1 - L); if (R < .4) continue;
      x.beginPath(); x.arc(i * sel + (j % 2) * sel * .5 + sel / 2, j * sel + sel / 2, R, 0, 6.2832); x.fill(); }
    HT.set(kunci, c); return c; }
  function sobekPath(x, y, w, h, seed) { const r = rng(seed * 53 + 7), st = 12; OVC.beginPath(); OVC.moveTo(x, y);
    for (let i = 0; i <= w; i += st) OVC.lineTo(x + i, y + (r() - .5) * 6); for (let i = 0; i <= h; i += st) OVC.lineTo(x + w + (r() - .5) * 6, y + i);
    for (let i = w; i >= 0; i -= st) OVC.lineTo(x + i, y + h + (r() - .5) * 6); for (let i = h; i >= 0; i -= st) OVC.lineTo(x + (r() - .5) * 6, y + i); OVC.closePath(); }
  /* foto potong: o = {x, y, w, h, putar, gaya: 'warna'|'abu'|'titik', tepi, sobek, seed, t, masuk, dari, z, fx, fy, tint, ket} */
  function foto(im, o) { if (!im) return; const al = o.al == null ? 1 : o.al; if (al <= .01) return; const t = o.t || 0, j = gy(t, o.seed || 1, o.goyang == null ? 1 : o.goyang);
    let dx = 0, dy = 0; if (o.masuk != null) { const k = seg(t, o.masuk, o.masuk + .6); if (k <= 0) return; const e = balik(k), arah = {kiri: [-1, 0], kanan: [1, 0], atas: [0, -1], bawah: [0, 1]}[o.dari || 'bawah']; dx = arah[0] * (1 - e) * 1100; dy = arah[1] * (1 - e) * 800; }
    const {x, y, w, h} = o, p = o.tepi == null ? 14 : o.tepi, kh = o.ket ? 52 : 0;
    OVC.save(); OVC.globalAlpha = al; OVC.translate(x + w / 2 + dx + j.x, y + h / 2 + dy + j.y); OVC.rotate((o.putar || 0) * DEG + j.a); OVC.translate(-w / 2, -h / 2);
    OVC.shadowColor = 'rgba(40,30,20,.38)'; OVC.shadowBlur = 24; OVC.shadowOffsetY = 12; OVC.fillStyle = '#FBF8F1';
    if (o.sobek) sobekPath(-p, -p, w + 2 * p, h + 2 * p + kh, o.seed || 1); else { OVC.beginPath(); OVC.rect(-p, -p, w + 2 * p, h + 2 * p + kh); } OVC.fill(); OVC.shadowColor = 'transparent';
    const src = o.gaya === 'titik' ? halftone(im, o.tinta, o.latar, o.sel) : im, s = Math.max(w / src.width, h / src.height) * (o.z || 1), sw = w / s, sh = h / s;
    const sx = (src.width - sw) * (o.fx == null ? .5 : o.fx), sy = (src.height - sh) * (o.fy == null ? .5 : o.fy);
    if (o.gaya === 'abu') OVC.filter = 'grayscale(1) contrast(1.15) brightness(1.04)';
    OVC.drawImage(src, sx, sy, sw, sh, 0, 0, w, h); OVC.filter = 'none';
    if (o.tint) { OVC.globalCompositeOperation = 'multiply'; OVC.fillStyle = o.tint; OVC.fillRect(0, 0, w, h); OVC.globalCompositeOperation = 'source-over'; }
    if (o.ket) { OVC.font = "600 22px 'Open Sans'"; OVC.fillStyle = '#4A4F56'; OVC.textAlign = 'left'; OVC.fillText(o.ket, 0, h + 40); }
    OVC.restore(); }
  /* selotip kertas krem semi-transparan, ujung bergerigi */
  function selotip(x, y, sudut, al = 1, w = 150, h = 42) { if (al <= .01) return; const r = rng((x * 7 + y * 3) | 0); OVC.save(); OVC.globalAlpha = al * .85; OVC.translate(x, y); OVC.rotate(sudut * DEG);
    OVC.fillStyle = 'rgba(232,222,190,.88)'; OVC.beginPath(); OVC.moveTo(-w / 2, -h / 2); OVC.lineTo(w / 2, -h / 2);
    for (let i = -h / 2; i <= h / 2; i += 6) OVC.lineTo(w / 2 + (r() - .5) * 8, i); OVC.lineTo(-w / 2, h / 2); for (let i = h / 2; i >= -h / 2; i -= 6) OVC.lineTo(-w / 2 + (r() - .5) * 8, i); OVC.closePath(); OVC.fill();
    OVC.globalAlpha = al * .15; OVC.fillStyle = '#fff'; OVC.fillRect(-w / 2, -h / 2, w, h * .35); OVC.restore(); }
  /* label tempel (pita hitam, teks terang). k = 0..1 pita terbentang */
  function label(s, x, y, o = {}) { const al = o.al == null ? 1 : o.al; if (al <= .01) return 0; const j = gy(o.t || 0, o.seed || 3, .7), f = o.font || "500 25px 'Montserrat'", w = UI.lebar(s, f, '3px') + 44, h = 56, k = o.k == null ? 1 : clamp(o.k);
    OVC.save(); OVC.translate(x + j.x, y + j.y); OVC.rotate((o.putar == null ? -1.5 : o.putar) * DEG + j.a); OVC.globalAlpha = al;
    OVC.shadowColor = 'rgba(40,30,20,.3)'; OVC.shadowBlur = 10; OVC.shadowOffsetY = 4; OVC.fillStyle = o.latar || TINTA; OVC.fillRect(0, -h / 2, w * k, h); OVC.shadowColor = 'transparent';
    OVC.beginPath(); OVC.rect(0, -h / 2, w * k, h); OVC.clip(); OVC.font = f; if ('letterSpacing' in OVC) OVC.letterSpacing = '3px'; OVC.fillStyle = o.warna || '#F4EEE3'; OVC.textBaseline = 'middle'; OVC.fillText(s, 22, 2); OVC.restore(); return w; }
  /* stabilo kuning (gambar SEBELUM teksnya). k = kemajuan sapuan */
  function stabilo(x, y, w, h, k, al = 1, warna = KUNING) { if (k <= 0 || al <= .01) return; const r = rng((x * 5 + y) | 0), xe = x + w * clamp(k);
    OVC.save(); OVC.globalAlpha = al * .9; OVC.globalCompositeOperation = 'multiply'; OVC.fillStyle = warna; OVC.beginPath(); OVC.moveTo(x - 4, y + r() * 5); OVC.lineTo(xe, y + r() * 5); OVC.lineTo(xe + 3, y + h - r() * 5); OVC.lineTo(x - 6, y + h - r() * 5); OVC.closePath(); OVC.fill(); OVC.restore(); }
  /* coretan tangan merah, tergambar sampai fraksi k */
  function coret(x0, y0, x1, y1, k, al = 1, warna = MERAH, lw = 9) { if (k <= 0 || al <= .01) return; const n = 30, r = rng((x0 * 3 + y0) | 0), P = [];
    for (let i = 0; i <= n; i++) { const u = i / n; P.push([lerp(x0, x1, u), lerp(y0, y1, u) + Math.sin(u * 7) * 3 + (r() - .5) * 2]); }
    OVC.save(); OVC.globalAlpha = al; OVC.strokeStyle = warna; OVC.lineWidth = lw; OVC.lineCap = 'round'; OVC.beginPath(); const m = Math.max(1, Math.floor(clamp(k) * n)); for (let i = 0; i <= m; i++) i ? OVC.lineTo(P[i][0], P[i][1]) : OVC.moveTo(P[i][0], P[i][1]); OVC.stroke(); OVC.restore(); }
  /* lingkaran tangan (sedikit lewat dari satu putaran) */
  function lingkar(cx, cy, rx, ry, k, al = 1, warna = MERAH, lw = 6) { if (k <= 0 || al <= .01) return; OVC.save(); OVC.globalAlpha = al; OVC.strokeStyle = warna; OVC.lineWidth = lw; OVC.lineCap = 'round'; OVC.beginPath();
    const N = 70, n = Math.floor(N * 1.1 * clamp(k)); for (let i = 0; i <= n; i++) { const a = -2.3 + i / N * 6.2832, f = 1 + .05 * Math.sin(i * .35); const px = cx + Math.cos(a) * rx * f, py = cy + Math.sin(a) * ry * f; i ? OVC.lineTo(px, py) : OVC.moveTo(px, py); } OVC.stroke(); OVC.restore(); }
  /* grafik satuan bergambar: o = {x, y, kol, n, isi (0..n, pecahan = ikon sedang muncul), w, h, gx, gy, ikon(x, y, w, h, k, i)} */
  function satuan(o) { for (let i = 0; i < o.n; i++) { const c = i % o.kol, r = Math.floor(i / o.kol); o.ikon(o.x + c * (o.w + o.gx), o.y + r * (o.h + o.gy), o.w, o.h, clamp(o.isi - i), i); } }
  /* untai bola beton versi tinta: 2 × Ø20 cm + 2 × Ø40 cm, sk = px per cm (ukuran berbanding benar), dengan penggaris 1 m */
  function untai(t, al, x, y, sk, berat) { if (al <= .01) return; const S = [[20, '±18 kg'], [20, '±18 kg'], [40, '±80 kg'], [40, '±80 kg']], gap = 16; let yy = y;
    const tot = S.reduce((a, [d]) => a + d * sk, 0) + gap * 3;
    OVC.save(); OVC.globalAlpha = al; OVC.strokeStyle = TINTA; OVC.lineWidth = 3; OVC.beginPath(); OVC.moveTo(x, y - 60); OVC.lineTo(x, y + tot + 30); OVC.stroke();
    S.forEach(([d, kg], i) => { const R = d / 2 * sk, cy = yy + R, k = E.out(seg(t, UNT0 + i * .25, UNT0 + i * .25 + .5));   /* bola muncul satu per satu mulai untaiMulai(t0) */ const rr = R * (.6 + .4 * k);
      OVC.globalAlpha = al * k; OVC.fillStyle = '#C9C3B6'; OVC.beginPath(); OVC.arc(x, cy, rr, 0, 6.2832); OVC.fill();
      OVC.save(); OVC.beginPath(); OVC.arc(x, cy, rr, 0, 6.2832); OVC.clip(); OVC.fillStyle = 'rgba(30,35,41,.22)'; OVC.beginPath(); OVC.arc(x - rr * .35, cy - rr * .35, rr * 1.15, 0, 6.2832); OVC.arc(x, cy, rr * 1.6, 0, 6.2832, true); OVC.fill('evenodd'); OVC.restore();
      OVC.strokeStyle = TINTA; OVC.lineWidth = 3; OVC.beginPath(); OVC.arc(x, cy, rr, 0, 6.2832); OVC.stroke();
      /* garis ukur diameter di kanan */ const xd = x + 20 * sk + 40; OVC.lineWidth = 2; OVC.beginPath(); OVC.moveTo(xd, cy - R); OVC.lineTo(xd, cy + R); OVC.moveTo(xd - 8, cy - R); OVC.lineTo(xd + 8, cy - R); OVC.moveTo(xd - 8, cy + R); OVC.lineTo(xd + 8, cy + R); OVC.stroke();
      OVC.setLineDash([3, 5]); OVC.globalAlpha = al * k * .5; OVC.beginPath(); OVC.moveTo(x + R, cy - R); OVC.lineTo(xd, cy - R); OVC.moveTo(x + R, cy + R); OVC.lineTo(xd, cy + R); OVC.stroke(); OVC.setLineDash([]);
      OVC.globalAlpha = 1; UI.tulis(`Ø ${d} cm`, xd + 22, cy + 4, "700 28px 'Open Sans'", TINTA, al * k); if (berat) UI.tulis(kg, xd + 22, cy + 34, "600 22px 'Open Sans'", '#6B6F74', al * k * berat);
      yy = cy + R + gap; });
    /* penggaris 1 m di kiri */ const xr = x - 20 * sk - 70, h1 = 100 * sk; OVC.globalAlpha = al; OVC.strokeStyle = TINTA; OVC.lineWidth = 2; OVC.beginPath(); OVC.moveTo(xr, y); OVC.lineTo(xr, y + h1);
    for (let c = 0; c <= 100; c += 10) { const L = c % 50 ? 8 : 16; OVC.moveTo(xr, y + c * sk); OVC.lineTo(xr + L, y + c * sk); } OVC.stroke(); OVC.restore();
    UI.tulis('1 m', xr - 14, y + h1 / 2 + 8, "700 24px 'Open Sans'", TINTA, al, {rata: 'right'}); }
  let UNT0 = 0; const untaiMulai = t0 => { UNT0 = t0; };
  /* kamera dorong pelan untuk mode kertas: panggil dorong(z, fx, fy) ... selesai() */
  function dorong(z, fx = 960, fy = 540) { OVC.save(); OVC.translate(fx, fy); OVC.scale(z, z); OVC.translate(-fx, -fy); }
  const selesai = () => OVC.restore();
  return {TINTA, MERAH, KUNING, gy, balik, kertas, butir, halftone, foto, selotip, label, stabilo, coret, lingkar, satuan, untai, untaiMulai, dorong, selesai};
})();
