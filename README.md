# #YTZero · riset dan produksi channel YouTube dari nol

Folder ini berisi cara kerja untuk agen AI yang diminta **membangun channel YouTube baru dari nol sampai video siap unggah**, mulai dari memilih niche, menemukan alasan channel itu perlu ada (*why*), sampai menyusun ide konten yang kata kunci dan materinya sudah diriset mendalam. Tujuannya dua: video **mudah ditemukan lewat pencarian**, dan **layak direkomendasikan YouTube** (beranda dan video terkait).

Pemilik channel memutuskan. Agen meriset, menyajikan bukti, memberi rekomendasi dengan alasan, lalu menunggu keputusan di tiap titik ⛔.

## Baca berurutan

| # | File | Hasil | ⛔ |
|---|---|---|---|
| 1 | `panduan/01-riset-niche.md` | `channel/riset-niche.md`: 2–3 kandidat niche dengan bukti permintaan, peta pesaing, celah, risiko, uang | ⛔ pemilik memilih niche |
| 2 | `panduan/02-menemukan-why.md` | `channel/why.md`: kalimat posisi, penonton, janji channel, pembeda, nama + handle | ⛔ pemilik menyetujui why dan nama |
| 3 | `panduan/03-riset-keyword-dan-materi.md` | `channel/peta-keyword.md`: kumpulan kueri nyata, bahasa penonton, kelompok topik | |
| 4 | `panduan/04-ide-konten-dan-sudut.md` | `channel/bank-ide.md` (15–30 ide tersaring) + 3 ide pertama | ⛔ pemilik memilih ide pertama |
| 5 | `panduan/05-kemasan-judul-thumbnail.md` | per ide: judul, teks thumbnail, hook 30 detik pertama | ⛔ per episode |
| 6 | `panduan/06-studi-kasus-pola-video-laris.md` | contoh pola yang sudah terbukti; pakai saat menimbang ide | |
| 7 | `panduan/07-produksi-konten.md` | folder episode bernomor, urutan produksi, aset/lisensi, **simpanan proyek CapCut**, QA, pelajaran | ⛔ naskah, rencana editing, bab percontohan |
| 8 | `panduan/08-gaya-visual-sfx.md` | **standar visual**: motion grafis, 3D, foto/footage asli, tanpa adegan diam, info objek, efek suara | |
| 9 | `panduan/09-mesin-dan-perintah.md` | mesin adegan, prasyarat, perintah dari VO sampai CapCut | |

Templat semua dokumen ada di `templat/`. Alat riset (tanpa API key) ada di `alat/riset_yt.py`. Alat produksi ada di `alat/` (daftar di `alat/README.md`).

## Standar produksi

| Unsur | Isi |
|---|---|
| Alur hibrida | motion grafis, 3D (three.js dan Blender), foto/footage asli berlisensi jelas |
| Animasi continue | tidak ada adegan diam; kamera paralaks, gerak pelan, geser lembar antaradegan |
| Variasi | 5–7 jenis adegan per bab, ganti maksimal tiap ±20–35 detik |
| Info objek | callout, label patokan, grafik data, kliping dokumen |
| Efek suara | sfx-kit CC0 + buatan sendiri + sonifikasi data asli; tanpa whoosh/riser/boom, tanpa musik |
| CapCut | video per bab, audio VO dan SFX terpisah, overlay PNG dan teks editable, SRT, draft baru |

**Butuh plugin Motion Format v2** untuk merakit dan merender adegan. Plugin berlisensi dan tidak ada di repo ini.

## Struktur folder channel yang dihasilkan

Buat satu folder per channel, misalnya `M:\Youtube\<Nama Channel>\`. **Folder produksi diberi nomor awal** agar urutan kerja terbaca dari daftar isi (aturan lengkap: `panduan/07-produksi-konten.md` §1):

```
<Nama Channel>/
  AGENTS.md               status channel + aturan tetap untuk agen berikutnya
  channel/
    riset-niche.md        tahap 1
    why.md                tahap 2 (posisi, janji, nama, handle, deskripsi, kata kunci channel)
    peta-keyword.md       tahap 3
    bank-ide.md           tahap 4
    keputusan.md          kutipan keputusan pemilik + tanggal (templat/keputusan.md)
    data/                 keluaran mentah riset_yt.py (tabel bertanggal)
  00-bersama/             aset & alat bersama semua episode (sfx-kit, mesin, pustaka)
  01-riset-ide/           riset calon topik berikutnya, belum jadi episode
  Ep 1 <judul>/
    01-brief-riset/       brief.md, riset.md, naskah.md, vo-rekam.md
    02-audio/             vo/, transkrip/, bab/, rencana-editing.md
    03-aset/              foto (+metadata.json), gambar, video, seismik, data, dokumen
    04-mesin/             mesin & modul gambar episode
    05-adegan/            bab/, bab<id>/, cek/
    06-final/             video 1080p + 720p ringan, SRT, chapter, deskripsi, lembar
    07-thumbnail/         thumb.html + out/ (3–4 opsi + lembar + uji 320 px)
    08-capcut/            video-dasar, overlay-png, audio terpisah, teks.json, SRT, README
    PRODUKSI.md           status per bab + keputusan pemilik + progres
