/* ---------------- [H] BAB <ID> · <Judul bab> (GAYA V3, bawaan) ----------------
   Salin ke <ep>/05-adegan/bab/bab<ID>.js. Syarat: episode.json "gaya": "v3" dan <ep>/04-mesin/ berisi salinan alat/mesin/dasar/* (wilayah disesuaikan).
   Aturan: panduan/08-gaya-visual-sfx.md. Waktu SELALU dari VO: sa(i) / sb(i) / TK('kata').
   v3: tanpa UI.kaki (kredit di deskripsi), subjudul hanya poin penting, huruf tipis, kertas digeser masuk/keluar (transisiGeser), VX.butir di akhir adegan kertas. */
const D_ = window.DUR || 30;
const ADEGAN_ = [[0, 'pembuka'], [sa(2) - .4, 'kertas1'], [sa(4) - .4, 'grafik']];
const KERTAS_ = ['kertas1'];
const CELUP_ = ADEGAN_.filter((x, i) => i === 0 || !(KERTAS_.includes(x[1]) || KERTAS_.includes(ADEGAN_[i - 1][1])));   /* celup hanya gelap -> gelap */
const A_ = n => ADEGAN_.find(a => a[1] === n)[0], B_ = n => { const i = ADEGAN_.findIndex(a => a[1] === n); return i + 1 < ADEGAN_.length ? ADEGAN_[i + 1][0] : D_; };
const TETAP_ = ADEGAN_.map(([, n], i) => KERTAS_.includes(n) || (ADEGAN_[i + 1] && KERTAS_.includes(ADEGAN_[i + 1][1])) ? n : null).filter(Boolean);
const LENCANA_ = {grafik: ''};   /* hanya bila visual bisa menyesatkan: 'Skema · tidak berskala' */
function adegan_(ad, t) {
  const kt = KERTAS_.includes(ad), a = A_(ad), b = B_(ad), bT = TETAP_.includes(ad) ? b + 2 : b, u = seg(t, a, b), idx = ADEGAN_.findIndex(x => x[1] === ad), G = UI.T.gelap;
  UI.mode(kt ? 'kertas' : 'gelap'); PX.kamera(t, u, {seed: idx * 1.3, geser: idx % 2 ? -46 : 46, dorong: kt ? .04 : .05});
  if (kt) PX.lapis(.08, () => VX.kertas());
  if (ad === 'pembuka') { latar2D('#071322', '#040A14'); PX.debu(t, .3); }
  if (ad === 'kertas1') { PX.lapis(.15, () => UI.judul(t, {a: a + .9, b: bT, judul: 'Satu ide', fontJ: "300 60px 'Montserrat'"})); }
  if (ad === 'grafik') { latar2D('#071322', '#040A14'); }
  UI.lencana(LENCANA_[ad], sstep(a + .3, a + .8, t) * (1 - sstep(bT - .4, bT - .1, t)));
  if (kt) VX.butir(t, 1);
}
const SCENE = {
  dur: D_, kata: [], sub: {gaya: 'mati'}, audio: {vo: [], sfx: [], music: null},
  muat: () => Promise.all([muatRelief(), ...["200 150px Montserrat", "300 60px Montserrat", "400 26px 'Open Sans'", "500 16px 'Open Sans'"].map(f => document.fonts.load(f))]),
  build(tl) { grainOn(.08); $('#scrimK').style.opacity = 0; $('#scrim').style.opacity = 0; },
  frame(t) { ovBersih(); jamWIB(0); patokan(t, []); KREDIT3.style.opacity = 0;
    const ad = adeganDi(t, ADEGAN_); REN.domElement.style.opacity = 0; $('#vig').style.opacity = KERTAS_.includes(ad) ? .25 : 1;
    transisiGeser(t, ADEGAN_, KERTAS_, adegan_);
    GEL3.style.opacity = Math.max(1 - sstep(.1, 1.0, t), sstep(D_ - 1.0, D_ - .1, t), celupAdegan(t, CELUP_)); }
};
