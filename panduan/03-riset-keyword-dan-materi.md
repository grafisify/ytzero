# 03 · Riset keyword dan materi

Hasil: `channel/peta-keyword.md` (level channel) dan, per episode, bagian keyword di `brief.md`.

Dua mesin penemuan di YouTube bekerja berbeda, dan ide yang baik melayani keduanya:

| | Pencarian | Rekomendasi (beranda, video terkait) |
|---|---|---|
| Pemicu | Orang mengetik pertanyaan | YouTube menebak apa yang akan ditonton dan **ditonton sampai habis** |
| Yang menentukan | Kecocokan judul/deskripsi/isi dengan kueri, lalu kepuasan penonton | Klik dari tayangan (CTR), durasi tonton, kepuasan, kemiripan dengan video yang sudah ditonton penonton |
| Umur | Panjang (evergreen), naik lagi saat ada pemicu | Ledakan awal, lalu bertahan kalau terus ditonton |
| Tugas riset | Temukan **kata yang diketik orang** | Temukan **rasa penasaran yang membuat orang klik dan bertahan** |

Video terkuat memakai kueri yang dicari (supaya ditemukan) dan kemasan yang memancing rasa penasaran (supaya diklik dari beranda). Video terkait dari video laris pesaing juga jalur besar: topik yang sama dengan video laris membuat kita ikut tampil di sampingnya.

## Langkah

### 1. Kumpulkan bahasa penonton
- `python alat/riset_yt.py saran "<kata pangkal>" --abjad` untuk tiap kata pangkal (topik, nama tempat, nama peristiwa, "kenapa <topik>", "apa itu <istilah>", "<peristiwa> <tahun>").
- Catat **ejaan dan istilah yang benar-benar dipakai**. Contoh nyata: saran untuk *likuefaksi* (baku) semuanya keluar sebagai **likuifaksi**. Judul dan deskripsi harus memuat bentuk yang dicari; bentuk baku boleh ikut di deskripsi.
- Baca judul 20 video teratas, lalu tambang komentar 3–5 video paling laris di topik itu: `python alat/riset_yt.py komentar <id video> -n 300 --md channel/data/komentar.md`. Alat memisahkan komentar berisi pertanyaan/keraguan (yang memuat "?" didahulukan). Komentar berisi pertanyaan yang belum terjawab (contoh nyata dari video likuefaksi: *"Likuifaksi… mau bikin prosedur tindakan preventif kaya apa??"*), salah paham yang beredar (mis. bencana dianggap hanya hukuman, menolak penjelasan ilmiah), dan kata-kata emosional penonton. Ini bahan hook, bab "salah paham yang diluruskan", dan penutup "apa yang bisa dilakukan". Peka: komentar duka dan keagamaan dipakai untuk memahami penonton, bukan untuk diolok-olok.
- **Google Trends** (manual, gratis; pustaka tidak resmi seperti `pytrends` sering diblokir): buka trends.google.com → wilayah **Indonesia** → rentang **5 tahun terakhir** → ganti "Penelusuran web" menjadi **"Penelusuran YouTube"**. Bandingkan 3–5 istilah sekaligus (mis. ejaan baku vs ejaan populer, istilah vs nama peristiwa). Catat: (a) istilah mana yang lebih tinggi, (b) puncak musiman/ulang tahun peristiwa, (c) bagian **Kueri terkait → Naik** untuk ide baru, (d) **Subwilayah** untuk tahu provinsi mana paling tertarik. Simpan tangkapan layar ke `channel/data/` dengan tanggal di nama file.
- **YouTube Studio → Analytics → tab Riset** (setelah channel punya penonton; hanya pemilik yang bisa membuka, minta pemilik mengirim tangkapan layar atau menyalin daftarnya): *Penelusuran penonton Anda* menunjukkan apa yang dicari penonton channel ini; *Penelusuran di YouTube* menunjukkan kueri seputar topik, dan kueri yang ditandai sebagai **kesenjangan konten** berarti hasil yang tersedia belum memuaskan pencari. Ini satu-satunya sumber gratis yang berasal langsung dari data pencarian YouTube; dahulukan di atas semua perkiraan.

