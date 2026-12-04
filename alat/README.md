# Alat

## Riset YouTube

`riset_yt.py` — lihat contoh perintah di `../README.md`. Tidak butuh API key untuk saran pencarian, pencarian, channel, dan komentar (lewat `yt-dlp`). `--api` opsional memakai `YOUTUBE_API_KEY`.

## Produksi video (urutan pakai: `../panduan/09-mesin-dan-perintah.md`)

| File | Fungsi |
|---|---|
| `transkrip.py`, `banding.py` | VO ke transkrip per kata; bandingkan dengan naskah |
| `audio_lib.py` | VO + jeda + efek suara per bab, stem VO dan SFX, `waktu.js` |
| `bangun.py`, `mesin/` | rakit adegan bab (butuh plugin Motion Format) |
| `cek_tk.py`, `cek_hud.js` | QA pemicu kata dan kartu bertumpuk |
| `render_lokal.py`, `final.py` | render + master audio; SRT, chapter, deskripsi |
| `panggang_dem.py`, `sonifikasi.py` | relief dari data asli; suara gempa dari seismogram |
| `thumbnail/` | opsi thumbnail + uji 320 px |
| `contoh/` | contoh panggang relief dan shot Blender |

## Produksi CapCut

Struktur folder episode yang dipakai: `../panduan/07-produksi-konten.md` §1 (folder bernomor `01-brief-riset` … `08-capcut`).

```bash
python alat/capcut_paket.py "<folder episode>"
python alat/capcut_draft.py "<folder episode>" --nama "<slug>-capcut"
```

- `capcut_paket.py` membaca `episode.json`, `05-adegan/bab<id>/bab<id>-video.mp4`, `05-adegan/bab<id>/audio/bab<id>-vo.wav` dan `-sfx.wav`, `06-final/frame.json`, dan `06-final/<slug>.id.srt`; menghasilkan `08-capcut/` berisi video-dasar (hardlink bila memungkinkan), audio VO & SFX terpisah 48 kHz, manifes `teks.json`, dan SRT tanpa BOM. Skema manifes ada di komentar atas skrip.
- `capcut_draft.py` membuat **folder draft CapCut baru** di `%LOCALAPPDATA%\CapCut\User Data\Projects\com.lveditor.draft\<nama>` yang langsung muncul di daftar draft aplikasi. Isinya: track video per bab, track audio VO dan SFX terpisah, dan (bila diisi di manifes) overlay PNG serta layer teks editable.
- Parameter opsional `capcut_draft.py`: `--manifes <path>` (bawaan `08-capcut/teks.json`), `--templat <folder draft lokal>` untuk memaksa templat struktur, `--root <folder com.lveditor.draft>` untuk instalasi CapCut di lokasi lain.
- Keamanan: skrip menolak jalan bila nama draft sudah ada (tidak menimpa proyek pemilik), dan media direferensikan dari drive kerja, tidak disalin ke `C:`.
- Format `draft_content.json` adalah format internal tak terdokumentasi. **Selalu buka draft di CapCut** setelah dibuat. Jika versi CapCut berubah dan draft tidak terbaca, paket `08-capcut/` tetap dapat diimpor manual.

### Hasil uji nyata (4 Des 2026, CapCut Desktop 9.8.0.4213)

Diuji pada episode uji 1 bab (78,03 dtk): paket terakit, draft berhasil dibuat, dan `draft_content.json` berisi durasi 78.033.000 µs, 1 track video (1 segmen) dan 2 track audio dengan path media yang benar di drive kerja. Berkas uji sudah dihapus. **Draft belum dibuka di aplikasi** — verifikasi visual tetap langkah wajib pengguna.

Ketergantungan: Python 3, `numpy`, `scipy`, `ffmpeg` di PATH (untuk paket), CapCut Desktop Windows (untuk draft).