```

Draft CapCut yang bisa dibuka di aplikasi dibuat dari folder episode itu:
`python alat/capcut_paket.py "<folder episode>"` lalu `python alat/capcut_draft.py "<folder episode>" --nama "<slug>-capcut"`.

## Aturan yang tidak bisa ditawar

1. **Bukti dulu, opini kemudian.** Tiap klaim "permintaannya tinggi" atau "pesaingnya sedikit" harus ditunjukkan dengan data bertanggal: kueri, angka tayangan, umur video, durasi, channel. Tulis tanggal pengambilan; angka YouTube cepat basi.
2. **Jujur soal yang tidak diketahui.** Tanpa akses YouTube Analytics atau alat kata kunci berbayar, volume pencarian pasti, CTR, dan retensi **tidak diketahui**. Tulis di bagian "Yang belum diketahui", jangan ditebak. Koreksi pernyataan sendiri secara terbuka kalau data baru membantahnya (contoh nyata: "ceruk ini nyaris kosong" ternyata salah setelah peta pesaing dibuat).
3. **Bahasa penonton, bukan bahasa ahli.** Kata kunci diambil dari apa yang benar-benar diketik orang (saran pencarian, judul video laris, komentar), termasuk ejaan yang "salah". Contoh: orang mengetik *likuifaksi*, bukan *likuefaksi* yang baku.
4. **Fakta dari sumber primer.** Lembaga resmi, jurnal, dokumen operator di atas media. Klaim yang tidak bisa dipastikan dihapus.
5. **Bukan konten produksi massal.** Kebijakan YouTube soal *inauthentic content* (konten berulang/massal tidak bisa dimonetisasi, berlaku 15 Juli 2025: https://support.google.com/youtube/answer/1311392). Tiap episode punya objek, sudut, dan adegan kunci sendiri; cetakan yang hanya diganti topiknya ditolak.
6. **Tidak menjual ketakutan atau kebohongan.** Judul dan thumbnail boleh tajam dan kontroversial, tetapi harus ditepati isi video dalam menit pertama. Tidak ada ramalan, tidak ada janji palsu.
7. **Pemilik yang memutuskan.** Sajikan pilihan dalam tabel + satu rekomendasi beralasan. Jangan memilihkan diam-diam. Catat keputusan dengan kalimat asli pemilik di `keputusan.md`.

## Cara berkomunikasi dengan pemilik

- Bahasa Indonesia, singkat, langsung ke keputusan yang dibutuhkan.
- Di tiap ⛔: kirim ringkasan 5 poin + tabel pilihan + rekomendasi + pertanyaan yang jelas, lalu tunggu.
- Kalau pemilik mengusulkan ide (judul, teks thumbnail, topik), nilai dengan jujur: apa kuatnya, apa lemahnya, dan tawarkan alternatif yang lebih tajam bila ada.

## Alat

```bash
python alat/riset_yt.py saran "kenapa gempa" --abjad          # saran pencarian YouTube (a–z) = bahasa penonton
python alat/riset_yt.py cari "likuifaksi palu" -n 20 --detail  # siapa menguasai kueri ini, seberapa lama, seberapa panjang
python alat/riset_yt.py channel @handlepesaing -n 60           # median tayangan pesaing + video outlier (>= 3x median)
python alat/riset_yt.py komentar <id video> -n 300             # pertanyaan & keraguan penonton dari video laris
python alat/riset_yt.py pantau @a @b --csv channel/data/pantau.csv   # rekam berkala; tampilkan pertumbuhan subscriber
python alat/riset_yt.py cari "kueri" --api --sejak 2026-01-01  # opsional: YouTube Data API (YOUTUBE_API_KEY)
# tambahkan --md channel/data/<nama>.md untuk menyimpan tabel bertanggal
```

Butuh Python 3 dan `yt-dlp` (`pip install -U yt-dlp`; perbarui kalau YouTube berubah dan alat gagal). Tidak butuh API key; `--api` opsional memakai kunci gratis YouTube Data API v3 (kuota 10.000 unit/hari ≈ 95 pencarian).

Sumber gratis pelengkap (manual, langkahnya di `panduan/03`):
- **YouTube Studio → Analytics → tab Riset**: data pencarian langsung dari YouTube, termasuk tanda *kesenjangan konten*. Hanya pemilik yang bisa membuka; minta tangkapan layar.
- **Google Trends** dengan pilihan **Penelusuran YouTube**, wilayah Indonesia.
- Tab "Populer" channel pesaing dan situs statistik pihak ketiga (Social Blade, channeldb, vidIQ versi gratis); angkanya perkiraan, tulis sumbernya.
