/* ---------------- [TR] TRANSISI v3 · nama global: geserLembar transisiGeser ---------------- */
/* ---- TRANSISI GESER KERTAS (v3, permintaan pemilik 3 Des 2026: "transisinya bisa slider") ----
   Adegan kertas MASUK: lembar meluncur dari kanan menutupi adegan sebelumnya (kertas -> kertas = lembar baru ditumpuk).
   Adegan kertas KELUAR ke adegan gelap: lembar ditarik ke kiri, adegan gelap terlihat di bawahnya.
   gambar(nama, t) wajib menggambar SATU adegan utuh (latar, mode UI, kamera paralaks, isi). Kembalikan nama adegan aktif. */
function geserLembar(dx, sudut, fn) { OVC.save(); OVC.translate(960 + dx, 540); OVC.rotate(sudut * DEG); OVC.translate(-960, -540);
  [[-90, 0, 'rgba(0,0,0,0)', 'rgba(0,0,0,.42)'], [W, W + 90, 'rgba(0,0,0,.42)', 'rgba(0,0,0,0)']].forEach(([x0, x1, c0, c1]) => { const g = OVC.createLinearGradient(x0, 0, x1, 0); g.addColorStop(0, c0); g.addColorStop(1, c1); OVC.fillStyle = g; OVC.fillRect(x0, -60, 90, H + 120); });
  OVC.save(); OVC.beginPath(); OVC.rect(0, -60, W, H + 120); OVC.clip(); fn(); OVC.restore(); OVC.restore(); }
function transisiGeser(t, D, KT, gambar, dur = .8) {
  let i = 0; D.forEach(([a], j) => { if (t >= a) i = j; }); const [a, ad] = D[i], prev = i > 0 ? D[i - 1][1] : null, k = E.io(clamp((t - a) / dur));
  if (prev && t < a + dur && KT.includes(ad)) { gambar(prev, t); geserLembar(W * (1 - k), 2.2 * (1 - k), () => gambar(ad, t)); return ad; }
  if (prev && t < a + dur && KT.includes(prev)) { gambar(ad, t); geserLembar(-W * k, -2.2 * k, () => gambar(prev, t)); return ad; }
  gambar(ad, t); return ad; }
