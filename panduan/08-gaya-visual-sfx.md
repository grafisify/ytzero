# 08 · Gaya visual, info objek, dan efek suara

Standar bawaan produksi (dari channel explainer sains-bencana). Warna, font, dan ambang boleh diganti per channel; catat di `AGENTS.md` channel.

## 1. Alur hibrida


Tiap episode wajib memuat keempatnya:

| Unsur | Alat | Catatan |
|---|---|---|
| Motion grafis | mesin kit (peta, grafik, penampang, kertas Vox) | teks hanya di lapisan ini |
| 3D data | three.js (blok bawah tanah, bola dunia) | digambar di mesin kit |
| 3D realistis sinematik | Blender 5.2 headless (`blender.exe -b -P shot.py -- <keluaran> <mode>`), EEVEE | render tanpa teks; label ditambah di mesin kit. Contoh: `alat/contoh/blender-toba/` (`umum.py` + `shot_*.py`; `still` dulu, baru `anim`) |
| Foto / footage asli | aset berlisensi jelas | dicatat di `metadata.json`; unduh dengan izin pemilik |

## 2. Tidak ada adegan diam

Setiap detik harus ada yang bergerak: kamera, data, objek, atau lapisan. Berlaku juga untuk foto, kartu, grafik yang sudah selesai terisi, awal dan akhir klip Blender, serta jeda VO.

- **Kamera paralaks di setiap adegan 2D** (`PX.kamera`): hanyut pelan, geser ±40 px sepanjang adegan, dorong 4–5 %. Kedalaman lapisan (`PX.lapis(d, fn)`):

  | Lapisan | d |
  |---|---|
  | kertas / langit | 0,08 |
  | teks & judul | 0,12–0,2 |
  | bukit jauh | 0,18–0,26 |
  | pohon / cakrawala | 0,34 |
  | ilustrasi utama | 0,5–0,55 |
  | benda depan (pipa, uap) | 0,62–0,75 |
  | debu cahaya | 0,25–1,4 |

  HUD (lencana, callout) tetap di layar (d 0). Ujung callout dipetakan dengan `PX.ke(x, y, d)`.
- Gerak pelan setelah animasi masuk: aliran, gelembung, uap, ombak, benda berayun, kilau batang grafik, garis putus berjalan, debu cahaya (`PX.debu`).
- Foto: paralaks atau dorong pelan.
- Semua gerak adalah fungsi waktu `t` (tanpa acak tak berbenih), supaya potret dan render selalu sama. Kecepatan yang berubah diintegrasi (`IL.fase`).
- Cek sebelum render: potret beruntun berjarak 1 detik tidak boleh sama.

## 3. Mode dan adegan

- **Gelap (teknis):** peta relief, blok bawah tanah, penampang, grafik data, bola dunia, 3D Blender. Latar biru malam.
- **Kertas (ala Vox):** kolase foto potong, kliping, stabilo, label tempel, satuan bergambar. 2–4 kali per bab untuk mitos, angka yang dibandingkan, dokumen, hitungan.
- Tiap bab memakai **5–7 jenis adegan berbeda**, berganti maksimal tiap ±20–35 detik (§10).
- Tiap episode punya **minimal satu adegan kunci yang belum pernah ada** .
- Label patokan gunung dan kota sekitar, lebih kecil dan redup dari label utama.

## 4. Layar dan teks

- **Satu ide per layar.** Maksimal 1 blok judul + 2 callout. Layar padat ditolak penonton.
- Teks hanya angka kunci, nama, atau koreksi salah ucap VO. Subjudul boleh bila poin penting. **Tanpa kicker, tanpa teks kaki, tanpa penanda bab, tanpa subtitle berjalan** (subtitle = SRT). Jangan memanggil `UI.kaki`.
- Kredit ditulis di `deskripsi.tmpl.md`. Tampil di layar hanya bila sangat penting (mis. syarat lisensi khusus).
- Teks mengikuti yang diucapkan saat itu ("sekitar tujuh ribu dua ratus meter" → `±7.200 m`).
- Hindari tampilan template: kotak rapi berisi ikon, tiga kolom poin, bilah judul di tiap adegan, emoji, gradasi ungu-biru, neon di semua teks.
- Grid: kanvas 1920×1080, 30 fps. Margin kiri/kanan 120 px, atas dan bawah 96 px. Judul di kiri atas (x 120, y 150); angka besar di kiri bawah (y dasar 900). Tengah hanya untuk adegan judul.
- Tidak ada teks di bawah 22 px, kecuali label patokan. Tanpa outline; hanya drop shadow lembut.

| Peran | Font | Ukuran | Warna gelap / kertas |
|---|---|---|---|
| Angka besar | Montserrat 200 | 150 | #FFC857 / #1E2329 |
| Judul adegan | Montserrat 200–300 | 60 | #F4EEE3 / #1E2329 |
| Subjudul | Open Sans 400 | 26 | #C9D6E2 / #3A4048 |
| Callout | Montserrat 300 26 + Open Sans 400–500 22 | | putih / tinta |
| Kutipan & dokumen | Source Serif 4 700 | 54–72 | tinta di kertas |

Garis aksen 1,5 px. Tautan Google Fonts di `mesin-peta.html` harus memuat bobot 200–400.

## 5. Palet

