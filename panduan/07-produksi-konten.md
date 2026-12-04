# 07 · Produksi konten (folder, urutan kerja, CapCut, serah terima)

Hasil: satu folder episode rapi per episode, paket video + unggah, dan draft CapCut yang bisa dibuka di CapCut Desktop.

Baca sebelum memproduksi: `README.md`, `panduan/08-gaya-visual-sfx.md`, `panduan/09-mesin-dan-perintah.md`, `panduan/05-kemasan-judul-thumbnail.md`, dan `templat/brief-episode.md`.

## 1. Penomoran folder (WAJIB)

Semua folder produksi diberi nomor awal supaya urutan kerja terlihat dari daftar isi. **Jangan membuat folder baru tanpa nomor.**

```
<Nama Channel>/
  AGENTS.md                     status channel + aturan tetap (templat/AGENTS-channel.md)
  channel/                      hasil tahap 1–4 (riset, why, keyword, bank ide)
  00-bersama/                   aset/alat bersama semua episode (sfx-kit, font, mesin, pustaka)
  01-riset-ide/                 riset calon topik berikutnya, belum jadi episode
  Ep 1 <judul>/
    01-brief-riset/
      brief.md                  dari templat/brief-episode.md (⛔ sudut disetujui pemilik)
      riset.md                  fakta bersumber primer + tabel aset/lisensi
      naskah.md                 narasi per bab, kode visual, durasi target (⛔ disetujui)
      vo-rekam.md               teks siap baca pemilik (tanpa digit angka)
    02-audio/
      vo/                       vo.mp3 (rekaman pemilik) + vo-00..06.mp3 (potongan per bab)
      transkrip/                hasil transkrip (kata berwaktu)
      bab/                      skrip audio per bab (jeda + efek suara)
      rencana-editing.md        kondisi VO, koreksi, aturan jeda/suara (⛔ disetujui)
    03-aset/
      foto/                     foto asli + metadata.json (URL, pembuat, lisensi, kredit, bab)
      gambar/                   salinan yang dipakai adegan
      video/                    footage asli
      seismik/                  data & sonifikasi (bila relevan)
      data/                     data olahan (katalog, relief)
      dokumen/                  PDF/dokumen resmi
    04-mesin/                   mesin & modul gambar episode (jangan taruh skrip cek di sini)
    05-adegan/
      bab/                      bab<id>.js
      bab<id>/                  proyek hasil bangun (waktu.js, audio/, index.html)
      cek/                      potret cek, lembar.jpg, skrip pemeriksa, log
    06-final/
      <slug>-1080p.mp4          master YouTube (−14 LUFS / puncak ≤ −1,5 dBTP)
      <slug>-720p-ringan.mp4    versi ringan untuk ditinjau pemilik
      <slug>-lembar.jpg         cek 1 frame tiap 20 detik
      <slug>.id.srt             subtitle UTF-8, dibaca utuh
      chapter.txt
      deskripsi-youtube.md      sumber primer + kredit aset + kejujuran visual
    07-thumbnail/
      thumb.html + aset latar
      out/                      3–4 opsi JPG (< 2 MB) + lembar.jpg + kecil.png (320 px)
    08-capcut/
      video-dasar/              MP4 per bab
      overlay-png/              PNG RGBA transparan
      tambahan.json             opsional: overlay + teks editable (tulisan tangan)
      audio/                    vo-gabung.wav + sfx-gabung.wav (48 kHz)
      teks.json                 manifes timeline
      <slug>.id.srt             salinan SRT tanpa BOM
      README.md                 nama draft, versi CapCut, apa yang sudah diverifikasi
    PRODUKSI.md                 status per bab + keputusan pemilik + progres (wajib, diisi terus)
```

- `01-brief-riset` dan `02-audio` boleh digabung bila episode kecil; nomor folder lain tetap dipertahankan.
- Semua hasil final tetap di folder episode di drive kerja (`M:\...`), **jangan** menaruh hasil final di `C:`.
- Folder lama yang belum bernomor boleh dinamai ulang sekali; catat di `PRODUKSI.md` supaya tautan lama bisa dicari.

## 2. Urutan kerja yang terbukti (jangan dilompati)

| # | Hasil | ⛔ |
|---|---|---|
| 1 | `brief.md` + `riset.md` (fakta, aset, lisensi) | sudut disetujui |
| 2 | `naskah.md` + `vo-rekam.md` | naskah disetujui |
| 3 | VO pemilik → transkrip → bandingkan dengan naskah → `rencana-editing.md` + demo audio 1 bab | rencana disetujui |
| 4 | Unduh semua aset asli dulu (foto/video/data/dokumen), cek satu per satu, isi `03-aset/foto/metadata.json` | konfirmasi sebelum animasi |
| 5 | Bab percontohan lengkap (visual + audio) | resep disetujui |
| 6 | Bab lain dengan resep yang sama, preview tiap ±2 bab | |
| 7 | Render semua bab + gabung + master audio | |
| 8 | Thumbnail 3–4 opsi, SRT, chapter, deskripsi | pemilik memilih |
| 9 | Paket CapCut + draft baru; laporan jujur apa yang sudah dan belum dicek | |

Prinsip: VO menentukan semua waktu adegan; jangan membangun adegan sebelum VO dan aset ada.

## 3. Aset asli dan kejujuran visual

