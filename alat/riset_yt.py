"""Alat riset YouTube gratis (saran pencarian YouTube + yt-dlp; YouTube Data API opsional).

Perintah:
  python riset_yt.py saran "kenapa gempa" [--abjad]             saran pencarian (autocomplete) YouTube Indonesia
  python riset_yt.py cari "likuifaksi palu" [-n 20] [--detail]   hasil pencarian + tayangan (+ tanggal & subscriber jika --detail)
  python riset_yt.py cari "likuifaksi palu" --api [--sejak 2025-01-01]   versi YouTube Data API (butuh YOUTUBE_API_KEY)
  python riset_yt.py channel @handle [-n 60]                     video channel + median tayangan + outlier (>= 3x median)
  python riset_yt.py komentar <id/url video> [-n 300]             komentar teratas + daftar pertanyaan/keraguan penonton
  python riset_yt.py pantau @a @b [--csv data/pantau.csv]         rekam subscriber & median tayangan; tampilkan pertumbuhan sejak rekaman lalu

Tambahkan --md <file> untuk menyimpan hasil Markdown (ditambahkan di akhir file).
Semua angka adalah potret saat dijalankan; tulis tanggalnya di dokumen riset.

Catatan:
- Mode cepat (tanpa --detail) dan mode channel kadang menampilkan judul terjemahan otomatis bahasa Inggris.
  Angka tayangannya benar; buka video atau pakai --detail untuk judul asli.
  Jangan pakai youtube:lang=id di yt-dlp, karena "94 rb" lalu terbaca 94.
- --api: kunci gratis dari Google Cloud Console (aktifkan "YouTube Data API v3", buat API key), simpan sebagai
  variabel lingkungan YOUTUBE_API_KEY. Kuota gratis 10.000 unit/hari; satu pencarian ±102 unit (search 100 +
  videos 1 + channels 1), jadi ±95 pencarian/hari.
"""
import argparse, csv, datetime, json, os, re, shutil, statistics, string, subprocess, sys, urllib.error, urllib.parse, urllib.request

sys.stdout.reconfigure(encoding="utf-8")
HARI_INI = datetime.date.today()
KATA_TANYA = re.compile(r"\?|\b(kenapa|mengapa|bagaimana|gimana|gmn|apa(kah)?|kok|kapan|dimana|di mana|berapa|benarkah|beneran|emang|masa sih|apa iya)\b", re.I)


def saran(q, abjad=False):
    hasil, gagal = [], []
    kueri = [q] + ([f"{q} {c}" for c in string.ascii_lowercase] if abjad else [])
    for k in kueri:
        url = "https://suggestqueries.google.com/complete/search?client=firefox&ds=yt&hl=id&gl=id&q=" + urllib.parse.quote(k)
        try:
            with urllib.request.urlopen(url, timeout=15) as r:
                hasil += [s for s in json.loads(r.read().decode("utf-8", "replace"))[1] if s not in hasil]
        except (urllib.error.URLError, OSError, ValueError, IndexError) as e:
            gagal.append(k)
            print(f"Peringatan: saran untuk \"{k}\" gagal ({e}).", file=sys.stderr)
    if len(gagal) == len(kueri):
        sys.exit("Semua permintaan saran pencarian gagal. Periksa koneksi internet.")
    return hasil, gagal


def perlu_ytdlp():
    if not shutil.which("yt-dlp"):
        sys.exit("yt-dlp tidak ditemukan. Pasang dulu: pip install -U yt-dlp")


def jalankan_ytdlp(cmd):
    perlu_ytdlp()
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    if not r.stdout.strip():
        err = (r.stderr or "").strip().splitlines()
        print(f"Peringatan: yt-dlp tidak mengembalikan data untuk {cmd[1]}." +
              (f" Pesan terakhir: {err[-1]}" if err else "") +
              " Kalau YouTube baru berubah, perbarui: pip install -U yt-dlp", file=sys.stderr)
    return r.stdout


def ytdlp(target, flat=True, extra=()):
    cmd = ["yt-dlp", target, "--ignore-errors", "--no-warnings", "-j", *extra] + (["--flat-playlist"] if flat else ["--skip-download"])
    return [json.loads(l) for l in jalankan_ytdlp(cmd).splitlines() if l.strip()]


def api(endpoint, **params):
    params["key"] = os.environ["YOUTUBE_API_KEY"]
    url = f"https://www.googleapis.com/youtube/v3/{endpoint}?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def durasi_iso(d):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return ""
    hr, j, mn, dt = (int(x or 0) for x in m.groups())
    j += hr * 24
    return f"{j}:{mn:02d}:{dt:02d}" if j else f"{mn}:{dt:02d}"


