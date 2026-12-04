#!/usr/bin/env python3
"""capcut_draft.py <folder_episode> [--nama NAMA_DRAFT] [--templat FOLDER_DRAFT_LOKAL] [--manifes capcut/teks.json]
Buat SATU draft CapCut Desktop Windows BARU dari paket <ep>/08-capcut/ (lihat panduan/07-produksi-konten.md §4).
Format manifes (detik): video[], audio[], overlays[], texts[] — dihasilkan alat/capcut_paket.py.
- Tidak pernah menimpa atau mengubah draft CapCut milik pemilik yang sudah ada.
- Tidak menyalin media besar ke C:; media direferensikan langsung di M: (lokasi aslinya).
- Catatan jujur: format draft_content.json CapCut adalah format internal tak terdokumentasi (teruji di CapCut Desktop Windows 9.8.0).
  Setelah menjalankan skrip ini, selalu buka draft di aplikasi CapCut untuk verifikasi visual.
Panduan: panduan/07-produksi-konten.md §4 (struktur folder bernomor)."""
import argparse, copy, json, os, shutil, time, uuid
from pathlib import Path

DEFAULT_ROOT = Path(os.environ.get("LOCALAPPDATA", "")) / "CapCut" / "User Data" / "Projects" / "com.lveditor.draft"


def hex_to_rgb01(h):
    h = h.lstrip("#")
    if len(h) != 6:
        return [1.0, 1.0, 1.0]
    return [round(int(h[i:i + 2], 16) / 255.0, 4) for i in (0, 2, 4)]


def cari_templat(root, pilihan=None):
    if pilihan:
        p = Path(pilihan)
        if (p / "draft_content.json").exists():
            return p
        raise SystemExit(f"Templat tidak valid (tidak ada draft_content.json): {p}")
    kandidat = [d for d in sorted(root.iterdir()) if d.is_dir() and (d / "draft_content.json").exists() and (d / "Timelines" / "project.json").exists()]
    if not kandidat:
        raise SystemExit(f"Tidak ada draft CapCut lokal untuk dijadikan templat di: {root}")
    # Utamakan draft yang punya video minimal 1 dan kecil strukturnya
    for d in reversed(kandidat):
        try:
            dc = json.loads((d / "draft_content.json").read_text(encoding="utf-8"))
            if dc.get("materials", {}).get("videos"):
                return d
        except Exception:
            continue
    return kandidat[-1]


def cari_contoh_teks(root):
    for d in sorted(root.iterdir()):
        p = d / "draft_content.json"
        if not p.exists():
            continue
        try:
            dc = json.loads(p.read_text(encoding="utf-8"))
            ts = dc.get("materials", {}).get("texts", [])
            tr = next((t for t in dc.get("tracks", []) if t.get("type") == "text" and t.get("segments")), None)
            if ts and tr:
                return copy.deepcopy(ts[0]), copy.deepcopy(tr)
        except Exception:
            continue
    return None, None


def cari_contoh_audio(root):
    for d in sorted(root.iterdir()):
        p = d / "draft_content.json"
        if not p.exists():
            continue
        try:
            dc = json.loads(p.read_text(encoding="utf-8"))
            au = dc.get("materials", {}).get("audios", [])
            tr = next((t for t in dc.get("tracks", []) if t.get("type") == "audio" and t.get("segments")), None)
            if au and tr:
                return copy.deepcopy(au[0]), copy.deepcopy(tr)
        except Exception:
            continue
    return None, None


def resolve_media(ep, raw):
    p = Path(raw)
    if not p.is_absolute():
        p = ep / raw
    p = p.resolve()
    if not p.exists():
        raise SystemExit(f"Media tidak ditemukan: {p}")
    return p


def us(detik):
    return int(round(float(detik) * 1_000_000))


