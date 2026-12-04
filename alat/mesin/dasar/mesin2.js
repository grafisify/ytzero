/* ---------------- [G2] ALAT BERSAMA SEMUA BAB (Ep 5) ----------------
   Nama global: SG sa sb TK win GEL3 KREDIT3 kredit HUD3 hudBuat hudBangun hudFrame judulBangun judulFrame tempel labelUtama PATOKAN PAT_EL patokan */
const SG = window.SEG || [], sa = i => SG[i] ? SG[i].a : 0, sb = i => SG[i] ? SG[i].b : 0;
const TK = (w, n = 0) => { const k = (window.KATA || []).filter(k => k.w.toLowerCase().replace(/[^a-z0-9]/g, '').startsWith(w))[n]; return k ? k.t0 : 0; };
const win = (t, a, b, f = .6) => sstep(a, a + f, t) * (1 - sstep(b - f, b, t));
const GEL3 = $('#gelap'), KREDIT3 = $('#kredit');
const KREDIT_DASAR = 'Relief: Terrain Tiles (Mapzen / AWS; SRTM, GEBCO) · tinggi dilebihkan ×3 · lampu kota: ilustrasi · kolam Lusi digambar menurut perkiraan letak (data SRTM direkam tahun 2000)';
function kredit(tambahan) { const h = KREDIT_DASAR + (tambahan ? ' · ' + tambahan : ''); if (KREDIT3._h !== h) { KREDIT3._h = h; KREDIT3.innerHTML = h; } }
kredit('');

/* ---- kartu HUD kiri-bawah: satu ide per layar. Daftar: {a, b, kick, bahaya, ttl | num, sub, ttlA, subA} ----
   num = HTML angka besar (boleh berisi <span class="ak" id="..."> untuk hitungan); ttlA/subA = waktu judul/sub muncul (ikut VO) */
const HUD3 = [];
function hudBuat(daftar) { daftar.forEach(d => { const el = mk('div', 'hud'); el.innerHTML = `<div class="kick${d.bahaya ? ' bahaya' : ''}">${d.kick}</div><div class="rule"></div>` +
    (d.num != null ? `<div class="num">${d.num}</div>` : `<div class="ttl">${d.ttl}</div>`) + `<div class="sub">${d.sub || ''}</div>`; HUD3.push({d, el}); }); }
function hudBangun(tl) { HUD3.forEach(({d, el}) => { const k = el.children[0], r = el.children[1], u = el.children[2], s = el.children[3], a = d.a, b = d.b, tA = clamp(d.ttlA == null ? a + .18 : d.ttlA, a + .1, Math.max(a + .1, b - 1.0)), sA = clamp(d.subA == null ? a + .5 : d.subA, a + .2, Math.max(a + .2, b - .8));   /* judul/sub tidak boleh muncul sebelum kartunya atau sesudah kartunya keluar */
  wIn(tl, k, a, {y: 60, d: .5, st: .04}); tl.fromTo(r, {width: 0}, {width: 132, duration: .7, ease: 'power3.out'}, a + .1);
  if (d.num != null) tl.fromTo(u, {opacity: 0, y: 46, filter: 'blur(14px)'}, {opacity: 1, y: 0, filter: 'blur(0px)', duration: .65, ease: 'power3.out'}, tA); else wIn(tl, u, tA, {st: .09});
  if (d.sub) wIn(tl, s, sA, {y: 50, d: .5, st: .03});
  wOut(tl, k, b, {st: .012}); tl.to(r, {width: 0, duration: .3, ease: 'power2.in'}, b);
  if (d.num != null) tl.to(u, {opacity: 0, y: -34, filter: 'blur(10px)', duration: .35, ease: 'power2.in'}, b); else wOut(tl, u, b);
  if (d.sub) wOut(tl, s, b, {st: .008}); }); }
function hudFrame(t) { let k = 0; HUD3.forEach(({d}) => { k = Math.max(k, win(t, d.a - .1, d.b + .5, .5)); }); $('#scrim').style.opacity = k; }

/* ---- judul tengah (judul episode / kartu besar) ---- */
function judulBangun(tl, a, b, kick, ttl, sub) { const J = $('#judulEp'), k = J.children[0], r = J.children[1], u = J.children[2], s = J.children[3]; k.textContent = kick; u.textContent = ttl; s.textContent = sub;
  wIn(tl, k, a, {y: 60, d: .6, st: .05}); tl.fromTo(r, {width: 0}, {width: 180, duration: .8, ease: 'power3.out'}, a + .15); wIn(tl, u, a + .3, {st: .14, d: .8, b: 16}); wIn(tl, s, a + 1.3, {y: 50, d: .6, st: .035});
  if (b != null) { wOut(tl, k, b); tl.to(r, {width: 0, duration: .3}, b); wOut(tl, u, b); wOut(tl, s, b, {st: .01}); }
  judulBangun._a = a; judulBangun._b = b == null ? 1e9 : b; }
