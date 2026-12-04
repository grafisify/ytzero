# 09 · Mesin adegan dan perintah produksi

## 1. Prasyarat

- Plugin **Motion Format v2** (`mf.py rakit | potret | render`). Berlisensi per pembeli, **tidak disertakan di repo ini** dan tidak boleh dibagikan. Tanpa plugin, bagian riset, audio, SRT, dan CapCut tetap jalan; adegan tidak bisa dirender.
- `ffmpeg` + `ffprobe`, Chrome, Node, Python 3 dengan `numpy scipy pillow faster-whisper` (`obspy` hanya untuk sonifikasi).
- GPU untuk render. Blender (opsional) untuk 3D sinematik.
- sfx-kit (CC0): klon https://github.com/wyzowl/sfx-kit ke `<Nama Channel>/00-bersama/sfx-kit/`.

## 2. Memulai episode

1. Buat folder bernomor (`panduan/07` §1). Salin `templat/episode.json` ke akar folder episode.
2. Salin ke `01-brief-riset/`: `brief-episode.md` (jadi `brief.md`), `riset.md`, `naskah.md`, `deskripsi-youtube.tmpl.md` (jadi `deskripsi.tmpl.md`). Salin `gaya.md` dan `PRODUKSI.md` ke akar episode, `rencana-editing.md` ke `02-audio/`.
3. Salin `alat/mesin/dasar/*` ke `04-mesin/`, lalu sesuaikan wilayah. Mesin dasar ini berasal dari episode Jawa Timur: ganti `LON0`/`LAT0`, nama relief dan teks kredit di `mesin-peta.html` dan `mesin2.js`, `PATOKAN` di `mesin2.js`, arah dinding `blok3d.js` (hapus bila tidak dipakai).
4. Panggang relief dari data asli: salin `alat/contoh/panggang_relief.contoh.py` ke `05-adegan/cek/`, sesuaikan wilayah, jalankan **dari folder episode** dengan `YTZERO_ALAT` menunjuk ke `alat/`. Masukkan `"data"` ke `aset_bab` di `episode.json`.
5. Bab: `templat/bab.templat.js` ke `05-adegan/bab/bab<id>.js`; `templat/bab_audio.templat.py` ke `02-audio/bab/bab<id>_audio.py`.

## 3. Perintah (jalankan dari folder channel)

```bash
A="../#YTZero/alat"; EP="Ep 1 judul"; MF=<plugin>/motion-format/skills/motion-format/scripts/mf.py
python "$A/transkrip.py" "$EP"                       # VO di 02-audio/vo -> transkrip per kata
python "$A/banding.py" "$EP"                         # naskah vs rekaman
python "$EP/02-audio/bab/bab0_audio.py"              # VO + jeda + efek -> audio bab + waktu.js
python "$A/bangun.py" "$EP" 0 && python "$MF" rakit "$EP/05-adegan/bab0"
python "$A/cek_tk.py" "$EP" && node "$A/cek_hud.js" "$EP"   # wajib sebelum render
python "$MF" potret "$EP/05-adegan/bab0" --t 5,12,20        # lalu lihat lembar.jpg dengan mata
python "$A/render_lokal.py" "$EP" --mf "$MF"         # render semua bab + gabung + master di 06-final
python "$A/final.py" "$EP"                           # SRT + chapter + deskripsi
python "$A/thumbnail/buat.py" "$EP/07-thumbnail"
python "$A/capcut_paket.py" "$EP" && python "$A/capcut_draft.py" "$EP" --nama "<slug>-capcut"
```

Suara gempa asli: `alat/sonifikasi.py` (lihat komentar di atas skrip).

## 4. Isi mesin

| Lokasi | Isi |
|---|---|
| `alat/mesin/dasar/` | mesin peta relief 2D + blok 3D three.js (disalin dan disesuaikan per episode) |
| `alat/mesin/gaya-v3/` | `ui.js` (judul, angka, callout, lencana, grafik), `vox.js` (kertas, foto, stabilo), `paralaks.js`, `ilustrasi.js`, `adegan-a.js`, `transisi.js`; disambung otomatis bila `episode.json` berisi `"gaya": "v3"` |
| `alat/mesin/daratan-50m.js` | garis pantai Natural Earth |
| `alat/contoh/blender-toba/` | contoh shot Blender (EEVEE, render tanpa teks) |

Satu fungsi `adegan(nama, t)` menggambar satu adegan utuh; semua gerak fungsi waktu `t`. Semua waktu diambil dari VO (`sa(i)`, `sb(i)`, `TK('kata')`). Jangan menaruh `.js` non-adegan di `04-mesin/`: semuanya disambung ke halaman.
