/* ---------------- [PX] KAMERA PARALAKS 2D (gaya v2) ----------------
   Satu kamera maya per adegan (hanyut pelan + geser + dorong). Tiap lapisan digeser sebanding kedalamannya d:
   d = 0 menempel di layar (HUD), 0,1–0,3 latar jauh & teks, 0,5–0,7 ilustrasi utama, ≥1 latar depan.
   Hasilnya: selalu ada gerak halus, dan lapisan dekat bergerak lebih jauh daripada lapisan jauh.
   Nama global: PX */
const PX = (function () {
  let C = {x: 0, y: 0, z: 1};
  const kv = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  /* u = progres adegan 0..1; o = {ax, ay (amplitudo hanyut px), geser, angkat (px sepanjang adegan), dorong (zoom tambahan), seed} */
  function kamera(t, u, o = {}) { const ax = o.ax == null ? 34 : o.ax, ay = o.ay == null ? 14 : o.ay, s = o.seed || 0, e = E.io(clamp(u));
    C = {x: ax * Math.sin(t * .21 + s) + (o.geser == null ? 40 : o.geser) * (e - .5), y: ay * Math.sin(t * .17 + s * 1.7) + (o.angkat || 0) * (e - .5), z: 1 + (o.dorong == null ? .045 : o.dorong) * e}; return C; }
  function buka(d) { const s = 1 + (C.z - 1) * d; OVC.save(); OVC.translate(960, 540); OVC.scale(s, s); OVC.translate(-960 - C.x * d, -540 - C.y * d); }
  const tutup = () => OVC.restore();
  function lapis(d, fn) { buka(d); try { fn(); } finally { tutup(); } }
  /* titik (x, y) di lapisan d -> koordinat layar (untuk ujung callout yang menempel di layar) */
  function ke(x, y, d) { const s = 1 + (C.z - 1) * d; return [960 + (x - 960 - C.x * d) * s, 540 + (y - 540 - C.y * d) * s]; }
  /* debu cahaya melayang di 3 kedalaman (bokeh): selalu bergerak, makin dekat makin besar, kabur, dan cepat */
  function debu(t, al = 1, o = {}) { if (al <= .01) return; const n = o.n || 46, warna = o.warna || '255,226,184', r = rng(o.seed || 77);
    OVC.save(); for (let i = 0; i < n; i++) { const d = .25 + 1.2 * r() * r(), bx = r() * 2200 - 140, by = r() * 1300 - 110, v = (6 + 14 * r()) * d, R = (1.2 + 2.6 * r()) * (.6 + d * 1.6), f = r() * 6.28, a = (.10 + .22 * r()) * (d > 1 ? .7 : 1);
      const x = ((bx + 18 * Math.sin(t * .4 + f) - C.x * d) % 2200 + 2200) % 2200 - 140, y = ((by - t * v - C.y * d) % 1300 + 1300) % 1300 - 110, kedip = .75 + .25 * Math.sin(t * 1.3 + f * 3);
      const g = OVC.createRadialGradient(x, y, 0, x, y, R * (d > .9 ? 3 : 1.8)); g.addColorStop(0, `rgba(${warna},${(a * kedip * al).toFixed(3)})`); g.addColorStop(d > .9 ? .25 : .5, `rgba(${warna},${(a * kedip * al * .5).toFixed(3)})`); g.addColorStop(1, `rgba(${warna},0)`);
      OVC.fillStyle = g; OVC.beginPath(); OVC.arc(x, y, R * (d > .9 ? 3 : 1.8), 0, 6.2832); OVC.fill(); } OVC.restore(); }
  /* garis kontur topografi samar untuk latar gelap (grafik, judul): disimpan sekali, hanyut pelan */
  let KON = null;
  function buatKontur() { const c = kv(2400 * 2, 1400 * 2), x = c.getContext('2d'); x.scale(2, 2); x.lineWidth = 1.4;
    for (let i = 0; i < 22; i++) { const y0 = 40 + i * 62; x.strokeStyle = `rgba(143,184,212,${i % 4 ? .055 : .10})`; x.beginPath();
      for (let xx = 0; xx <= 2400; xx += 12) { const y = y0 + 34 * Math.sin(xx * .0026 + i * .7) + 16 * Math.sin(xx * .0071 + i * 1.9) + 8 * Math.sin(xx * .017 + i); xx ? x.lineTo(xx, y) : x.moveTo(xx, y); } x.stroke(); }
    return c; }
  function kontur(t, al = 1) { if (al <= .01) return; if (!KON) KON = buatKontur(); OVC.save(); OVC.globalAlpha = al; OVC.drawImage(KON, -240 + 30 * Math.sin(t * .05), -160 + 14 * Math.sin(t * .07), 2400, 1400); OVC.restore(); }
  return {kamera, buka, tutup, lapis, ke, debu, kontur, get C() { return C; }};
})();
