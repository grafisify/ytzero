# 02 · Menemukan *why* channel

Hasil: `channel/why.md`. Disetujui pemilik ⛔ sebelum ide konten dibuat.

*Why* bukan slogan. Ia adalah saringan yang dipakai di setiap keputusan: topik mana diambil, sudut mana dipilih, apa yang ditolak. Kalau sebuah ide tidak lolos *why*, ide itu bukan untuk channel ini walaupun ramai.

## Cara menemukannya: dari celah di riset niche

Ambil bacaan yang berulang di tabel bukti permintaan (tahap 1) dan rumuskan:

> **Yang sudah ada menjawab ___; channel ini menjawab ___, untuk ___ (penonton), karena ___ (alasan itu penting bagi mereka).**

Contoh pola (generik):
> Berita menjawab *apa yang terjadi*; channel ini menjawab *kenapa* dan *apa artinya buat penonton*, untuk orang yang tinggal di atas risikonya, karena risikonya nyata dan berulang.

Uji dengan tiga pertanyaan:
1. Apakah kalimat ini menjelaskan kenapa penonton memilih kita **dibanding** hasil teratas yang ada sekarang?
2. Apakah kalimat ini bisa **menolak** topik? (Kalau semua topik lolos, terlalu lebar.)
3. Apakah pemilik bisa menepatinya tiap episode dengan sumber daya yang ada?

## Isi `why.md`

1. **Kalimat posisi** (rumus di atas).
2. **Penonton:** siapa, di mana, sapaan (kamu/kalian/anda), nada (mis. menjelaskan ke teman).
3. **Kenapa niche ini** (4–5 poin dari riset). Contoh pola: topiknya berulang sehingga video lama naik lagi tiap ada kejadian baru; mekanismenya tidak bisa direkam kamera sehingga visual punya alasan untuk ada; tiap peristiwa punya alur alami *hook → mekanisme → kronologi → pelajaran*; nilai edukasi jelas di mata YouTube (sumber tercantum, suara asli).
4. **Tiga janji channel** yang terlihat di tiap video. Contoh pola: tiap angka ada sumbernya di deskripsi; skenario bukan ramalan; tiap video ditutup dengan hal yang bisa dilakukan penonton.
5. **Pembeda yang sulit ditiru** (dari tabel risiko tahap 1).
6. **Yang ditolak sejak awal** (topik, gaya, jenis judul).
7. **Pilar konten** (2–4). Contoh pola: *cerita peristiwa* (nama + tahun, sangat dicari) diselang-seling dengan *penjelasan mekanisme umum*, supaya channel tidak terasa berulang.
8. **Tagline** (≤ 8 kata, menyatakan janji, bukan mengulang nama).
9. **Nama, handle, deskripsi channel (< 1.000 karakter), 8–12 kata kunci channel.**

## Nama dan handle

- Buat 8–12 calon. Nama yang baik: 2 kata, mudah diucapkan dan dieja dari pendengaran, menyiratkan isi atau janji, tidak generik (pola "Di Balik …" terlalu umum dan sudah banyak dipakai).
- Cek tiap calon: `python alat/riset_yt.py cari "<nama>" -n 10` dan buka `https://www.youtube.com/@<handle>`. Halaman 404 berarti belum ada channel di handle itu, **tetapi** kepastiannya baru ada saat didaftarkan di YouTube Studio. Katakan apa adanya.
- Kalau nama sudah dipakai channel lain, catat angkanya (subscriber, jumlah video, aktivitas terakhir, tanggal cek) dan sarankan handle cadangan (`@<nama>id`, `@kanal<nama>`).
- Kalau pemilik bilang "kurang bagus", lakukan putaran riset nama berikutnya dengan **arah berbeda**, bukan variasi kecil dari daftar lama. Simpan semua putaran di `channel/riset-nama.md`.

## Kata kunci channel

Ambil dari `peta-keyword.md` (tahap 3): istilah yang diketik penonton, campuran istilah umum dan spesifik niche. Isi juga setelan channel: negara, bahasa, kategori default (mis. Pendidikan).
