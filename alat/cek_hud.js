#!/usr/bin/env node
/* cek_hud.js <folder_episode>
   Periksa tiap kartu HUD di bab/bab<id>.js (dibaca dari episode.json):
   judul/sub yang dijadwalkan di luar jendela kartunya (a..b), dan kartu yang jendelanya bertumpuk.
   Dipakai sebelum render (terutama setelah mengubah waktu/jeda audio). */
const fs = require('fs'), path = require('path');
if (process.argv.length < 3) {
  console.error('Pakai: node cek_hud.js <folder_episode>');
  process.exit(1);
}
const EP = path.resolve(process.argv[2]);
const cfg = JSON.parse(fs.readFileSync(path.join(EP, 'episode.json'), 'utf8'));
let masalah = 0;
for (const b of cfg.bab) {
  const i = b.id;
  const wp = path.join(EP, '05-adegan', `bab${i}`, 'waktu.js');
  const jp = path.join(EP, '05-adegan', 'bab', `bab${i}.js`);
  if (!fs.existsSync(wp) || !fs.existsSync(jp)) {
    console.log(`bab${i}: dilewati (belum ada waktu.js / bab${i}.js)`);
    continue;
  }
  const w = fs.readFileSync(wp, 'utf8'), js = fs.readFileSync(jp, 'utf8');
  const window = {};
  eval(w);
  const SG = window.SEG, sa = k => SG[k] ? SG[k].a : 0, sb = k => SG[k] ? SG[k].b : 0;
  const TK = (aw, n = 0) => {
    const k = window.KATA.filter(k => k.w.toLowerCase().replace(/[^a-z0-9]/g, '').startsWith(aw))[n];
    return k ? k.t0 : 0;
  };
  const pra = (js.match(/^const (D\w+|T\w+|ADEGAN\w*|[AB]\d) = [\s\S]*?;$/gm) || []).join('\n');   /* juga daftar adegan + A3/B3 (Ep 5), boleh beberapa baris */
  const blok = js.match(/hudBuat\(\[([\s\S]*?)\]\);/);
  if (!blok) {
    console.log(`bab${i}: tanpa hudBuat`);
    continue;
  }
  let daftar;
  try {
    daftar = eval(`(function(){ ${pra}\n return [${blok[1]}]; })()`);
  } catch (e) {
    console.log(`bab${i}: gagal dievaluasi: ${e.message}`);
    masalah++;
    continue;
  }
  daftar.forEach((d, n) => {
    const nama = (d.ttl || d.num || '').replace(/<[^>]+>/g, ' ').slice(0, 34);
    if (d.b <= d.a + 1) {
      console.log(`bab${i} kartu ${n} "${nama}": jendela terlalu pendek (${d.a.toFixed(1)}..${d.b.toFixed(1)})`);
      masalah++;
    }
    if (d.ttlA != null && (d.ttlA < d.a - 0.05 || d.ttlA > d.b - 1)) {
      console.log(`bab${i} kartu ${n} "${nama}": judul ${d.ttlA.toFixed(1)} di luar ${d.a.toFixed(1)}..${d.b.toFixed(1)}`);
      masalah++;
    }
    if (d.subA != null && (d.subA < d.a - 0.05 || d.subA > d.b - 0.8)) {
      console.log(`bab${i} kartu ${n} "${nama}": sub ${d.subA.toFixed(1)} di luar ${d.a.toFixed(1)}..${d.b.toFixed(1)}`);
      masalah++;
    }
    const s = daftar[n + 1];
    if (s && s.a < d.b - 0.01) {
      console.log(`bab${i} kartu ${n} "${nama}": bertumpuk dengan kartu berikutnya (${d.b.toFixed(1)} > ${s.a.toFixed(1)})`);
      masalah++;
    }
  });
  console.log(`bab${i}: ${daftar.length} kartu diperiksa`);
}
console.log('jumlah masalah:', masalah);
process.exit(masalah ? 1 : 0);