- Gelap: latar #0B1522→#060B14 · teks #F4EEE3 · redup #9FB3C4 · **data amber #FFC857** · **bahaya oranye #F0884F** · info biru #7EC4E8.
- Kertas: kertas #EEE6D4 · tinta #1E2329 · **merah Vox #D9442B** · stabilo #FFD84A · biru tinta #2F6FA8.
- Satu warna aksen per adegan. Kota digambar sebagai titik cahaya hangat, kecuali sedang dibahas. Garis sumber bahaya menyala dan mengalir di adegan peta.

## 6. Gerak dan transisi

- Teks masuk naik 18 px + memudar 0,45 dtk; keluar memudar 0,3 dtk. Muncul 0,5–0,7 dtk sebelum atau tepat saat kata kuncinya. Garis penunjuk tergambar dari titik ke label.
- Kertas: 3 lapis derau lembut, 2.600 serat, bintik tinta, 2 bekas lipatan, vinyet; **butir cetak** `VX.butir(t)` di akhir adegan; getar stop-motion **3,5×/dtk**, simpangan ×0,55; foto meluncur dengan pantulan kecil; stabilo menyapu; coretan merah tergambar.
- Pergantian yang melibatkan kertas: **geser lembar** (`transisiGeser`, 0,8 dtk). Kertas masuk dari kanan; kertas ke gelap = lembar ditarik ke kiri. Teks adegan di sekitar geser tidak memudar. **Celup gelap hanya gelap → gelap.**
- Arah pandang peta default dari laut ke darat.

## 7. Detail visual

- Peta dan bola dunia dari **data ketinggian asli** (Terrain Tiles SRTM/GEBCO): `alat/panggang_dem.py`, `alat/contoh/panggang_relief.contoh.py`. Garis pantai tipis, tepi dilebur. Jangan poligon datar.
- Bola dunia 3D three.js bertekstur data asli, cahaya matahari, atmosfer.
- Ilustrasi 2D bersih: gradasi lembut, batas lapisan bergelombang, bentuk organik, aliran berupa garis arus, tekstur sangat samar.

## 8. Kejujuran visual

- Lencana kanan atas **hanya** bila visual bisa menyesatkan tanpa label: `SKEMA · TIDAK BERSKALA`, `ILUSTRASI`, `PERKIRAAN LETAK`. Foto dan data asli tidak perlu.
- Klip 3D yang bentuk atau gerakannya rekaan wajib lencana.
- Angka skenario selalu disertai kata "skenario" atau "potensi".
- Yang tidak ada rekamannya digambar sebagai skema, dan pemilik diberi tahu.
- Skema, perkiraan, dan suara buatan juga disebut di deskripsi.

## 9. Efek suara

Pustaka: **sfx-kit CC0** (https://github.com/wyzowl/sfx-kit) di `<akar channel>/00-bersama/sfx-kit/`; katalog `catalogue.md`. Sumber lain: buatan sendiri (`alat/audio_lib.py`) dan data asli (sonifikasi seismogram). **Tanpa musik** kecuali pemilik minta.

- Pakai lewat `B.sfx("<id>", t, gain)` (titik sinkron sudah dihitung).
- Boleh: `foley`, `everyday-props`, `writing-and-drawing`, `time`, `data`, `tones`, `mechanical`, `impacts` (ringan). `B.sfx` menolak kategori lain.
- Dilarang: `whooshes`, `swishes-and-zips`, `swipes`, `reverse-whooshes`, `risers-and-fallers`, `cinematic-hits`, `booms-and-bass`, `notifications`, `logo-stings`, `celebration`, `digital`, `pops`, `shimmers`. Tidak ada sirene atau jeritan.
- Dengung, gemuruh, hantaman, nada rendah tetap buatan sendiri; suara gempa tetap sonifikasi data asli.
- Maksimal 1 efek per pergantian layar; efek turun 6 dB saat narasi (otomatis).
- Kredit tidak wajib (CC0); boleh ditulis di deskripsi: "Efek suara sebagian: SFX Kit by Wyzowl (CC0)".

| Kejadian | id | gain (dB) |
|---|---|---|
| geser lembar | `foley-paper-slide` | −21 |
| label tempel | `foley-paper-touch` | −27 |
| selotip | `props-tape` | −27 |
| stabilo | `writing-highlighter` | −23 |
| coretan / lingkaran | `writing-marker-draw` / `writing-pen-draw` | −26 |
| angka dihitung naik | `data-countup-short\|medium\|long` | −27 |
| stopwatch / jam | `time-stopwatch` / `time-clock` | −25 |
| angka mendarat | `data-number-land` | −27 |
| halaman / dokumen | `props-page-turn` | −26 |

Jeda VO: `audio_lib.py` memotong sebelum bunyi pertama (> −40 dB) karena transkrip sering menandai awal kata terlambat. Tetap dengarkan awal kalimat setelah tiap jeda.

## 10. Jenis adegan dan info detail objek

- Tiap bab memakai 5–7 dari: peta relief (orientasi lokasi, bukan latar permanen), blok/model 3D terpotong, penampang mekanisme, grafik data bergerak, foto/citra satelit asli, kliping dokumen, kartu aksi.
- **Info objek:** objek yang dibahas diberi callout (nama + 1 angka atau fakta, `UI.callout`), garis penunjuk tergambar dari titik ke label. Tampilkan saat disebut VO.
- **Label patokan:** gunung dan kota sekitar, lebih kecil dan redup dari label utama, memudar dekat kartu teks atau tepi layar.
- **Kliping:** berita media digambar ulang (nama media, tanggal, judul persis, tanpa logo/foto); tangkapan asli hanya dokumen lembaga pemerintah dan halaman judul jurnal.
- Satu episode harus naik kelas: minimal satu objek 3D atau penampang kunci baru.
