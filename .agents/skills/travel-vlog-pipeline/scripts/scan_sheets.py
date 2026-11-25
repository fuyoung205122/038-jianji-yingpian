"""
Reusable multi-day / single-folder travel footage scanner & visual contact sheet generator.
Uses ffmpeg-skill's probe.py and look.py exclusively (never calls raw ffmpeg/ffprobe).
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

DEFAULT_SKILL_DIR = Path(r"C:\Users\Administrator\.gemini\config\skills\ffmpeg-skill\scripts")
VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".mkv"}


def format_hms(name: str) -> str:
    m = re.search(r"_(\d{2})(\d{2})(\d{2})_", name)
    return f"{m.group(1)}:{m.group(2)}:{m.group(3)}" if m else name[:8]


def probe_durations(skill_dir: Path, files: list[Path]) -> list[float]:
    out: list[float] = []
    for i in range(0, len(files), 80):
        chunk = files[i : i + 80]
        cmd = [sys.executable, str(skill_dir / "probe.py"), *[str(f) for f in chunk], "--field", "duration"]
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        out.extend(float(line.strip()) for line in res.stdout.strip().splitlines() if line.strip())
    return out


def extract_thumb(skill_dir: Path, thumb_dir: Path, item: dict) -> dict:
    day = item["day"]
    idx = item["day_index"]
    dur = item["duration"]
    at_s = round(min(max(dur * 0.45, 1.0), max(dur - 0.8, 0.2)), 2)
    base_out = thumb_dir / f"{day}_{idx:03d}"
    existing = list(thumb_dir.glob(f"{day}_{idx:03d}*.png"))
    if existing:
        item["thumb"] = str(existing[0])
        return item
    cmd = [
        sys.executable,
        str(skill_dir / "look.py"),
        item["path"],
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
        item["error"] = (res.stderr or res.stdout).strip()[-200:]
        return item
    data = json.loads(res.stdout)
    outs = data.get("outputs") or []
    item["thumb"] = outs[0] if outs else data.get("output")
    return item


def build_sheet(sheet_dir: Path, title: str, out_name: str, items: list[dict], cols: int = 7) -> Path:
    tile_w, tile_h, label_h, pad, header_h = 260, 146, 24, 6, 40
    rows = math.ceil(len(items) / cols)
    canvas = Image.new("RGB", (cols * (tile_w + pad) + pad, header_h + rows * (tile_h + label_h + pad) + pad), (20, 20, 24))
    draw = ImageDraw.Draw(canvas)
    try:
        font_hdr = ImageFont.truetype(r"C:\Windows\Fonts\msjhbd.ttc", 20)
        font_lbl = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 13)
    except Exception:
        font_hdr = font_lbl = ImageFont.load_default()

    draw.text((pad, 8), title, fill=(245, 245, 250), font=font_hdr)
    for pos, item in enumerate(items):
        r, c = divmod(pos, cols)
        x = pad + c * (tile_w + pad)
        y = header_h + r * (tile_h + label_h + pad)
        tp = item.get("thumb")
        if tp and Path(tp).exists():
            with Image.open(tp) as im:
                canvas.paste(im.convert("RGB").resize((tile_w, tile_h), Image.Resampling.LANCZOS), (x, y))
        else:
            draw.rectangle([x, y, x + tile_w, y + tile_h], fill=(90, 20, 20))
        lbl = f"{item['day']}-#{item['day_index']:03d} {item['hms']} ({item['duration']:.0f}s)"
        draw.rectangle([x, y + tile_h, x + tile_w, y + tile_h + label_h], fill=(34, 34, 42))
        draw.text((x + 5, y + tile_h + 4), lbl, fill=(235, 235, 240), font=font_lbl)

    out_path = sheet_dir / out_name
    canvas.save(out_path, optimize=True)
    return out_path


def main() -> None:
    ap = argparse.ArgumentParser(description="Scan multi-day travel footage and build visual contact sheets.")
    ap.add_argument("--source", required=True, help="Root folder containing day subfolders or video files")
    ap.add_argument("--work", required=True, help="Working directory for thumbs, sheets, and trip_manifest.json")
    ap.add_argument("--skill-dir", default=str(DEFAULT_SKILL_DIR), help="Path to ffmpeg-skill/scripts")
    ap.add_argument("--workers", type=int, default=8, help="Parallel thumbnail workers (default 8)")
    ap.add_argument("--split-over", type=int, default=70, help="Split sheets when a day exceeds N clips")
    args = ap.parse_args()

    src_root = Path(args.source)
    work_dir = Path(args.work)
    skill_dir = Path(args.skill_dir)
    thumb_dir = work_dir / "thumbs"
    sheet_dir = work_dir / "sheets"
    thumb_dir.mkdir(parents=True, exist_ok=True)
    sheet_dir.mkdir(parents=True, exist_ok=True)

    # Discover day subfolders (skip folders without standard video files, e.g., .lrv proxy folders)
    day_groups: dict[str, list[Path]] = {}
    subdirs = sorted([d for d in src_root.iterdir() if d.is_dir()], key=lambda p: p.name)
    for d in subdirs:
        vids = sorted([f for f in d.iterdir() if f.is_file() and f.suffix.lower() in VIDEO_EXTS], key=lambda p: p.name)
        if vids:
            day_groups[d.name] = vids
    if not day_groups:
        vids = sorted([f for f in src_root.iterdir() if f.is_file() and f.suffix.lower() in VIDEO_EXTS], key=lambda p: p.name)
        if vids:
            day_groups[src_root.name] = vids
    if not day_groups:
        raise SystemExit(f"No video files ({', '.join(sorted(VIDEO_EXTS))}) found under {src_root}")

    all_items: list[dict] = []
    for day, vids in day_groups.items():
        print(f"Probing {day} ({len(vids)} clips)...", flush=True)
        durs = probe_durations(skill_dir, vids)
        for i, (p, d) in enumerate(zip(vids, durs), start=1):
            all_items.append(
                {"day": day, "day_index": i, "name": p.name, "path": str(p), "duration": round(d, 3), "hms": format_hms(p.name)}
            )

    print(f"Extracting {len(all_items)} thumbnails ({args.workers} workers)...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        processed = list(ex.map(lambda it: extract_thumb(skill_dir, thumb_dir, it), all_items))

    by_day: dict[str, list[dict]] = {}
    for it in processed:
        by_day.setdefault(it["day"], []).append(it)

    sheets: list[str] = []
    for day, items in by_day.items():
        if len(items) > args.split_over:
            mid = len(items) // 2
            sheets.append(str(build_sheet(sheet_dir, f"Day {day} Part A (#001..#{mid:03d})", f"{day}_partA.png", items[:mid])))
            sheets.append(str(build_sheet(sheet_dir, f"Day {day} Part B (#{mid+1:03d}..#{len(items):03d})", f"{day}_partB.png", items[mid:])))
        else:
            sheets.append(str(build_sheet(sheet_dir, f"Day {day} ({len(items)} clips)", f"{day}_sheet.png", items)))

    manifest_path = work_dir / "trip_manifest.json"
    manifest_path.write_text(
        json.dumps({"source": str(src_root), "days": by_day, "total_clips": len(processed), "sheets": sheets}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"DONE: {len(processed)} clips across {len(by_day)} group(s). Manifest: {manifest_path}", flush=True)
    for s in sheets:
        print(s, flush=True)


if __name__ == "__main__":
    main()