function judulFrame(t) { $('#scrimJ').style.opacity = judulBangun._a == null ? 0 : sstep(judulBangun._a - .2, judulBangun._a + .9, t) * (1 - sstep(judulBangun._b, judulBangun._b + .5, t)); }

/* ---- label ---- */
function tempel(el, x, y, al) { el.style.opacity = al.toFixed(3); el.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; }
/* label utama (krem, bergaris penunjuk): const L = labelUtama('Cisarua'); L.atur(p3, al) */
function labelUtama(teks) { const el = mk('div', 'plab', null, teks); return {el, atur(p, al, tg = 78) { const s = keLayarP(p); if (!s.ok || al <= .01) { tempel(el, 0, 0, 0); return s; }
  OVC.strokeStyle = `rgba(244,238,227,${(.85 * al).toFixed(3)})`; OVC.lineWidth = 1.6; OVC.beginPath(); OVC.moveTo(s.x, s.y - 10); OVC.lineTo(s.x, s.y - 10 - tg); OVC.stroke();
  OVC.fillStyle = `rgba(255,232,206,${al.toFixed(3)})`; OVC.beginPath(); OVC.arc(s.x, s.y, 5.5, 0, 6.2832); OVC.fill();
  tempel(el, clamp(s.x - el.offsetWidth * .5, AMAN.kiri, AMAN.kanan - el.offsetWidth), s.y - 10 - tg - 36, al); return s; }}; }

/* LABEL PATOKAN (permintaan pemilik 2026-11-29): gunung = segitiga + nama, kota = titik + nama. Tenang, sekunder, biru pucat.
   Puncak dicek di data ketinggian (panggang_jatim.py): Arjuno 3.315/3.339 m, Welirang 3.138/3.156, Penanggungan 1.626/1.653, Kelud 1.694/1.731 (data/resmi). */
const PATOKAN = {
  'G. Arjuno': [112.590, -7.766, 'g'], 'G. Welirang': [112.574, -7.733, 'g'], 'G. Penanggungan': [112.619, -7.615, 'g'], 'G. Kelud': [112.314, -7.935, 'g'],
  'Tengger–Bromo': [112.953, -7.942, 'g'],
  'Surabaya': [112.75, -7.265, 'k'], 'Sidoarjo': [112.718, -7.447, 'k'], 'Porong': [112.689, -7.545, 'k'], 'Gresik': [112.65, -7.16, 'k'], 'Mojokerto': [112.434, -7.472, 'k'],
  'Pasuruan': [112.905, -7.645, 'k'], 'Bangil': [112.79, -7.60, 'k'], 'Malang': [112.632, -7.98, 'k'], 'Pandaan': [112.69, -7.655, 'k'], 'Krian': [112.585, -7.41, 'k'],
  'Tanggulangin': [112.695, -7.495, 'k'], 'Jabon': [112.765, -7.555, 'k'], 'Kali Porong': [112.80, -7.565, 'w'],
  'SELAT MADURA': [112.98, -7.40, 'w'], 'MADURA': [112.95, -7.13, 'w'], 'JAWA TIMUR': [112.36, -7.62, 'w']};