def main():
    ap = argparse.ArgumentParser(description="Buat draft CapCut hibrida baru dari paket capcut/ episode.")
    ap.add_argument("ep", help="Folder episode")
    ap.add_argument("--nama", help="Nama folder draft baru di CapCut (default: <slug>-capcut)")
    ap.add_argument("--manifes", default="08-capcut/teks.json", help="Path manifes relatif terhadap folder episode")
    ap.add_argument("--templat", help="Folder draft CapCut lokal yang dipakai sebagai templat struktur")
    ap.add_argument("--root", default=str(DEFAULT_ROOT), help="Folder com.lveditor.draft CapCut")
    args = ap.parse_args()

    ep = Path(args.ep).resolve()
    cfg = json.loads((ep / "episode.json").read_text(encoding="utf-8")) if (ep / "episode.json").exists() else {}
    manifes_path = ep / args.manifes
    if not manifes_path.exists():
        raise SystemExit(f"Manifes tidak ditemukan: {manifes_path}")
    man = json.loads(manifes_path.read_text(encoding="utf-8"))

    root = Path(args.root)
    if not root.exists():
        raise SystemExit(f"Folder draft CapCut tidak ditemukan: {root}")
    nama = args.nama or (cfg.get("slug", ep.name.lower().replace(" ", "-")) + "-capcut")
    dest = root / nama
    if dest.exists():
        raise SystemExit(f"Draft sudah ada, tidak ditimpa demi keamanan: {dest}")

    tpl = cari_templat(root, args.templat)
    tpl_content = json.loads((tpl / "draft_content.json").read_text(encoding="utf-8"))
    tpl_project = json.loads((tpl / "Timelines" / "project.json").read_text(encoding="utf-8"))
    tpl_meta = json.loads((tpl / "draft_meta_info.json").read_text(encoding="utf-8"))
    base_video_mat = copy.deepcopy(tpl_content["materials"]["videos"][0])
    base_video_track = copy.deepcopy(next(t for t in tpl_content["tracks"] if t.get("type") == "video" and t.get("segments")))
    base_video_seg = copy.deepcopy(base_video_track["segments"][0])

    sample_text_mat, sample_text_track = cari_contoh_teks(root)
    sample_audio_mat, sample_audio_track = cari_contoh_audio(root)

    old_tl = tpl_content["id"]
    new_tl = str(uuid.uuid4()).upper()
    new_proj = str(uuid.uuid4()).upper()
    new_meta = str(uuid.uuid4()).upper()
    now = int(time.time() * 1_000_000)

    shutil.copytree(tpl, dest)
    # Ganti UUID timeline dan nama folder di sidecar
    ganti = {old_tl: new_tl, tpl_project["id"]: new_proj, tpl_meta["draft_id"]: new_meta, tpl.name: nama}
    for p in dest.rglob("*"):
        if p.is_file() and p.suffix.lower() in {".json", ".tmp", ".extra", ".bak"}:
            try:
                s = p.read_text(encoding="utf-8")
                for a, b in ganti.items():
                    s = s.replace(a, b)
                p.write_text(s, encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                pass
    old_tl_dir = dest / "Timelines" / old_tl
    if old_tl_dir.exists():
        old_tl_dir.rename(dest / "Timelines" / new_tl)

    w = int(man.get("width", 1920))
    h = int(man.get("height", 1080))
    fps = float(man.get("fps", 30.0))

    dc = copy.deepcopy(tpl_content)
    dc["id"] = new_tl
    dc["fps"] = fps
    dc["canvas_config"] = {"ratio": "16:9" if w >= h else "9:16", "width": w, "height": h, "background": None}
    dc["tracks"] = []
    for k in ("videos", "audios", "texts"):
        dc.setdefault("materials", {})[k] = []

    max_end = 0

    # 1. Video dasar
    v_track = copy.deepcopy(base_video_track)
    v_track["id"] = str(uuid.uuid4()).upper()
    v_track["segments"] = []
    for item in man.get("video", []):
        mp = resolve_media(ep, item["path"])
        dur = us(item["duration"])
        st = us(item.get("start", 0.0))
        max_end = max(max_end, st + dur)
        mat = copy.deepcopy(base_video_mat)
        mid = str(uuid.uuid4()).upper()
        mat.update({
            "id": mid, "type": "video", "path": mp.as_posix(), "material_name": mp.name,
            "width": int(item.get("width", w)), "height": int(item.get("height", h)),
            "duration": dur, "has_audio": bool(item.get("has_audio", False)),
        })
        dc["materials"]["videos"].append(mat)
        seg = copy.deepcopy(base_video_seg)
        seg.update({
            "id": str(uuid.uuid4()).upper(), "material_id": mid, "extra_material_refs": [],
            "source_timerange": {"start": 0, "duration": dur},
            "target_timerange": {"start": st, "duration": dur},
            "volume": 1.0 if item.get("has_audio", False) else 0.0,
        })
        v_track["segments"].append(seg)
    if v_track["segments"]:
        dc["tracks"].append(v_track)

    # 2. Overlay PNG transparan (ditempatkan di track video di atas video dasar)
    if man.get("overlays"):
        ov_track = copy.deepcopy(base_video_track)
        ov_track["id"] = str(uuid.uuid4()).upper()
        ov_track["segments"] = []
        for idx, item in enumerate(man["overlays"], start=1):
            mp = resolve_media(ep, item["path"])
            dur = us(item["duration"])
            st = us(item.get("start", 0.0))
            max_end = max(max_end, st + dur)
            mat = copy.deepcopy(base_video_mat)
            mid = str(uuid.uuid4()).upper()
            mat.update({
                "id": mid, "type": "photo", "path": mp.as_posix(), "material_name": mp.name,
                "width": int(item.get("width", w)), "height": int(item.get("height", h)),
                "duration": dur, "has_audio": False,
            })
            dc["materials"]["videos"].append(mat)
            seg = copy.deepcopy(base_video_seg)
            sc = float(item.get("scale", 1.0))
            seg.update({
                "id": str(uuid.uuid4()).upper(), "material_id": mid, "extra_material_refs": [],
                "source_timerange": {"start": 0, "duration": dur},
                "target_timerange": {"start": st, "duration": dur},
                "render_index": idx, "track_render_index": 1, "volume": 0.0,
            })
            seg["clip"]["scale"] = {"x": sc, "y": sc}
            seg["clip"]["transform"] = {"x": float(item.get("x", 0.0)), "y": float(item.get("y", 0.0))}
            ov_track["segments"].append(seg)
        dc["tracks"].append(ov_track)

    # 3. Audio terpisah (VO & SFX)
    if man.get("audio"):
        if not (sample_audio_mat and sample_audio_track):
            print("! Peringatan: tidak ada contoh track audio di draft lokal; track audio dilewati (impor manual dari capcut/audio/).")
        else:
            for item in man["audio"]:
                mp = resolve_media(ep, item["path"])
                dur = us(item["duration"])
                st = us(item.get("start", 0.0))
                max_end = max(max_end, st + dur)
                mat = copy.deepcopy(sample_audio_mat)
                mid = str(uuid.uuid4()).upper()
                mat.update({"id": mid, "path": mp.as_posix(), "name": item.get("name", mp.name), "duration": dur})
                dc["materials"]["audios"].append(mat)
                at = copy.deepcopy(sample_audio_track)
                at["id"] = str(uuid.uuid4()).upper()
                aseg = copy.deepcopy(sample_audio_track["segments"][0])
                aseg.update({
                    "id": str(uuid.uuid4()).upper(), "material_id": mid, "extra_material_refs": [],
                    "source_timerange": {"start": 0, "duration": dur},
                    "target_timerange": {"start": st, "duration": dur},
                    "volume": float(item.get("volume", 1.0)),
                })
                at["segments"] = [aseg]
                dc["tracks"].append(at)

    # 4. Layer teks editable
    if man.get("texts"):
        if not (sample_text_mat and sample_text_track):
            print("! Peringatan: tidak ada contoh layer teks di draft lokal; teks dilewati.")
        else:
            t_track = copy.deepcopy(sample_text_track)
            t_track["id"] = str(uuid.uuid4()).upper()
            t_track["segments"] = []
            base_tseg = copy.deepcopy(sample_text_track["segments"][0])
            for item in man["texts"]:
                txt = str(item["text"])
                dur = us(item["duration"])
                st = us(item.get("start", 0.0))
                max_end = max(max_end, st + dur)
                warna = item.get("color", "#fffaf0")
                uk = float(item.get("size", 6.0))
                mat = copy.deepcopy(sample_text_mat)
                mid = str(uuid.uuid4()).upper()
                mat["id"] = mid
                mat["text_color"] = warna
                mat["font_size"] = uk
                mat["has_shadow"] = True
                mat["content"] = json.dumps({
                    "text": txt,
                    "styles": [{
                        "fill": {"content": {"render_type": "solid", "solid": {"color": hex_to_rgb01(warna)}}},
                        "font": {"path": mat.get("font_path", ""), "id": mat.get("font_resource_id", "")},
                        "size": uk,
                        "useLetterColor": True,
                        "range": [0, len(txt)],
                    }],
                }, ensure_ascii=False)
                dc["materials"]["texts"].append(mat)
                seg = copy.deepcopy(base_tseg)
                seg.update({
                    "id": str(uuid.uuid4()).upper(), "material_id": mid, "extra_material_refs": [],
                    "target_timerange": {"start": st, "duration": dur},
                })
                seg["clip"]["transform"] = {"x": float(item.get("x", 0.0)), "y": float(item.get("y", 0.0))}
                t_track["segments"].append(seg)
            dc["tracks"].append(t_track)

    dc["duration"] = max_end
    for p in [dest / "draft_content.json", dest / "Timelines" / new_tl / "draft_content.json"]:
        p.write_text(json.dumps(dc, ensure_ascii=False, indent=2), encoding="utf-8")

    meta_p = dest / "draft_meta_info.json"
    m = json.loads(meta_p.read_text(encoding="utf-8"))
    m.update({"draft_id": new_meta, "draft_name": nama, "draft_fold_path": dest.as_posix(),
              "tm_duration": max_end, "tm_draft_create": now, "tm_draft_modified": now})
    meta_p.write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")

    proj_p = dest / "Timelines" / "project.json"
    pr = json.loads(proj_p.read_text(encoding="utf-8"))
    pr.update({"id": new_proj, "main_timeline_id": new_tl, "create_time": now, "update_time": now})
    if pr.get("timelines"):
        pr["timelines"][0].update({"id": new_tl, "create_time": now, "update_time": now})
    proj_p.write_text(json.dumps(pr, ensure_ascii=False, indent=2), encoding="utf-8")

    print("Draft CapCut baru dibuat:", dest)
    print(f"Durasi: {max_end / 1e6:.2f} dtk · video: {len(man.get('video', []))} · overlay PNG: {len(man.get('overlays', []))} · audio: {len(man.get('audio', []))} · teks: {len(man.get('texts', []))}")
    print("Langkah wajib: buka draft di CapCut Desktop untuk verifikasi tampilan dan transparansi.")


if __name__ == "__main__":
    main()
