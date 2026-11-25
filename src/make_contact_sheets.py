"""
Generate 5-act visual contact sheets for all clips in E:\\adobe\\poto\\日本九州\\1012
using ffmpeg-skill's probe.py and look.py (no raw ffmpeg/ffprobe calls).
"""
from __future__ import annotations

import concurrent.futures
import json
import math
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

SOURCE_DIR = Path(r"E:\adobe\poto\日本九州\1012")
SKILL_DIR = Path(r"C:\Users\Administrator\.gemini\config\skills\ffmpeg-skill\scripts")
WORK_DIR = Path(r"e:\2026andigravity2\038-剪輯影片\work")
THUMB_DIR = WORK_DIR / "thumbs"
SHEET_DIR = WORK_DIR / "sheets"
MANIFEST_PATH = WORK_DIR / "clips_manifest.json"


def parse_timestamp_seconds(name: str) -> int:
    m = re.search(r"_(\d{2})(\d{2})(\d{2})_", name)
    if not m:
        return 0
    h, mi, s = int(m.group(1)), int(m.group(2)), int(m.group(3))
    return h * 3600 + mi * 60 + s


def format_hms(name: str) -> str:
    m = re.search(r"_(\d{2})(\d{2})(\d{2})_", name)
    if not m:
        return "??:??:??"
    return f"{m.group(1)}:{m.group(2)}:{m.group(3)}"


def probe_durations(files: list[Path]) -> list[float]:
    cmd = [sys.executable, str(SKILL_DIR / "probe.py"), *[str(f) for f in files], "--field", "duration"]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return [float(line.strip()) for line in res.stdout.strip().splitlines() if line.strip()]


def extract_thumb(item: dict) -> dict:
    idx = item["index"]
    src = Path(item["path"])
    dur = item["duration"]
    at_s = round(min(max(dur * 0.45, 1.5), dur - 1.0), 2)
    base_out = THUMB_DIR / f"clip_{idx:03d}"
    cmd = [
        sys.executable,
        str(SKILL_DIR / "look.py"),
        str(src),
        "--at",
        f"{at_s}",
        "--width",
        "320",
        "--no-timecode",
        "-o",
        str(base_out),
        "--overwrite",
        "--json",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        item["thumb"] = None
        item["error"] = res.stderr.strip() or res.stdout.strip()
        return item
    data = json.loads(res.stdout)
    frames = data.get("frames") or []
    if frames and isinstance(frames[0], dict) and frames[0].get("path"):
        item["thumb"] = frames[0]["path"]
    elif frames and isinstance(frames[0], str):
        item["thumb"] = frames[0]
    elif data.get("output"):
        item["thumb"] = data["output"]
    else:
        # fallback glob
        matches = list(THUMB_DIR.glob(f"clip_{idx:03d}*.png"))
        item["thumb"] = str(matches[0]) if matches else None
    return item


def cluster_acts(items: list[dict], gap_seconds: int = 1800) -> list[list[dict]]:
    acts: list[list[dict]] = []
    for item in items:
        if not acts:
            acts.append([item])
        else:
            prev_t = acts[-1][-1]["ts_sec"]
            if item["ts_sec"] - prev_t >= gap_seconds:
                acts.append([item])
            else:
                acts[-1].append(item)
    return acts


def build_sheet(act_num: int, act_items: list[dict], cols: int = 6) -> Path:
    tile_w, tile_h = 320, 180
    label_h = 26
    pad = 8
    rows = math.ceil(len(act_items) / cols)
    header_h = 44
    canvas_w = cols * (tile_w + pad) + pad
    canvas_h = header_h + rows * (tile_h + label_h + pad) + pad

    canvas = Image.new("RGB", (canvas_w, canvas_h), (20, 20, 24))
    draw = ImageDraw.Draw(canvas)
    try:
        font_hdr = ImageFont.truetype(r"C:\Windows\Fonts\msjhbd.ttc", 22)
        font_lbl = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 14)
    except Exception:
        font_hdr = ImageFont.load_default()
        font_lbl = ImageFont.load_default()

    t_start = act_items[0]["hms"]
    t_end = act_items[-1]["hms"]
    title = f"Act {act_num} | {t_start} - {t_end} | {len(act_items)} clips (#{act_items[0]['index']:03d}..#{act_items[-1]['index']:03d})"
    draw.text((pad, 10), title, fill=(240, 240, 245), font=font_hdr)

    for pos, item in enumerate(act_items):
        r, c = divmod(pos, cols)
        x = pad + c * (tile_w + pad)
        y = header_h + r * (tile_h + label_h + pad)
        thumb_path = item.get("thumb")
        if thumb_path and Path(thumb_path).exists():
            with Image.open(thumb_path) as im:
                im_resized = im.convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
                canvas.paste(im_resized, (x, y))
        else:
            draw.rectangle([x, y, x + tile_w, y + tile_h], fill=(80, 20, 20))
        lbl = f"#{item['index']:03d}  {item['hms']}  ({item['duration']:.1f}s)"
        draw.rectangle([x, y + tile_h, x + tile_w, y + tile_h + label_h], fill=(34, 34, 42))
        draw.text((x + 6, y + tile_h + 5), lbl, fill=(235, 235, 240), font=font_lbl)

    out_path = SHEET_DIR / f"act{act_num}_sheet.png"
    canvas.save(out_path, optimize=True)
    return out_path


def main() -> None:
    THUMB_DIR.mkdir(parents=True, exist_ok=True)
    SHEET_DIR.mkdir(parents=True, exist_ok=True)

    mp4s = sorted(SOURCE_DIR.glob("*.mp4"), key=lambda p: p.name)
    durations = probe_durations(mp4s)
    items = [
        {
            "index": i + 1,
            "name": p.name,
            "path": str(p),
            "duration": round(d, 3),
            "ts_sec": parse_timestamp_seconds(p.name),
            "hms": format_hms(p.name),
        }
        for i, (p, d) in enumerate(zip(mp4s, durations))
    ]

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        items = list(ex.map(extract_thumb, items))

    acts = cluster_acts(items)
    sheet_paths = []
    for act_num, act_items in enumerate(acts, start=1):
        for it in act_items:
            it["act"] = act_num
        sp = build_sheet(act_num, act_items)
        sheet_paths.append(str(sp))

    MANIFEST_PATH.write_text(json.dumps({"acts": len(acts), "sheets": sheet_paths, "clips": items}, ensure_ascii=False, indent=2), encoding="utf-8")
    ok_count = sum(1 for it in items if it.get("thumb"))
    print(f"DONE: {ok_count}/{len(items)} thumbs, {len(acts)} acts")
    for sp in sheet_paths:
        print(sp)


if __name__ == "__main__":
    main()