- Narasi direkam pemilik sendiri, bukan suara AI (kecuali diminta eksplisit).
- Sumber aset: lembaga pemerintah (NASA, USGS, NOAA, BMKG, BNPB, PVMBG), Wikimedia Commons (catat lisensi per file), data terbuka (EarthScope/IRIS). Jangan klip berita TV, foto agensi, atau video YouTube orang lain tanpa keputusan eksplisit pemilik.
- Kalau lisensi tidak tertulis, tulis "lisensi tidak disebut" dan minta keputusan pemilik. Jangan menebak "domain publik".
- Tiap skema, skala yang dilebihkan, letak perkiraan, dan suara buatan diberi keterangan di layar (bila perlu) dan di deskripsi.
- Skenario bukan ramalan; angka pemodelan selalu diberi label "skenario/potensi".
- Kliping media digambar ulang sebagai potongan kertas; tangkapan layar asli hanya untuk dokumen lembaga dan halaman judul jurnal. Jangan tampilkan korban.

## 4. Simpan proyek CapCut

CapCut Desktop tidak bisa mengimpor XML/EDL/HTML. Proyek disimpan sebagai **folder draft internal** (`draft_content.json` + `Timelines/<uuid>/draft_content.json` + sidecar).

Alat di repo ini (lihat `alat/capcut_paket.py` dan `alat/capcut_draft.py`):

```bash
python alat/capcut_paket.py "<folder episode>"           # rakit 08-capcut/ dari render yang sudah ada
python alat/capcut_draft.py "<folder episode>" --nama "<slug>-capcut"
```

**Alur hibrida.** Peta, 3D, penampang, grafik, dan teks beranimasi kompleks dibakar di video bab. Yang ingin direvisi di CapCut ditulis di `08-capcut/tambahan.json` (waktu dalam detik, path relatif terhadap folder episode); `capcut_paket.py` menggabungkannya ke `teks.json`:

```json
{"overlays": [{"name": "kliping", "path": "08-capcut/overlay-png/kliping.png", "start": 12.0, "duration": 6.0, "x": 0.4, "y": 0.0, "scale": 0.5}],
 "texts": [{"text": "43.439 gempa", "start": 8.0, "duration": 4.0, "color": "#FFC857", "size": 12.0, "x": -0.5, "y": -0.5}]}
```

Teks yang ditaruh di sini jangan digambar lagi di adegan (nanti dobel). Mode otomatis "video dasar tanpa teks" belum ada. SRT diimpor lewat `Captions → Add Captions`.

Hasil: draft baru muncul di daftar draft CapCut Desktop dan bisa dibuka/diedit (video per bab, audio VO & SFX terpisah, overlay PNG, layer teks, SRT).

Aturan keselamatan:
1. Jangan menimpa draft pemilik; skrip berhenti bila nama draft sudah ada.
2. Media tetap direferensikan dari drive kerja, tidak disalin ke `C:`.
3. Setelah draft dibuat, **selalu buka di CapCut** untuk verifikasi (format internal dapat berubah saat aplikasi diperbarui). Kalau gagal, paket `08-capcut/` tetap bisa di-drag-and-drop manual.
4. `06-final/<slug>-1080p.mp4` tetap acuan siap unggah; CapCut adalah jalur revisi, bukan pengganti master.

Struktur manifes (`08-capcut/teks.json`): lihat komentar di `alat/capcut_paket.py` — `video[]`, `audio[]`, `overlays[]`, `texts[]` dengan `start`/`duration` detik.

## 5. QA sebelum serah terima

- Jalankan `alat/cek_tk.py` dan `alat/cek_hud.js` sebelum render (kasus nyata: `TK('4')` kena kata "437").
- Potret beruntun berjarak 1 detik tidak boleh sama (tidak ada adegan diam).
- Potret banyak titik waktu dan **lihat lembar dengan mata** (pesan "tidak ada error" saja tidak cukup).
- Dengarkan audio bab; jeda tidak boleh memotong huruf awal kata (kasus nyata: "S" pada "Sepanjang" pernah terpotong karena transkrip menandai awal kata terlambat).
- Audio final: 1080p, 30 fps, H.264 + AAC, −14,0 LUFS, puncak ≤ −1,5 dBTP.
- SRT dibaca utuh; salah dengar nama/istilah dibetulkan lewat tabel pengganti, bukan dengan mengubah file transkrip.
- Thumbnail diuji di 320 px; teks utama harus masih terbaca. Cek akurasi geografis/mekanisme, bukan hanya estetika.
- Di `PRODUKSI.md` catat jujur: apa yang sudah dicek, apa yang belum (mis. "belum ditonton utuh", "draft belum dibuka di CapCut").

## 6. Pelajaran yang sudah terjadi (jangan diulang)

- VO satu file panjang boleh dipotong per bab otomatis dari kata pembuka bab di naskah; periksa batasnya (kata pertama bisa terlewat).
- Beda salah dengar transkrip vs salah ucap: nama/istilah asing sering salah dengar; cek potongan audio yang meragukan sebelum meminta rekam ulang.
- Teks di layar seminimal mungkin; kredit panjang pindah ke deskripsi. Koreksi salah ucap yang mengubah arti ditampilkan di layar dan SRT.
- Video dengan hanya motion grafis terasa kosong: campurkan foto, footage, citra satelit, dokumen, dan data asli.
- Simpan aset yang dipakai bersama di `00-bersama/` agar episode berikutnya tidak mengunduh ulang.