def umur(tgl):
    if not tgl:
        return ""
    hari = (HARI_INI - datetime.datetime.strptime(tgl[:10].replace("-", ""), "%Y%m%d").date()).days
    return f"{hari} hr" if hari < 60 else (f"{hari // 30} bln" if hari < 730 else f"{hari // 365} thn")


def angka(v):
    return f"{v:,}".replace(",", ".") if isinstance(v, int) else "?"


def tabel(kepala, baris):
    t = ["| " + " | ".join(kepala) + " |", "|" + "---|" * len(kepala)]
    return "\n".join(t + ["| " + " | ".join(str(x).replace("|", "/").replace("\n", " ") for x in b) + " |" for b in baris])


def baris_video(views, dur, tgl, channel, sub, judul, vid):
    rasio = f"{views / sub:.1f}x" if sub and isinstance(views, int) else ""
    return [angka(views), dur, umur(tgl), channel, angka(sub) if sub else "", rasio, judul, vid]


def cari_ytdlp(q, n, detail):
    return [baris_video(v.get("view_count"), v.get("duration_string", ""), v.get("upload_date"), v.get("channel", ""),
                        v.get("channel_follower_count"), v.get("title", ""), v.get("id", ""))
            for v in ytdlp(f"ytsearch{n}:{q}", flat=not detail)]


def cari_api(q, n, sejak):
    p = dict(part="snippet", q=q, type="video", maxResults=min(n, 50), regionCode="ID", relevanceLanguage="id")
    if sejak:
        p["publishedAfter"] = f"{sejak}T00:00:00Z"
    ids = [i["id"]["videoId"] for i in api("search", **p)["items"]]
    if not ids:
        return []
    vids = api("videos", part="snippet,statistics,contentDetails", id=",".join(ids))["items"]
    cids = sorted({v["snippet"]["channelId"] for v in vids})
    subs = {c["id"]: int(c["statistics"].get("subscriberCount", 0)) or None
            for c in api("channels", part="statistics", id=",".join(cids))["items"]}
    urut = {i: k for k, i in enumerate(ids)}
    vids.sort(key=lambda v: urut[v["id"]])
    return [baris_video(int(v["statistics"].get("viewCount", 0)), durasi_iso(v["contentDetails"].get("duration")),
                        v["snippet"]["publishedAt"], v["snippet"]["channelTitle"], subs.get(v["snippet"]["channelId"]),
                        v["snippet"]["title"], v["id"]) for v in vids]


def url_channel(h):
    return h if h.startswith("http") else f"https://www.youtube.com/{h if h.startswith('@') else '@' + h}/videos"


def komentar(target, n):
    url = target if target.startswith("http") else f"https://www.youtube.com/watch?v={target}"
    d = ytdlp(url, flat=False, extra=["--write-comments", "--extractor-args", f"youtube:max_comments={n},all,0;comment_sort=top"])
    if not d:
        return f"Gagal mengambil komentar {target}."
    d, kom = d[0], d[0].get("comments") or []
    kom.sort(key=lambda c: c.get("like_count") or 0, reverse=True)
    tanya = sorted((c for c in kom if KATA_TANYA.search(c.get("text", ""))), key=lambda c: "?" not in c["text"])
    pendek = lambda c: [c.get("like_count") or 0, c["text"][:300]]
    return (f"### Komentar: {d.get('title')} ({d.get('channel')}, {angka(d.get('view_count'))} tayangan, {HARI_INI})\n\n"
            f"Diambil {len(kom)} komentar teratas; {len(tanya)} berisi pertanyaan/keraguan.\n\n"
            f"#### Pertanyaan dan keraguan penonton\n\n" + tabel(["Suka", "Komentar"], [pendek(c) for c in tanya[:40]]) +
            f"\n\n#### 20 komentar paling disukai\n\n" + tabel(["Suka", "Komentar"], [pendek(c) for c in kom[:20]]))