const PAT_EL = {};
Object.keys(PATOKAN).forEach(n => { const [lo, la, j] = PATOKAN[n]; PAT_EL[n] = {el: mk('div', 'pat', null, n), p: diMedan(lo, la, j === 'g' ? .5 : .2), j}; });
/* patokan(t, [[nama, a, b], ...]) — memudar di tepi layar dan di area kartu HUD/kredit supaya tidak bertabrakan */
function patokan(t, daftar, hindar = []) { const pakai = {}, jend = {};
  /* nama yang sama boleh punya beberapa jendela waktu: ambil yang paling kuat */
  daftar.forEach(([n, a, b]) => { jend[n] = Math.max(jend[n] || 0, win(t, a, b, .7)); });
  Object.keys(jend).forEach(n => { const o = PAT_EL[n], s = keLayarP(o.p); let al = jend[n] * .86; if (!s.ok) al = 0;
    hindar.forEach(([x0, y0, x1, y1, k]) => { al *= 1 - k * sstep(x0 - 60, x0, s.x) * (1 - sstep(x1, x1 + 60, s.x)) * sstep(y0 - 50, y0, s.y) * (1 - sstep(y1, y1 + 50, s.y)); });
    al *= sstep(AMAN.kiri - 20, AMAN.kiri + 90, s.x) * (1 - sstep(AMAN.kanan - 150, AMAN.kanan - 20, s.x)) * sstep(60, 130, s.y);
    /* area kartu HUD kiri-bawah */
    al *= 1 - (1 - sstep(1150, 1290, s.x)) * sstep(H - 520, H - 440, s.y);
    /* area kredit */
    al *= 1 - sstep(H - 230, H - 170, s.y);
    pakai[n] = 1; if (al <= .01) { tempel(o.el, 0, 0, 0); return; }
    const w = o.el.offsetWidth; OVC.globalAlpha = al;
    if (o.j === 'g') { OVC.fillStyle = '#BFD3E6'; OVC.beginPath(); OVC.moveTo(s.x, s.y - 9); OVC.lineTo(s.x + 8, s.y + 5); OVC.lineTo(s.x - 8, s.y + 5); OVC.closePath(); OVC.fill(); tempel(o.el, s.x - w * .5, s.y - 44, al); }
    else if (o.j === 'w') { o.el.style.letterSpacing = '.3em'; o.el.style.fontSize = '22px'; o.el.style.color = '#8FB2CC'; tempel(o.el, s.x - w * .5, s.y - 12, al * .8); }
    else { OVC.strokeStyle = '#BFD3E6'; OVC.lineWidth = 2; OVC.beginPath(); OVC.arc(s.x, s.y, 5, 0, 6.2832); OVC.stroke(); OVC.fillStyle = 'rgba(191,211,230,.55)'; OVC.beginPath(); OVC.arc(s.x, s.y, 2.2, 0, 6.2832); OVC.fill(); tempel(o.el, s.x + 14, s.y - 12, al); }
    OVC.globalAlpha = 1; });
  Object.keys(PAT_EL).forEach(n => { if (!pakai[n]) tempel(PAT_EL[n].el, 0, 0, 0); }); }

/* ---- KLIPING (keputusan pemilik 2026-11-29): berita media DIGAMBAR ULANG sebagai potongan kertas (nama media, tanggal, judul persis; tanpa logo/foto).
   Tangkapan layar asli hanya untuk dokumen lembaga pemerintah dan halaman judul jurnal.
   const K = kliping({media, tanggal, judul (boleh <mark>…</mark>), kutipan, sumber, x, y, putar}); di frame: K.atur(t, a, b, tSorot) ---- */
const SERAT3 = (function () { const c = kanvas(240, 240), x = c.getContext('2d'), r = rng(1994); x.fillStyle = '#fff'; x.fillRect(0, 0, 240, 240);
  for (let i = 0; i < 5200; i++) { const v = 150 + r() * 90 | 0; x.fillStyle = `rgba(${v},${v - 8},${v - 22},${.10 + r() * .22})`; x.fillRect(r() * 240, r() * 240, 1 + r() * 2.4, 1); } return `url(${c.toDataURL()})`; })();
function kliping(o) { const el = mk('div', 'klip'); el.style.setProperty('--serat', SERAT3); if (o.x != null) el.style.left = o.x + 'px'; if (o.y != null) el.style.top = o.y + 'px'; if (o.lebar) el.style.width = o.lebar + 'px';
  el.innerHTML = `<div class="km"><span>${o.media}</span><span>${o.tanggal}</span></div><div class="kg"></div><div class="kj">${o.judul}</div>` + (o.kutipan ? `<div class="kk">${o.kutipan}</div>` : '') + `<div class="ks">${o.catatan || 'Kliping digambar ulang'} · sumber: ${o.sumber}</div>`;
  const putar = o.putar == null ? -2.4 : o.putar;
  return {el, atur(t, a, b, tSorot) { const ki = E.out(seg(t, a, a + .75)), ko = E.in(seg(t, b - .5, b)), al = Math.min(1, ki * 1.6) * (1 - ko);
    el.style.opacity = al.toFixed(3); if (al <= 0) return;
    el.style.transform = `translate(${((1 - ki) * 460 + ko * 380 + nz(t * .3, 11) * 3).toFixed(1)}px,${((1 - ki) * 40 - ko * 20 + nz(t * .27, 13) * 4).toFixed(1)}px) rotate(${(putar + (1 - ki) * 7 + ko * 3 + nz(t * .22, 17) * .35).toFixed(2)}deg) scale(${(.94 + .06 * ki).toFixed(3)})`;
    el.style.setProperty('--hl', E.io(seg(t, tSorot == null ? a + 1 : tSorot, (tSorot == null ? a + 1 : tSorot) + .7)).toFixed(3)); }}; }