### 2. Ukur tiap kueri
Untuk tiap kueri penting jalankan `riset_yt.py cari "<kueri>" -n 15 --detail` (atau `--api` bila `YOUTUBE_API_KEY` tersedia; tambahkan `--sejak YYYY-MM-DD` untuk melihat hanya video baru, berguna mengukur apakah format panjang sedang jalan **sekarang**) dan isi:

| Kueri | Hasil teratas (tayangan · durasi · umur · channel) | Kekuatan pesaing | Celah | Pemicu ulang |
|---|---|---|---|---|

- **Kekuatan pesaing:** video panjang yang baru dan bagus = berat; klip berita/Shorts/video tua = ringan.
- **Rasio tayangan/subscriber** (kolom di `--detail`): video ≥ 1× subscriber channelnya berarti topik itu menarik penonton baru, bukan hanya pelanggan lama.
- **Pemicu ulang:** ulang tahun peristiwa, musim (hujan, kemarau, mudik), kejadian serupa, kebijakan baru. Topik dengan pemicu ulang membuat video lama naik lagi.

### 3. Kelompokkan jadi peta keyword
Kelompokkan kueri menjadi 5–10 klaster topik. Per klaster: kueri utama (paling dicari), kueri turunan (pertanyaan spesifik), istilah teknis yang perlu dijelaskan, nama tempat/peristiwa yang menjadi pintu masuk. Klaster yang paling dicari dan paling lemah pesaingnya = kandidat episode awal.

Prioritaskan **nama peristiwa + tahun** dan **nama tempat yang dikenal luas**. Orang lebih sering mencari "Palu 2018", "Tsunami Aceh", "Lumpur Lapindo" daripada istilah konsep ("likuefaksi", "subduksi"). Istilah konsep masuk sebagai pertanyaan di judul ("Kenapa Tanah Bisa Mengalir?").

### 4. Riset materi (per ide yang lolos)
Materi diriset sedalam keyword, karena kepuasan penonton (yang menentukan rekomendasi) datang dari isi:
- **Sumber primer:** lembaga resmi, jurnal (cari lewat Google Scholar, halaman penerbit, repositori kampus), data terbuka, dokumen operator. Media hanya untuk kronologi dan kutipan, selalu disebut "menurut …".
- **Satu tabel fakta**: klaim · angka · sumber · tahun · status (✔ terverifikasi / ⚠ angka berbeda antar sumber / ✖ dibuang). Angka yang berbeda antar sumber ditulis keduanya beserta sumbernya; angka resmi didahulukan.
- **Istilah yang sering tertukar** dicatat definisinya (contoh: tinggi gelombang di alat ukur ≠ tinggi rayapan air di pantai ≠ jarak genangan ke darat). Salah istilah mengubah arti.
- **Aset asli + lisensi:** foto, citra satelit, data, dokumen yang boleh dipakai, dengan URL halaman sumber dan teks lisensi apa adanya. Jangan menulis "domain publik" tanpa bukti.
- **Salah paham yang beredar** (dari komentar dan video pesaing) + bantahan bersumber.
- **Tindakan untuk penonton** yang bisa dilakukan setelah menonton.

### 5. Masukkan keyword ke kemasan
- Judul: kueri utama di depan atau tepat setelah hook; ≤ 60–70 karakter.
- Deskripsi: dua kalimat pertama memuat kueri utama + hook (tampil di hasil pencarian); kueri turunan dan istilah baku muncul alami di paragraf berikutnya.
- Chapter dengan judul yang juga kueri turunan ("Kenapa rumah bisa berpindah 1 km?").
- Subtitle SRT lengkap diunggah (teks lisan ikut terbaca mesin).
- Ucapkan kueri utama di 30 detik pertama narasi.
- Tag 8–12 (pengaruhnya kecil; utamakan ejaan alternatif dan salah ketik umum).
