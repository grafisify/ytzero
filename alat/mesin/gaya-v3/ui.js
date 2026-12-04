/* ---------------- [UI] SISTEM DESAIN v3 (Ep 6, revisi pemilik 3 Des 2026: huruf tipis & elegan, teks seminimal mungkin) ----------------
   Semua teks adegan lewat sini supaya ukuran, letak, warna, dan gerak masuk seragam.
   Dua mode: 'gelap' (peta/penampang/grafik) dan 'kertas' (kolase ala Vox, vox.js).
   Nama global: UI */
const UI = (function () {
  const T = {
    gelap: {teks: '#F4EEE3', redup: '#9FB3C4', isi: '#C9D6E2', kick: '#8FB8D4', data: '#FFC857', bahaya: '#F0884F', info: '#7EC4E8', garis: 'rgba(201,214,226,.35)', kredit: 'rgba(228,236,244,.62)'},
    kertas: {teks: '#1E2329', redup: '#6B6F74', isi: '#3A4048', kick: '#D9442B', data: '#D9442B', bahaya: '#D9442B', info: '#2F6FA8', garis: 'rgba(30,35,41,.35)', kredit: 'rgba(30,35,41,.62)'}};
  const F = {angka: "200 150px 'Montserrat'", satuan: "300 44px 'Montserrat'", judul: "300 60px 'Montserrat'", kick: "500 19px 'Open Sans'", isi: "400 30px 'Open Sans'",
    cJ: "400 28px 'Montserrat'", cS: "400 22px 'Open Sans'", kredit: "400 19px 'Open Sans'", serif: "400 66px 'Source Serif 4'"};
  let M = T.gelap, nm = 'gelap';
  const mode = m => { M = T[m]; nm = m; };
  /* gerak masuk seragam: naik 18 px + pudar 0,45 dtk; keluar pudar 0,3 dtk */
  const masuk = (t, a, b, f = .45, g = .3) => { if (t < a || t > b) return {al: 0, dy: 0}; const k = E.out(clamp((t - a) / f)), o = b - t < g ? (b - t) / g : 1; return {al: k * o, dy: (1 - k) * 18}; };
  function tulis(s, x, y, font, warna, al, o = {}) { if (al <= .01 || !s) return; OVC.save(); OVC.globalAlpha = al; OVC.font = font; OVC.fillStyle = warna; OVC.textAlign = o.rata || 'left'; OVC.textBaseline = 'alphabetic';
    if ('letterSpacing' in OVC) OVC.letterSpacing = o.spasi || '0px';
    if (nm === 'gelap' && !o.polos) { OVC.shadowColor = 'rgba(0,0,0,.45)'; OVC.shadowBlur = 14; OVC.shadowOffsetY = 2; }
    OVC.fillText(s, x, y); OVC.restore(); }
  const lebar = (s, font, spasi) => { OVC.save(); OVC.font = font; if ('letterSpacing' in OVC) OVC.letterSpacing = spasi || '0px'; const w = OVC.measureText(s).width; OVC.restore(); return w; };
  function bungkus(s, font, maxW) { const kata = String(s).split(' '), baris = []; let b = ''; kata.forEach(k => { const c = b ? b + ' ' + k : k; if (lebar(c, font) > maxW && b) { baris.push(b); b = k; } else b = c; }); if (b) baris.push(b); return baris; }
  /* bayang lembut di belakang teks (hanya mode gelap), ganti text-shadow tebal */
  /* elips mengikuti bentuk blok teks (bukan lingkaran), supaya tidak tampak sebagai bulatan gelap */
  function scrim(x, y, w, h, al) { if (al <= .01 || nm !== 'gelap') return; OVC.save(); OVC.globalAlpha = al; const cx = x + w * .5, cy = y + h * .5, R = w * .75;
    OVC.translate(cx, cy); OVC.scale(1, Math.max(.25, (h * 1.4) / (2 * R)));
    const g = OVC.createRadialGradient(0, 0, 0, 0, 0, R); g.addColorStop(0, 'rgba(5,10,18,.62)'); g.addColorStop(.6, 'rgba(5,10,18,.38)'); g.addColorStop(1, 'rgba(5,10,18,0)');
    OVC.fillStyle = g; OVC.fillRect(-R, -R, 2 * R, 2 * R); OVC.restore(); }
  /* blok judul adegan: kicker + garis aksen + judul (dibungkus) + sub. Default kiri atas (120, 150). */
  function judul(t, o) { const m = masuk(t, o.a, o.b); if (m.al <= .01) return; const x = o.x == null ? 120 : o.x, w = o.lebar || 900, rata = o.rata || 'left', fJ = o.fontJ || F.judul, lh = o.lh || 70;
    let y = (o.y == null ? 150 : o.y) + m.dy; const bJ = bungkus(o.judul || '', fJ, w), bS = o.sub ? bungkus(o.sub, F.isi, w) : [];
    if (o.scrim) scrim(x - 40, y - 60, w + 80, (o.kick ? 86 : 0) + bJ.length * lh + bS.length * 44 + 60, m.al * o.scrim);
    if (o.kick) { tulis(o.kick.toUpperCase(), x, y, F.kick, o.warnaKick || M.kick, m.al, {spasi: '5px', rata});
      const k = E.out(seg(t, o.a + .1, o.a + .7)), rx = rata === 'center' ? x - 36 * k : rata === 'right' ? x - 72 * k : x;
      OVC.save(); OVC.globalAlpha = m.al; OVC.fillStyle = o.aksen || M.data; OVC.fillRect(rx, y + 20, 72 * k, 1.5); OVC.restore(); y += 88; }
    bJ.forEach((s, i) => tulis(s, x, y + i * lh, fJ, o.warnaJ || M.teks, m.al * sstep(o.a + .08 * i, o.a + .08 * i + .4, t), {rata}));
    y += (bJ.length - 1) * lh;
    if (bS.length) { const ms = masuk(t, o.subA == null ? o.a + .4 : o.subA, o.b); bS.forEach((s, i) => tulis(s, x, y + 60 + i * 44 + ms.dy, F.isi, o.warnaSub || M.isi, ms.al, {rata})); } }
  /* angka besar (kiri bawah default). nilai angka -> dihitung naik selama o.hitung = [t0, t1] */
  function angka(t, o) { const m = masuk(t, o.a, o.b); if (m.al <= .01) return; const x = o.x == null ? 120 : o.x, y = (o.y == null ? 880 : o.y) + m.dy, fA = o.font || F.angka;
    const k = o.hitung ? E.out(seg(t, o.hitung[0], o.hitung[1])) : 1, v = typeof o.nilai === 'number' ? (o.awalan || '') + ribu(Math.round(o.nilai * k)) : o.nilai;
    if (o.scrim) scrim(x - 40, y - 230, 1000, 400, m.al * o.scrim);
    if (o.kick) { tulis(o.kick.toUpperCase(), x, y - 150, F.kick, M.kick, m.al, {spasi: '5px'}); OVC.save(); OVC.globalAlpha = m.al; OVC.fillStyle = o.warna || M.data; OVC.fillRect(x, y - 130, 72 * E.out(seg(t, o.a + .1, o.a + .7)), 1.5); OVC.restore(); }
    tulis(v, x, y, fA, o.warna || M.data, m.al);
    if (o.satuan) tulis(o.satuan, x + lebar(v, fA) + 22, y, F.satuan, M.teks, m.al);
    (o.sub || []).forEach(([s, a, warna], j) => { const ms = masuk(t, a, o.b); bungkus(s, F.isi, o.lebarSub || 820).forEach((b, i) => tulis(b, x, y + 64 + j * 50 + i * 42 + ms.dy, F.isi, warna || M.isi, ms.al)); }); }
  /* callout: titik berdenyut di sasaran + garis penunjuk tergambar + judul/sub di ujungnya. ke = [x,y] sasaran, di = [x,y] ujung garis */
  function callout(t, o) { const m = masuk(t, o.a, o.b); if (m.al <= .01) return; const [tx, ty] = o.ke, [lx, ly] = o.di, w = o.warna || M.teks, kanan = lx >= tx, dir = kanan ? 1 : -1;
    const wl = Math.max(lebar(o.judul, F.cJ), o.sub ? lebar(o.sub, F.cS) : 0) + 10, L1 = Math.hypot(lx - tx, ly - ty), d = E.io(seg(t, o.a, o.a + .7)) * (L1 + wl);
    OVC.save(); OVC.globalAlpha = m.al; OVC.fillStyle = w; OVC.beginPath(); OVC.arc(tx, ty, 7, 0, 6.2832); OVC.fill();
    const p = ((t - o.a) % 1.8) / 1.8; OVC.globalAlpha = m.al * (1 - p) * .7; OVC.strokeStyle = w; OVC.lineWidth = 2; OVC.beginPath(); OVC.arc(tx, ty, 8 + 24 * p, 0, 6.2832); OVC.stroke();
    if (nm === 'gelap') { OVC.shadowColor = 'rgba(0,0,0,.6)'; OVC.shadowBlur = 8; }
    OVC.globalAlpha = m.al; OVC.lineWidth = 1.5; OVC.beginPath(); OVC.moveTo(tx, ty);
    if (d <= L1) OVC.lineTo(tx + (lx - tx) * d / L1, ty + (ly - ty) * d / L1); else { OVC.lineTo(lx, ly); OVC.lineTo(lx + dir * (d - L1), ly); } OVC.stroke(); OVC.restore();
    const al2 = m.al * sstep(o.a + .4, o.a + .8, t), rata = kanan ? 'left' : 'right', xt = lx + dir * 4;
    if (o.scrim) scrim(kanan ? lx : lx - wl, ly - 50, wl, 100, al2 * o.scrim);
    tulis(o.judul, xt, ly - 14, F.cJ, w, al2, {rata}); if (o.sub) tulis(o.sub, xt, ly + 34, F.cS, M.isi, al2, {rata}); }
  /* lencana kejujuran visual, kanan atas */
  function lencana(s, al = 1) { if (al <= .01 || !s) return; s = s.toUpperCase(); const f = "500 16px 'Open Sans'", w = lebar(s, f, '3px') + 36, x = W - 120 - w, y = 70;
    OVC.save(); OVC.globalAlpha = al; rrect(x, y, w, 36, 18); OVC.fillStyle = nm === 'gelap' ? 'rgba(8,15,26,.72)' : 'rgba(30,35,41,.06)'; OVC.fill(); OVC.strokeStyle = M.garis; OVC.lineWidth = 1.5; OVC.stroke(); OVC.restore();
    tulis(s, x + 18, y + 24, f, M.redup, al, {spasi: '3px', polos: true}); }
  /* kredit kiri bawah + penanda bab kanan bawah; di mode gelap diberi pita gelap tipis agar terbaca di atas foto */
  function kaki(kreditTeks, babNo, babNama, al = 1) { if (al <= .01) return;
    if (nm === 'gelap') { OVC.save(); OVC.globalAlpha = al; const g = OVC.createLinearGradient(0, H - 150, 0, H); g.addColorStop(0, 'rgba(4,8,15,0)'); g.addColorStop(1, 'rgba(4,8,15,.72)'); OVC.fillStyle = g; OVC.fillRect(0, H - 150, W, 150); OVC.restore(); }
    if (kreditTeks) tulis(kreditTeks, 120, H - 48, F.kredit, M.kredit, al, {polos: true});
    if (babNo != null) tulis(`${String(babNo).padStart(2, '0')}  ·  ${babNama}`.toUpperCase(), W - 120, H - 48, "500 16px 'Open Sans'", M.kredit, al * .85, {rata: 'right', spasi: '4px', polos: true}); }
  /* grafik batang bersih. P = [{lab, sub, v | [lo, hi], t0, warna, teks}] */
  function grafikBatang(t, o) { const al = o.al == null ? 1 : o.al; if (al <= .01) return; const n = o.P.length, gap = o.w / n, bw = Math.min(200, gap * .42), yb = o.y + o.h, Y = v => yb - v / o.ymax * o.h, X = i => o.x + gap * (i + .5);
    OVC.save(); OVC.globalAlpha = al; OVC.setLineDash([3, 9]); OVC.strokeStyle = nm === 'gelap' ? 'rgba(201,214,226,.16)' : 'rgba(30,35,41,.16)'; OVC.lineWidth = 1.5;
    (o.grid || []).forEach(v => { OVC.beginPath(); OVC.moveTo(o.x, Y(v)); OVC.lineTo(o.x + o.w, Y(v)); OVC.stroke(); }); OVC.setLineDash([]);
    OVC.strokeStyle = M.garis; OVC.lineWidth = 2; OVC.beginPath(); OVC.moveTo(o.x, yb); OVC.lineTo(o.x + o.w, yb); OVC.stroke(); OVC.restore();
    (o.grid || []).forEach(v => tulis(ribu(v), o.x - 18, Y(v) + 8, "600 22px 'Open Sans'", M.redup, al * .85, {rata: 'right', polos: true}));
    if (o.satuan) tulis(o.satuan, o.x - 18, o.y - 40, "700 22px 'Open Sans'", M.redup, al, {rata: 'left', polos: true});
    const puncak = [];
    o.P.forEach((p, i) => { const k = E.out(seg(t, p.t0, p.t0 + 1.1)), cx = X(i), lo = Array.isArray(p.v) ? p.v[0] : p.v, hi = Array.isArray(p.v) ? p.v[1] : p.v, c = p.warna || M.data;
      puncak.push([cx, Y(hi), k]); if (k <= 0) return;
      OVC.save(); OVC.globalAlpha = al; const hLo = (yb - Y(lo)) * k; rrect(cx - bw / 2, yb - Math.max(hLo, 4), bw, Math.max(hLo, 4), 4); OVC.fillStyle = c; OVC.fill();
      if (hi > lo) { const hh = (Y(lo) - Y(hi)) * k; OVC.globalAlpha = al * .3; OVC.fillStyle = c; OVC.fillRect(cx - bw / 2, Y(lo) - hh, bw, hh); OVC.globalAlpha = al; OVC.setLineDash([6, 6]); OVC.strokeStyle = c; OVC.lineWidth = 2; OVC.strokeRect(cx - bw / 2, Y(lo) - hh, bw, hh); OVC.setLineDash([]); }
      OVC.restore();
      const yt = (hi > lo ? Y(lo) - (Y(lo) - Y(hi)) * k : yb - Math.max(hLo, 4)) - 24;
      tulis(p.teks || ribu(Math.round(lo * k)), cx, yt, "300 44px 'Montserrat'", M.teks, al * k, {rata: 'center'});
      tulis(p.lab, cx, yb + 50, "400 26px 'Open Sans'", M.teks, al * k, {rata: 'center'});
      if (p.sub) tulis(p.sub, cx, yb + 86, "600 22px 'Open Sans'", M.redup, al * k, {rata: 'center'}); });
    return {X, Y, puncak}; }
  return {T, F, mode, masuk, tulis, lebar, bungkus, scrim, judul, angka, callout, lencana, kaki, grafikBatang, get M() { return M; }, get nama() { return nm; }};
})();
