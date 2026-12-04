#!/usr/bin/env python3
"""buat.py <folder_thumbnail> [A B C ...]
Memotret <folder>/thumb.html?v=<id> untuk tiap opsi (bawaan: semua <div class="v" id="..."> di file itu) ->
  out/thumb-<id>.jpg   1920x1080, JPG < 2 MB (siap unggah)
  out/lembar.jpg       semua opsi berdampingan (untuk dibandingkan pemilik)
  out/kecil.png        tiap opsi di lebar 320 px (uji keterbacaan; teks utama harus masih terbaca di sini)
Chrome: variabel CHROME (path/pembungkus), atau dicari otomatis. Butuh: pillow."""
import os, re, sys, subprocess, shutil
from PIL import Image
if len(sys.argv) < 2: sys.exit(__doc__)
D = os.path.abspath(sys.argv[1]); H = os.path.join(D, "thumb.html"); O = os.path.join(D, "out"); os.makedirs(O, exist_ok=True)
ids = sys.argv[2:] or re.findall(r'class="v" id="(\w+)"', open(H, encoding="utf-8").read())
def chrome():
    k = [os.environ.get("CHROME"), shutil.which("google-chrome"), shutil.which("chromium"), shutil.which("chromium-browser"), shutil.which("chrome"),
         r"C:\Program Files\Google\Chrome\Application\chrome.exe", r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"]
    for p in k:
        if p and os.path.exists(p): return p
    sys.exit("Chrome tidak ketemu: set variabel CHROME")
C = chrome(); ims = []
for v in ids:
    png = os.path.join(O, v + ".png"); url = "file:///" + H.replace(os.sep, "/").lstrip("/") + "?v=" + v
    subprocess.run([C, "--headless=new", "--hide-scrollbars", "--window-size=1920,1080", "--virtual-time-budget=8000", "--screenshot=" + png, url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if not os.path.exists(png): sys.exit("gagal memotret opsi " + v)
    im = Image.open(png).convert("RGB"); q = 92; jpg = os.path.join(O, f"thumb-{v}.jpg")
    while True:
        im.save(jpg, quality=q)
        if os.path.getsize(jpg) < 2_000_000 or q <= 70: break
        q -= 4
    os.remove(png); ims.append(im); print(jpg, im.size, os.path.getsize(jpg) // 1024, "KB")
n = len(ims); kol = 2 if n > 1 else 1; brs = -(-n // kol)
L = Image.new("RGB", (960 * kol, 540 * brs), "#111")
for i, im in enumerate(ims): L.paste(im.resize((960, 540), Image.LANCZOS), ((i % kol) * 960, (i // kol) * 540))
L.save(os.path.join(O, "lembar.jpg"), quality=90)
K = Image.new("RGB", (n * 336 + 16, 205), "#0f0f0f")   # latar gelap seperti tema YouTube
for i, im in enumerate(ims): K.paste(im.resize((320, 180), Image.LANCZOS), (16 + i * 336, 12))
K.save(os.path.join(O, "kecil.png")); print("->", os.path.join(O, "lembar.jpg"), "·", os.path.join(O, "kecil.png"))
