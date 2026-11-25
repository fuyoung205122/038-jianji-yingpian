"""
Generate visual contact sheets for Kyushu trip days 1011, 1013, 1014, 1015, 1016
using ffmpeg-skill's probe.py and look.py, and build a unified 6-day manifest
(including 1012 already scanned).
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

ROOT_DIR = Path(r"E:\adobe\poto\日本九州")
DAYS = ["1011", "1012", "1013", "1014", "1015", "1016"]
NEW_DAYS = ["1011", "1013", "1014", "1015", "1016"]

SKILL_DIR = Path(r"C:\Users\Administrator\.gemini\config\skills\ffmpeg-skill\scripts")
WORK_DIR = Path(r"e:\2026andigravity2\038-剪輯影片\work\trip")
THUMB_DIR = WORK_DIR / "thumbs"
SHEET_DIR = WORK_DIR / "sheets"
MANIFEST_PATH = WORK_DIR / "trip_manifest.json"
DAY1012_MANIFEST = Path(r"e:\2026andigravity2\038-剪輯影片\work\clips_manifest.json")


def format_hms(name: str) -> str:
    m = re.search(r"_(\d{2})(\d{2})(\d{2})_", name)
    if not m:
        return "??:??:??"
    return f"{m.group(1)}:{m.group(2)}:{m.group(3)}"


def probe_durations(files: list[Path]) -> list[float]:
    # Batch in chunks of 80 to stay well within Windows command-line limits
    out: list[float] = []
    for i in range(0, len(files), 80):
        chunk = files[i : i + 80]
        cmd = [sys.executable, str(SKILL_DIR / "probe.py"), *[str(f) for f in chunk], "--field", "duration"]
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        out.extend(float(line.strip()) for line in res.stdout.strip().splitlines() if line.strip())
    return out


def extract_thumb(item: dict) -> dict:
    day = item["day"]
    idx = item["day_index"]
    src = Path(item["path"])
    dur = item["duration"]
    at_s = round(min(max(dur * 0.45, 1.0), max(dur - 0.8, 0.2)), 2)
    base_out = THUMB_DIR / f"{day}_{idx:03d}"
    existing = list(THUMB_DIR.glob(f"{day}_{idx:03d}*.png"))
    if existing:
        item["thumb"] = str(existing[0])
        return item
    cmd = [
        sys.executable,
        str(SKILL_DIR / "look.py"),
        str(src),
        "--at",
        f"{at_s}",
        "--width",
        "280",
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
    outs = data.get("outputs") or []
    if outs:
        item["thumb"] = outs[0]
    elif data.get("output"):
        item["thumb"] = data["output"]
    else:
        matches = list(THUMB_DIR.glob(f"{day}_{idx:03d}*.png"))
        item["thumb"] = str(matches[0]) if matches else None
    return item


def build_sheet(title: str, out_name: str, items: list[dict], cols: int = 7) -> Path:
    tile_w, tile_h = 260, 146
    label_h = 24
    pad = 6
    rows = math.ceil(len(items) / cols)
    header_h = 40
    canvas_w = cols * (tile_w + pad) + pad
    canvas_h = header_h + rows * (tile_h + label_h + pad) + pad

    canvas = Image.new("RGB", (canvas_w, canvas_h), (20, 20, 24))
    draw = ImageDraw.Draw(canvas)
    try:
        font_hdr = ImageFont.truetype(r"C:\Windows\Fonts\msjhbd.ttc", 20)
        font_lbl = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 13)
    except Exception:
        font_hdr = ImageFont.load_default()
        font_lbl = ImageFont.load_default()

    draw.text((pad, 8), title, fill=(245, 245, 250), font=font_hdr)

    for pos, item in enumerate(items):
        r, c = divmod(pos, cols)
        x = pad + c * (tile_w + pad)
        y = header_h + r * (tile_h + label_h + pad)
        thumb_path = item.get("thumb")
        if thumb_path and Path(thumb_path).exists():
            with Image.open(thumb_path) as im:
                im_resized = im.convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS)
                canvas.paste(im_resized, (x, y))
        else:
            draw.rectangle([x, y, x + tile_w, y + tile_h], fill=(90, 20, 20))
        lbl = f"{item['day']}-#{item['day_index']:03d} {item['hms']} ({item['duration']:.0f}s)"
        draw.rectangle([x, y + tile_h, x + tile_w, y + tile_h + label_h], fill=(34, 34, 42))
        draw.text((x + 5, y + tile_h + 4), lbl, fill=(235, 235, 240), font=font_lbl)

    out_path = SHEET_DIR / out_name
    canvas.save(out_path, optimize=True)
    return out_path


def main() -> None:
    THUMB_DIR.mkdir(parents=True, exist_ok=True)
    SHEET_DIR.mkdir(parents=True, exist_ok=True)

    # Reuse 1012 manifest
    m1012 = json.loads(DAY1012_MANIFEST.read_text(encoding="utf-8"))
    by_day: dict[str, list[dict]] = {
        "1012": [
            {
                "day": "1012",
                "day_index": c["index"],
                "name": c["name"],
                "path": c["path"],
                "duration": c["duration"],
                "hms": c["hms"],
                "thumb": c.get("thumb"),
            }
            for c in m1012["clips"]
        ]
    }

    new_items: list[dict] = []
    for day in NEW_DAYS:
        day_dir = ROOT_DIR / day
        mp4s = sorted(day_dir.glob("*.mp4"), key=lambda p: p.name)
        print(f"Probing day {day} ({len(mp4s)} clips)...", flush=True)
        durs = probe_durations(mp4s)
        day_items = [
            {
                "day": day,
                "day_index": i + 1,
                "name": p.name,
                "path": str(p),
                "duration": round(d, 3),
                "hms": format_hms(p.name),
            }
            for i, (p, d) in enumerate(zip(mp4s, durs))
        ]
        by_day[day] = day_items
        new_items.extend(day_items)

    print(f"Extracting {len(new_items)} thumbnails in parallel (10 workers)...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        processed = list(ex.map(extract_thumb, new_items))

    # Re-group updated items
    for day in NEW_DAYS:
        by_day[day] = [it for it in processed if it["day"] == day]

    sheet_paths = []
    for day in NEW_DAYS:
        items = by_day[day]
        if len(items) > 70:
            mid = len(items) // 2
            p1 = build_sheet(f"Day {day} Part A (#001..#{mid:03d})", f"{day}_partA.png", items[:mid])
            p2 = build_sheet(f"Day {day} Part B (#{mid+1:03d}..#{len(items):03d})", f"{day}_partB.png", items[mid:])
            sheet_paths.extend([str(p1), str(p2)])
        else:
            p = build_sheet(f"Day {day} ({len(items)} clips)", f"{day}_sheet.png", items)
            sheet_paths.append(str(p))

    manifest = {
        "days": {d: by_day[d] for d in DAYS},
        "total_clips": sum(len(by_day[d]) for d in DAYS),
        "new_sheets": sheet_paths,
    }
    MANIFEST_PATH.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    ok = sum(1 for it in processed if it.get("thumb"))
    print(f"DONE: {ok}/{len(processed)} new thumbs, total {manifest['total_clips']} clips", flush=True)
    for sp in sheet_paths:
        print(sp, flush=True)


if __name__ == "__main__":
    main()