def pantau(handles, path):
    lama = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for r in csv.DictReader(f):
                lama[r["handle"]] = r
    baru, hasil = [], []
    for h in handles:
        out = jalankan_ytdlp(["yt-dlp", url_channel(h), "--flat-playlist", "--playlist-items", "0", "-J", "--no-warnings"])
        meta = json.loads(out) if out.strip() else {}
        vids = ytdlp(url_channel(h), extra=["--playlist-items", "1-15"])
        vw = [v["view_count"] for v in vids if isinstance(v.get("view_count"), int)]
        r = {"tanggal": HARI_INI.isoformat(), "handle": h, "channel": meta.get("channel") or (vids[0].get("channel") if vids else ""),
             "subscriber": meta.get("channel_follower_count") or (vids[0].get("channel_follower_count") if vids else "") or "",
             "median_15_terbaru": int(statistics.median(vw)) if vw else "", "video_terbaru": vids[0].get("title", "") if vids else ""}
        baru.append(r)
        p = lama.get(h)
        tumbuh = ""
        if p and str(p.get("subscriber") or "0").isdigit() and int(p.get("subscriber") or 0) > 0 and r["subscriber"]:
            hari = (HARI_INI - datetime.date.fromisoformat(p["tanggal"])).days
            selisih = int(r["subscriber"]) - int(p["subscriber"])
            tumbuh = f"{selisih:+,} dalam {hari} hr ({selisih / int(p['subscriber']) * 100:+.1f}%)".replace(",", ".")
        hasil.append([h, r["channel"], angka(r["subscriber"]) if r["subscriber"] else "?", angka(r["median_15_terbaru"]) if vw else "?",
                      tumbuh or "rekaman pertama", r["video_terbaru"]])
    ada = os.path.exists(path)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    if not baru:
        return "Tidak ada handle untuk dipantau."
    with open(path, "a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(baru[0]))
        if not ada:
            w.writeheader()
        w.writerows(baru)
    return (f"### Pantau pesaing ({HARI_INI}, disimpan ke {path})\n\n" +
            tabel(["Handle", "Channel", "Subscriber", "Median 15 terbaru", "Pertumbuhan subscriber", "Video terbaru"], hasil))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mode", choices=["saran", "cari", "channel", "komentar", "pantau"])
    p.add_argument("target", nargs="+")
    p.add_argument("-n", type=int, default=None)
    p.add_argument("--abjad", action="store_true", help="saran: perluas dengan a-z")
    p.add_argument("--detail", action="store_true", help="cari: ambil tanggal unggah & subscriber (lebih lambat)")
    p.add_argument("--api", action="store_true", help="cari: pakai YouTube Data API (butuh YOUTUBE_API_KEY)")
    p.add_argument("--sejak", help="cari --api: hanya video sejak YYYY-MM-DD")
    p.add_argument("--csv", default="pantau.csv", help="pantau: file riwayat")
    p.add_argument("--md", help="tambahkan hasil ke file Markdown ini")
    a = p.parse_args()
    q = " ".join(a.target)

    if a.mode == "saran":
        daftar, gagal = saran(q, a.abjad)
        teks = (f"### Saran pencarian YouTube: \"{q}\" ({HARI_INI})\n\n" + "\n".join(f"- {x}" for x in daftar) +
                (f"\n\n_Gagal diambil ({len(gagal)}): {', '.join(gagal)}_" if gagal else ""))
    elif a.mode == "cari":
        if a.api and not os.environ.get("YOUTUBE_API_KEY"):
            sys.exit("YOUTUBE_API_KEY belum diset. Jalankan tanpa --api atau set kuncinya dulu.")
        baris = cari_api(q, a.n or 20, a.sejak) if a.api else cari_ytdlp(q, a.n or 20, a.detail)
        kepala = ["Tayangan", "Durasi", "Umur", "Channel", "Subscriber", "Rasio tayangan/sub", "Judul", "ID"]
        teks = f"### Hasil pencarian YouTube: \"{q}\" ({HARI_INI}, {len(baris)} teratas{', API' if a.api else ''})\n\n" + tabel(kepala, baris)
    elif a.mode == "channel":
        vids = ytdlp(url_channel(a.target[0]), extra=["--playlist-items", f"1-{a.n or 60}"])
        vw = [v["view_count"] for v in vids if isinstance(v.get("view_count"), int)]
        med = statistics.median(vw) if vw else 0
        baris = [[angka(v.get("view_count")), f"{v['view_count'] / med:.1f}x" if med and v.get("view_count") else "",
                  v.get("duration_string", ""), v.get("title", ""), v.get("id", "")] for v in vids]
        outl = [b for b in baris if b[1] and float(b[1][:-1]) >= 3]
        teks = (f"### Channel {a.target[0]} ({HARI_INI}, {len(vids)} video terbaru)\n\nMedian tayangan: {angka(int(med))}. "
                f"Outlier (>= 3x median): {len(outl)} video.\n\n" + tabel(["Tayangan", "x median", "Durasi", "Judul", "ID"], baris))
    elif a.mode == "komentar":
        teks = komentar(a.target[0], a.n or 300)
    else:
        teks = pantau(a.target, a.csv)
    print(teks)
    if a.md:
        with open(a.md, "a", encoding="utf-8") as f:
            f.write(teks + "\n\n")


if __name__ == "__main__":
    main()
