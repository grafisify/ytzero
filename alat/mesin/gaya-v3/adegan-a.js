/* ---------------- [G3] ALAT ADEGAN (Ep 4) ----------------
   Nama global: adeganDi celupAdegan latar2D teksOV panelKaca GBR muatGambar gambarPenuh bingkaiFoto urutanCira jamWIB panah2 garisHalus rrect kreditFoto ribu */
function adeganDi(t, D) { let n = D[0][1]; D.forEach(([a, nama]) => { if (t >= a) n = nama; }); return n; }
function celupAdegan(t, D) { let k = 0; D.slice(1).forEach(([a]) => { k = Math.max(k, 1 - Math.abs(t - a) / .32); }); return clamp(k); }
function latar2D(c0 = '#0c1626', c1 = '#060b14') { const g = OVC.createLinearGradient(0, 0, 0, H); g.addColorStop(0, c0); g.addColorStop(1, c1); OVC.fillStyle = g; OVC.fillRect(0, 0, W, H); }
const ribu = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
function teksOV(s, x, y, font, warna, al = 1, rata = 'left') { if (al <= .01) return; OVC.globalAlpha = al; OVC.font = font; OVC.fillStyle = warna; OVC.textAlign = rata; OVC.textBaseline = 'alphabetic';
  OVC.shadowColor = 'rgba(0,0,0,.85)'; OVC.shadowBlur = 8; OVC.fillText(s, x, y); OVC.shadowBlur = 0; OVC.globalAlpha = 1; OVC.textAlign = 'left'; }
function rrect(x, y, w, h, r) { OVC.beginPath(); OVC.moveTo(x + r, y); OVC.arcTo(x + w, y, x + w, y + h, r); OVC.arcTo(x + w, y + h, x, y + h, r); OVC.arcTo(x, y + h, x, y, r); OVC.arcTo(x, y, x + w, y, r); OVC.closePath(); }
function panelKaca(x, y, w, h, al, judul) { if (al <= .01) return; OVC.globalAlpha = al; rrect(x, y, w, h, 14);
  OVC.shadowColor = 'rgba(0,0,0,.55)'; OVC.shadowBlur = 40; OVC.fillStyle = 'rgba(8,14,26,.86)'; OVC.fill(); OVC.shadowBlur = 0; OVC.strokeStyle = 'rgba(191,211,230,.20)'; OVC.lineWidth = 1.2; OVC.stroke(); OVC.globalAlpha = 1;
  if (judul) teksOV(judul, x + 30, y + 46, "700 19px 'Open Sans'", '#9CC0D6', al); }
function panah2(ax, ay, bx, by, k, warna, lw = 4, al = 1) { if (k <= 0 || al <= .01) return; const ex = lerp(ax, bx, k), ey = lerp(ay, by, k), L = Math.hypot(ex - ax, ey - ay) || 1, ux = (ex - ax) / L, uy = (ey - ay) / L, hs = Math.min(lw * 4.2, L * .5);
  OVC.globalAlpha = al; OVC.strokeStyle = OVC.fillStyle = warna; OVC.lineWidth = lw; OVC.beginPath(); OVC.moveTo(ax, ay); OVC.lineTo(ex - ux * hs * .7, ey - uy * hs * .7); OVC.stroke();
  OVC.beginPath(); OVC.moveTo(ex, ey); OVC.lineTo(ex - ux * hs - uy * hs * .55, ey - uy * hs + ux * hs * .55); OVC.lineTo(ex - ux * hs + uy * hs * .55, ey - uy * hs - ux * hs * .55); OVC.closePath(); OVC.fill(); OVC.globalAlpha = 1; }
/* garis dari larik titik [[x,y],...] sampai fraksi k */
function garisHalus(P, k, warna, lw, al = 1) { if (k <= 0 || al <= .01) return; const n = Math.max(1, Math.floor(k * (P.length - 1))); OVC.globalAlpha = al; OVC.strokeStyle = warna; OVC.lineWidth = lw; OVC.beginPath();
  for (let i = 0; i <= n; i++) i ? OVC.lineTo(P[i][0], P[i][1]) : OVC.moveTo(P[i][0], P[i][1]); OVC.stroke(); OVC.globalAlpha = 1; }

