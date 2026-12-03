# 01 · Riset niche

Hasil: `channel/riset-niche.md` (templat `templat/riset-niche.md`). Pemilik memilih satu niche di akhir tahap ini ⛔.

## Tujuan

Menemukan wilayah topik yang memenuhi tiga syarat sekaligus:

1. **Permintaan nyata.** Orang Indonesia (atau pasar sasaran) mencari dan menonton topik ini, termasuk video lama.
2. **Jawaban yang ada masih lemah.** Hasil teratas berumur tua, pendek, dangkal, berupa klip berita, atau format yang tidak cocok dengan pertanyaannya.
3. **Pemilik bisa memegang pembeda dalam jangka panjang.** Sesuatu yang sulit ditiru channel produksi massal: riset dokumen primer, suara asli, data/tempat nyata, visual yang punya alasan untuk ada.

## Langkah

### 1. Tanyakan kerangka ke pemilik (singkat)
Bahasa dan pasar, format (panjang/Shorts/keduanya), kemampuan produksi (narasi sendiri? animasi? syuting?), minat pribadi, target (cepat tumbuh vs RPM tinggi). Kalau pemilik menjawab "terserah, yang cepat grow", tetap sajikan 3 kandidat.

### 2. Daftar 6–10 calon wilayah, lalu sempitkan ke 3
Calon yang baik biasanya berbentuk **"hal yang dialami/dilihat penonton setiap hari atau sesekali, tetapi mekanismenya tidak terlihat"**. Contoh pola: bencana alam di negaranya, infrastruktur kota, ekonomi di balik barang sehari-hari, sejarah tempat yang dilewati orang, tubuh manusia.

Cepat buang calon yang:
- hanya bisa dijual dengan menakut-nakuti atau gosip;
- tidak punya sumber primer;
- seluruh nilainya bergantung pada kecepatan berita (kalah dari media);
- tidak bisa memberi penonton sesuatu untuk dilakukan atau dicek setelah menonton.

### 3. Kumpulkan bukti permintaan (per kandidat 8–15 kueri)
Untuk tiap kandidat, tulis kueri dalam bentuk yang diketik orang: **"kenapa …", "bagaimana …", "apa yang terjadi …", "dari mana …", "ke mana …", nama peristiwa + tahun, nama tempat**.

```bash
python alat/riset_yt.py saran "kenapa jakarta" --abjad --md channel/data/saran.md
python alat/riset_yt.py cari "kenapa jakarta banjir" -n 15 --detail --md channel/data/cari.md
```

Untuk tiap kueri, catat 2–3 hasil yang paling relevan dengan format: `tayangan · durasi · umur · channel · judul`, lalu satu kalimat **bacaan**. Bacaan inilah intinya. Pola yang dicari:

| Pola di hasil teratas | Artinya |
|---|---|
| Video teratas berumur 5–11 tahun dan durasi 3–4 menit, tayangan ratusan ribu–jutaan | Permintaan terbukti, jawaban usang. **Peluang terbaik.** |
| Didominasi klip TV/berita 1–6 menit | Orang mencari, tetapi yang tersedia liputan "apa yang terjadi", bukan penjelasan "kenapa". Peluang. |
| Hanya Shorts | Ada minat; video panjang belum ada. Peluang, besar permintaan belum pasti. |
| Tidak ada video relevan sama sekali di 8 teratas | Celah isi, **tetapi** bisa berarti tidak ada yang mencari. Uji lewat saran pencarian dan Google Trends. |
| Video panjang 8–15 menit baru (≤ 1 tahun) dari channel kecil sudah ratusan ribu | Format terbukti jalan **sekarang**; pesaing juga sudah masuk. |
| Topik global sudah dijawab channel asing, versi lokal belum | Peluang lokalisasi dengan data tempat sendiri. |

### 4. Peta pesaing
Dua tabel:
- **Ceruk sama/bersebelahan di pasar sasaran:** channel, angka (subscriber, total tayangan, jumlah video, tanggal dibuat), format, catatan. Tandai yang **paling dekat** dengan konsep kita dan yang **tumbuh cepat** (channel umur < 1 tahun dengan puluhan ribu subscriber = tanda ceruk sedang ramai dimasuki).
- **Acuan format luar negeri:** channel besar yang formatnya patut dipelajari dan apa tepatnya yang dipelajari (struktur, pembuka, cara visual menjelaskan).

```bash
python alat/riset_yt.py channel @pesaing -n 60 --md channel/data/pesaing.md
```
Video dengan tayangan ≥ 3× median channelnya adalah **outlier**: topik/kemasan yang menarik penonton di luar basis subscriber. Kumpulkan judul outlier dari semua pesaing; pola yang berulang adalah sinyal permintaan paling kuat.

Cari juga pesaing dengan **konsep visual atau nama yang sama** walau masih kecil. Ini bukan alasan mundur, tetapi wajib dilaporkan.

Pertumbuhan pesaing tidak terlihat dari satu kali cek. Rekam berkala (mis. tiap Senin) dan lihat selisihnya:
```bash
python alat/riset_yt.py pantau @pesaing1 @pesaing2 @pesaing3 --csv channel/data/pantau.csv
```
Rekaman pertama hanya mencatat; mulai rekaman kedua alat menampilkan pertambahan subscriber dan persentasenya. Channel yang tumbuh > 10% per bulan menandai ceruk yang sedang ramai.

### 5. Risiko dan penangkalnya
Tabel `risiko | seberapa nyata | penangkal`. Minimal pertimbangkan: ceruk cepat penuh, gaya visual mudah ditiru/dicap buatan mesin, kebijakan konten massal YouTube, topik sensitif (pemerintah, korban, agama), data cepat basi, nama/handle sudah dipakai, RPM rendah.

### 6. Uang (keyakinan rendah)
Kumpulkan 2–3 perkiraan RPM pasar sasaran per kategori, sebutkan sumbernya dan bahwa angkanya saling berbeda. Terjemahkan ke rupiah per 1 juta tayangan. Tegaskan: jangan dipakai untuk perencanaan sebelum ada data channel sendiri. Untuk RPM rendah, pertumbuhan datang dari volume tayangan dan sponsor.

### 7. Kesimpulan singkat (ditulis paling akhir, ditaruh paling atas)
5 poin: permintaan, kualitas jawaban yang ada, pesaing, pembeda yang bisa dipegang, uang. Lalu tabel pilihan niche + rekomendasi + pertanyaan ke pemilik.

### 8. Yang belum diketahui
Daftar jujur: volume pencarian pasti, retensi, angka channel yang gagal diambil, dugaan yang belum ada datanya.

## Kriteria niche yang baik (pakai sebagai skor 1–5 di tabel pilihan)

| Kriteria | Pertanyaan |
|---|---|
| Permintaan | Ada kueri dengan video ratusan ribu+ tayangan? |
| Celah | Jawaban teratas usang/pendek/dangkal? |
| Evergreen + pemicu | Video lama bisa naik lagi tiap ada kejadian/musim/ulang tahun peristiwa? |
| Mekanisme tak terlihat | Ada alasan kuat untuk visual/animasi/penjelasan, bukan sekadar membacakan berita? |
| Sumber primer | Ada lembaga, jurnal, data terbuka? |
| Dekat dengan penonton | Menyangkut tempat tinggal, uang, keselamatan, atau keseharian penonton? |
| Stok ide | Bisa membuat ≥ 30 episode tanpa mengulang objek? |
| Pembeda tahan lama | Apa yang sulit ditiru pesaing massal? |
