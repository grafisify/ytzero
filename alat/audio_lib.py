"""Pustaka campur audio per bab: VO + jeda + SFX buatan + ambient + ducking -> wav, waktu.js, master per bab.
Pakai (lihat templat/bab_audio.templat.py):
    from audio_lib import *
    B = Bab(EP, "3", jeda={"frasa awal segmen": detik, ...}, intro=2.5, outro=2.5)   # EP = folder episode
    B.put(B.drone(8) * env(n(8), 2, 5), 0, -32)          # suara, waktu timeline (dtk), level (dB)
    B.put(B.seismo("1994-chto"), B.a("Gempa itu pecah") + .5, -22)
    B.tulis()                                            # -> <EP>/05-adegan/bab3/audio/bab3.wav, bab3-master.flac, <EP>/05-adegan/bab3/waktu.js
Masukan: <EP>/episode.json (bab[].vo), <EP>/02-audio/vo/<file>, <EP>/02-audio/transkrip/vo-<id>.json (dari transkrip.py), <EP>/03-aset/seismik/sonif-*.wav.
Waktu: B.a("frasa") / B.b("frasa") = awal/akhir segmen yang teksnya DIAWALI frasa itu (ejaan transkrip, termasuk salah dengarnya);
       B.kata("awalan", ke=0) = waktu kata; semuanya sudah digeser oleh jeda yang disisipkan.
Jeda disisipkan SESUDAH segmen yang diawali frasa, dipotong di titik paling hening; kalau jatuh di tengah ucapan (> -38 dB) jeda itu dilewati + diberi peringatan.
Butuh: ffmpeg, numpy, scipy."""
import json, os, subprocess, numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
SR=44100
# olahan VO bawaan: buang gemuruh <70 Hz, kurangi "boomy" 250 Hz, tambah kejelasan 3,5 kHz. Sesuaikan dengan karakter suara (sesuaikan per suara).
AF="highpass=f=70,equalizer=f=250:t=q:w=1.0:g=-2,equalizer=f=3500:t=q:w=0.9:g=2.5,equalizer=f=9000:t=h:w=0.7:g=1.5"
def db(x): return 10**(x/20)
def lp(x,f,o=4): return sosfilt(butter(o,f,'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def bp(x,a,b,o=2): return sosfilt(butter(o,[a,b],'band',fs=SR,output='sos'),x)
def env(n,a,r):
    e=np.ones(n); a=min(int(a*SR),n); r=min(int(r*SR),n)
    if a: e[:a]=np.linspace(0,1,a)
    if r: e[-r:]*=np.linspace(1,0,r)
    return e
def norm(x): return x/(np.abs(x).max()+1e-9)
class Bab:
    def __init__(s,ep,nama,jeda=None,intro=2.0,outro=2.5,seed=7,af=AF):
        s.ep=os.path.abspath(ep); s.nama=nama; s.rng=np.random.default_rng(seed)
        cfg=json.load(open(os.path.join(s.ep,"episode.json"),encoding="utf-8")); b=[x for x in cfg["bab"] if x["id"]==nama]
        assert b,"bab '%s' tidak ada di episode.json"%nama
        raw=subprocess.run(["ffmpeg","-v","error","-i",os.path.join(s.ep,"02-audio","vo",b[0]["vo"]),"-af",af,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
        assert raw,"VO tidak terbaca: "+b[0]["vo"]
        vo=np.frombuffer(raw,np.float32).astype(float); s.seg=json.load(open(os.path.join(s.ep,"02-audio","transkrip","vo-%s.json"%nama),encoding="utf-8")); s.intro=intro
        s.cut=[];s.add=[];s.ci=[]
        def rms(i): return float(np.sqrt(np.mean(vo[max(0,i-441):i+441]**2))+1e-9)
        for k,v in (jeda or {}).items():
            m=[i for i,x in enumerate(s.seg) if x["teks"].startswith(k)]
            assert m, "frasa jeda tidak ketemu: "+k
            i=m[0]; t1=s.seg[i]["kata"][-1]["t1"]; t2=s.seg[i+1]["t0"] if i+1<len(s.seg) else t1+0.3
            lo=int((t1-0.08)*SR); hi=int((max(t2,t1+0.12)+0.10)*SR)
            # (Ep 6) jangan memotong di dalam kata berikut: transkrip sering menandai awal kata terlambat (bunyi "s" terlewat).
            # batasi titik potong sebelum bunyi pertama (> -40 dB) sesudah akhir segmen ini, diukur dari audio
            for q in range(int((t1+0.03)*SR),hi,220):
                if 20*np.log10(rms(q))>-40: hi=max(lo+441,q-441); break
            best=min(range(lo,hi,220),key=rms); r=20*np.log10(rms(best))
            if r>-38: print("  ! jeda '%s' jatuh di tengah ucapan (%.0f dB) -> DILEWATI"%(k,r)); continue
            s.cut.append(best/SR); s.add.append(v); s.ci.append(i)
        o=sorted(zip(s.cut,s.add,s.ci)); s.cut=[c for c,_,_ in o]; s.add=[a for _,a,_ in o]; s.ci=[i for _,_,i in o]
        parts=[np.zeros(int(intro*SR))]; prev=0
        for c,a in zip(s.cut,s.add):
            i=int(c*SR); x=vo[prev:i].copy(); f=min(220,len(x)); x[-f:]*=np.linspace(1,0,f); parts+= [x,np.zeros(int(a*SR))]; prev=i
        parts+=[vo[prev:],np.zeros(int(outro*SR))]
        s.V=np.concatenate(parts); s.N=len(s.V); s.S=np.zeros(s.N); s.dur=s.N/SR
    def T(s,t): return t+s.intro+sum(a for c,a in zip(s.cut,s.add) if t>c)
    def off(s,j): return s.intro+sum(a for a,i in zip(s.add,s.ci) if i<j)   # geser untuk segmen ke-j
    def kata(s,k,i=0):   # waktu timeline kata ke-i yang diawali k (huruf/angka saja)
        w=[(j,x) for j,g in enumerate(s.seg) for x in g["kata"] if "".join(c for c in x["w"].lower() if c.isalnum()).startswith(k)]
        assert w,"kata tidak ketemu: "+k
        return w[i][1]["t0"]+s.off(w[i][0])
    def _seg(s,p):
        m=[j for j,x in enumerate(s.seg) if x["teks"].startswith(p)]
        assert m,"frasa tidak ketemu: "+p
        return m[0]
    def a(s,p): j=s._seg(p); return s.seg[j]["t0"]+s.off(j)
    def b(s,p): j=s._seg(p); return s.seg[j]["kata"][-1]["t1"]+s.off(j)
    def put(s,x,t,g):
        i=max(0,int(t*SR)); x=x[:max(0,s.N-i)]; s.S[i:i+len(x)]+=x*db(g)
    # ---- sumber suara buatan sendiri (semua berbenih) ----
    def noise(s,d): return s.rng.standard_normal(int(d*SR))
    def ombak(s,d,per=7.5):            # ombak jauh
        n=int(d*SR); x=bp(lp(s.noise(d),900),120,700)*(0.55+0.45*np.sin(2*np.pi*np.arange(n)/SR/per)**2); return norm(x)
    def gemuruh(s,d,f=260,naik=2.0):   # gemuruh rendah membesar (air/batuan)
        n=int(d*SR); return norm(lp(s.noise(d),f)*np.linspace(0.05,1,n)**naik)
    def surut(s,d):                    # air surut/terkuras: desis turun + gemuruh
        n=int(d*SR); tt=np.arange(n)/SR; x=s.noise(d); o=np.zeros(n)
        for f0,f1,g in [(2600,500,.5),(900,180,1.0)]:
            k=8; 
            for j in range(k):
                i0=j*n//k; i1=(j+1)*n//k; f=f0+(f1-f0)*(j+.5)/k; o[i0:i1]+=g*bp(x,f*.6,f*1.4)[i0:i1]
        return norm(o*np.linspace(1,.25,n))
    def drone(s,d,f0=55.0):            # ambient khas channel
        n=int(d*SR); tt=np.arange(n)/SR
        x=sum(np.sin(2*np.pi*f*tt+p)*(0.6+0.4*np.sin(2*np.pi*r*tt+p)) for f,p,r in [(f0,0,.07),(f0*1.498,1.3,.05),(f0*2.004,2.1,.09),(f0*3.0,0.4,.04)])
        return norm(x+0.5*bp(s.noise(d),300,900)*(0.5+0.5*np.sin(2*np.pi*0.06*tt)))
    def nada(s,d,f0,f1=None,harm=.4,decay=0.0):   # nada sinus (opsional naik/turun, meluruh)
        n=int(d*SR); tt=np.arange(n)/SR; f=np.linspace(f0,f1 or f0,n); ph=2*np.pi*np.cumsum(f)/SR
        return (np.sin(ph)+harm*np.sin(1.5*ph))*np.exp(-tt*decay)
    def hantam(s,d=3.0,f=70,dasar=32): # hantaman rendah (judul/kartu)
        n=int(d*SR); tt=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(f*np.exp(-tt*1.8)+dasar)/SR)*np.exp(-tt*1.6)
    def detak(s):                      # satu detak jam
        m=int(0.05*SR); t=np.arange(m)/SR; return np.sin(2*np.pi*1800*t)*np.exp(-t*120)+0.4*bp(s.rng.standard_normal(m),2500,6000)*np.exp(-t*200)
    def klik(s,f=900):                 # klik data halus (label/angka muncul)
        m=int(0.09*SR); t=np.arange(m)/SR; return np.sin(2*np.pi*f*t)*np.exp(-t*70)+.3*np.sin(2*np.pi*f*2.01*t)*np.exp(-t*110)
    def retak(s,d=1.2):                # batuan patah/lepas: butir kasar + sub
        n=int(d*SR); t=np.arange(n)/SR; g=(s.rng.random(n)<0.004*np.exp(-t*2.5)).astype(float)*s.rng.standard_normal(n)
        return norm(lp(np.convolve(g,np.exp(-np.arange(400)/60.0),'same'),1800)+0.9*np.sin(2*np.pi*48*t)*np.exp(-t*3))
    def seismo(s,th,lpf=600):   # sonifikasi seismogram asli: <EP>/aset/seismik/sonif-<th>.wav (dari sonifikasi.py)
        _,q=wavfile.read(os.path.join(s.ep,"03-aset","seismik","sonif-%s.wav"%th)); q=q/32767.0; return lp(q,lpf)*env(len(q),0.6,2.0)
    def berkas(s,path):          # suara dari file sendiri (mono 44,1 kHz dibuat otomatis), mis. rekaman lapangan pemilik
        raw=subprocess.run(["ffmpeg","-v","error","-i",path,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
        return norm(np.frombuffer(raw,np.float32).astype(float))
    # sfx-kit (Wyzowl, CC0) di <akar channel>/00-bersama/sfx-kit — aturan: panduan/08: HANYA kategori kertas/benda/tulis/waktu/data/dentang/mekanis kecil.
    # Titik sinkron file (sync.at) dipertemukan dengan momen t. Contoh: B.sfx("foley-paper-slide", t_geser, -21)
    SFX_BOLEH=("foley","everyday-props","writing-and-drawing","time","data","tones","mechanical","impacts")
    def sfx(s,nama,t,g):
        if not hasattr(s,"_sfx"):
            d=s.ep
            while not os.path.exists(os.path.join(d,"00-bersama","sfx-kit","sounds.json")):
                if os.path.dirname(d)==d: raise SystemExit("sfx-kit tidak ketemu: klon https://github.com/wyzowl/sfx-kit ke <akar channel>/00-bersama/sfx-kit")
                d=os.path.dirname(d)
            s._sfxd=os.path.join(d,"00-bersama","sfx-kit"); s._sfx={x["id"]:x for x in json.load(open(os.path.join(s._sfxd,"sounds.json"),encoding="utf-8"))["sounds"]}
        x=s._sfx[nama]; assert x["category"] in s.SFX_BOLEH, "kategori sfx-kit dilarang (panduan/08) (whoosh/riser/boom/notifikasi): "+nama
        s.put(s.berkas(os.path.join(s._sfxd,x["file"])),t-x["sync"].get("at",0),g)
    # ---- keluaran ----
    def tulis(s,proyek=None):
        proyek=proyek or os.path.join(s.ep,"05-adegan","bab"+s.nama)
        vv=np.abs(s.V); k=int(0.2*SR); ev=np.convolve(vv,np.ones(k)/k,'same'); duck=np.where(ev>0.01,db(-6),1.0); duck=np.convolve(duck,np.ones(k)/k,'same')
        M=s.V+s.S*duck; os.makedirs(proyek+"/audio",exist_ok=True); w=proyek+"/audio/bab%s.wav"%s.nama
        g=0.9/np.abs(M).max(); wavfile.write(w,SR,(M*g).astype(np.float32))
        # stem terpisah untuk paket CapCut (panduan/07 §4): vo + sfx = campuran di atas, gain sama
        wavfile.write(proyek+"/audio/bab%s-vo.wav"%s.nama,SR,(s.V*g).astype(np.float32)); wavfile.write(proyek+"/audio/bab%s-sfx.wav"%s.nama,SR,(s.S*duck*g).astype(np.float32))
        segs=[{"a":round(x["t0"]+s.off(j),3),"b":round(x["kata"][-1]["t1"]+s.off(j),3),"teks":x["teks"]} for j,x in enumerate(s.seg)]
        kata=[{"w":k["w"],"t0":round(k["t0"]+s.off(j),3),"t1":round(k["t1"]+s.off(j),3)} for j,x in enumerate(s.seg) for k in x["kata"]]
        open(proyek+"/waktu.js","w").write("window.DUR=%.3f;window.SEG=%s;window.KATA=%s;"%(s.dur,json.dumps(segs,ensure_ascii=False),json.dumps(kata,ensure_ascii=False)))
        m=proyek+"/audio/bab%s-master.flac"%s.nama
        subprocess.run(["ffmpeg","-v","error","-y","-i",w,"-af","loudnorm=I=-15:TP=-1.5:LRA=11","-ar","48000","-c:a","flac",m],check=True)
        for i,x in enumerate(segs): print(i,x["a"],x["b"],x["teks"])   # indeks ini = sa(i)/sb(i) di babN.js
        print("durasi %.1f dtk ->"%s.dur,m)
n=lambda d:int(d*SR)   # detik -> jumlah sampel (untuk env)