/* ---- gambar asli ---- */
const GBR = {};
function muatGambar(daftar) { return Promise.all(daftar.map(([nama, src]) => new Promise(r => { const im = new Image(); im.onload = () => { GBR[nama] = im; r(); }; im.onerror = () => { console.error('gambar gagal: ' + src); r(); }; im.src = src; }))); }
/* gambar memenuhi layar (cover) dengan gerak pelan: o = {z0, z1, fx0, fx1, fy0, fy1, gelap} ; u = 0..1 kemajuan */
function gambarPenuh(im, u, al, o = {}) { if (!im || al <= .01) return; const z = lerp(o.z0 || 1.04, o.z1 || 1.14, u), s = Math.max(W / im.width, H / im.height) * z, w = im.width * s, h = im.height * s;
  const fx = lerp(o.fx0 == null ? .5 : o.fx0, o.fx1 == null ? .5 : o.fx1, u), fy = lerp(o.fy0 == null ? .5 : o.fy0, o.fy1 == null ? .5 : o.fy1, u);
  OVC.globalAlpha = al; OVC.drawImage(im, (W - w) * fx, (H - h) * fy, w, h); OVC.globalAlpha = 1;
  const g = OVC.createLinearGradient(0, 0, 0, H); g.addColorStop(0, `rgba(5,9,17,${(.45 * al).toFixed(3)})`); g.addColorStop(.3, `rgba(5,9,17,${((o.gelap || .12) * al).toFixed(3)})`); g.addColorStop(.62, `rgba(5,9,17,${((o.gelap || .12) * al).toFixed(3)})`); g.addColorStop(1, `rgba(5,9,17,${(.86 * al).toFixed(3)})`);
  OVC.fillStyle = g; OVC.fillRect(0, 0, W, H); }
/* foto berbingkai (cetakan foto): potong tengah ke kotak w×h, bingkai krem tipis, bayangan, putar; ket = keterangan di bawah */
function bingkaiFoto(im, x, y, w, h, al, o = {}) { if (!im || al <= .01) return; const z = o.z || 1, s = Math.max(w / im.width, h / im.height) * z, sw = w / s, sh = h / s, sx = (im.width - sw) * (o.fx == null ? .5 : o.fx), sy = (im.height - sh) * (o.fy == null ? .5 : o.fy), p = o.tepi == null ? 12 : o.tepi;
  OVC.save(); OVC.globalAlpha = al; OVC.translate(x + w / 2, y + h / 2); OVC.rotate((o.putar || 0) * DEG); OVC.translate(-w / 2, -h / 2);
  OVC.shadowColor = 'rgba(0,0,0,.6)'; OVC.shadowBlur = 50; OVC.shadowOffsetY = 18; OVC.fillStyle = '#EDE5D3'; OVC.fillRect(-p, -p, w + 2 * p, h + 2 * p + (o.ket ? 46 : 0)); OVC.shadowBlur = 0; OVC.shadowOffsetY = 0;
  OVC.drawImage(im, sx, sy, sw, sh, 0, 0, w, h);
  if (o.ket) { OVC.font = "600 19px 'Open Sans'"; OVC.fillStyle = '#3a3f46'; OVC.textAlign = 'left'; OVC.fillText(o.ket, 4, h + 36); }
  OVC.restore(); OVC.globalAlpha = 1; }
function kreditFoto(s, al) { teksOV(s, W - 110, H - 52, "600 19px 'Open Sans'", 'rgba(228,236,244,.72)', al, 'right'); }
/* urutan satelit CIRA (36 bingkai asli): u = 0..1 sepanjang klip, dengan lebur antarbingkai */
function urutanCira(u, al, o = {}) { if (al <= .01) return; const f = clamp(u) * 35, i = Math.floor(f), k = f - i, a = GBR['c' + i], b = GBR['c' + Math.min(35, i + 1)]; if (!a) return;
  const z = lerp(o.z0 || 1.0, o.z1 || 1.1, o.uz == null ? u : o.uz), w = W * z, h = H * z, x = (W - w) * (o.fx == null ? .62 : o.fx), y = (H - h) * (o.fy == null ? .45 : o.fy);
  OVC.globalAlpha = al; OVC.drawImage(a, x, y, w, h); if (b && k > .01) { OVC.globalAlpha = al * k; OVC.drawImage(b, x, y, w, h); } OVC.globalAlpha = 1;
  const g = OVC.createLinearGradient(0, 0, 0, H); g.addColorStop(0, `rgba(5,9,17,${(.5 * al).toFixed(3)})`); g.addColorStop(.3, 'rgba(5,9,17,0)'); g.addColorStop(.55, 'rgba(5,9,17,0)'); g.addColorStop(1, `rgba(5,9,17,${(.88 * al).toFixed(3)})`); OVC.fillStyle = g; OVC.fillRect(0, 0, W, H); }

/* ---- jam WIB di kanan atas: menit = menit sejak 00.00 (boleh pecahan); ket = keterangan kuning ---- */
const JAM3 = $('#jam');
function jamWIB(al, label, menit, ket) { JAM3.style.opacity = al.toFixed(3); if (al <= .01) return; const m = Math.floor(menit), jj = String(Math.floor(m / 60) % 24).padStart(2, '0'), mm = String(m % 60).padStart(2, '0'), h = `${jj}.${mm}<small>WIB</small>`;
  const c = JAM3.children; if (c[0]._s !== label) { c[0]._s = label; c[0].textContent = label; } if (c[1]._s !== h) { c[1]._s = h; c[1].innerHTML = h; } if (c[2]._s !== ket) { c[2]._s = ket; c[2].textContent = ket || ''; } }
