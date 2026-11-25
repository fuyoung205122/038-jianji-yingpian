"""
Recursive multi-month / multi-date footage scanner & visual contact sheet generator for D:\\素材\\2020.
Uses ffmpeg-skill's probe.py and look.py exclusively (never calls raw ffmpeg/ffprobe).
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import math
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

DEFAULT_SKILL_DIR = Path(r"C:\Users\Administrator\.gemini\config\skills\ffmpeg-skill\scripts")
VIDEO_EXTS = {".mp4", ".mov", ".m4v", ".mkv"}


def probe_batch(skill_dir: Path, files: list[Path]) -> list[dict]:
    out: list[dict] = []
    for i in range(0, len(files), 50):
        chunk = files[i : i + 50]
        cmd = [sys.executable, str(skill_dir / "probe.py"), *[str(f) for f in chunk], "--json"]
        res = subprocess.run(cmd, capture_output=True, text=True, check=True, encoding="utf-8", errors="replace")
        data = json.loads(res.stdout)
        if isinstance(data, dict) and "files" in data:
            items = data["files"]
        elif isinstance(data, list):
            items = data
        else:
            items = [data]
        for f, it in zip(chunk, items):
            v = it.get("video") or {}
            a = it.get("audio") or {}
            w = int(v.get("width") or 0)
            h = int(v.get("height") or 0)
            rot = int(v.get("rotation") or 0)
            if abs(rot) in (90, 270):
                disp_w, disp_h = h, w
            else:
                disp_w, disp_h = w, h
            out.append(
                {
                    "path": str(f),
                    "name": f.name,
                    "duration": round(float(it.get("duration") or 0.0), 3),
                    "width": disp_w,
                    "height": disp_h,
                    "fps": round(float(v.get("fps") or 0.0), 2),
                    "rotation": rot,
                    "codec": v.get("codec") or "",
                    "color_range": v.get("color_range") or "",
                    "has_audio": bool(a.get("codec")),
                }
            )
    return out


def extract_thumb(skill_dir: Path, thumb_dir: Path, item: dict) -> dict:
    day = item["day"]
    idx = item["day_index"]
    dur = item["duration"]
    at_s = round(min(max(dur * 0.45, 0.8), max(dur - 0.5, 0.1)), 2)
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
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        item["thumb"] = None
        item["error"] = (res.stderr or res.stdout).strip()[-200:]
        return item
    st = res.stdout.find("{")
    data = json.loads(res.stdout[st:]) if st != -1 else {}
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
        font_lbl = ImageFont.truetype(r"C:\Windows\Fonts\consolab.ttf", 12)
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
                im_rgb = im.convert("RGB")
                im_rgb.thumbnail((tile_w, tile_h), Image.Resampling.LANCZOS)
                bg = Image.new("RGB", (tile_w, tile_h), (12, 12, 16))
                ox = (tile_w - im_rgb.width) // 2
                oy = (tile_h - im_rgb.height) // 2
                bg.paste(im_rgb, (ox, oy))
                canvas.paste(bg, (x, y))
        else:
            draw.rectangle([x, y, x + tile_w, y + tile_h], fill=(90, 20, 20))
        orient = "V" if item["height"] > item["width"] else "H"
        fps_tag = f"{int(round(item['fps']))}p"
        aud_tag = "" if item["has_audio"] else "M"
        lbl = f"{item['day']}-#{item['day_index']:03d} ({item['duration']:.0f}s) {orient}/{fps_tag}{aud_tag}"
        fill_bg = (52, 34, 34) if orient == "V" else (34, 34, 42)
        draw.rectangle([x, y + tile_h, x + tile_w, y + tile_h + label_h], fill=fill_bg)
        draw.text((x + 4, y + tile_h + 5), lbl, fill=(235, 235, 240), font=font_lbl)

    out_path = sheet_dir / out_name
    canvas.save(out_path, optimize=True)
    return out_path


def main() -> None:
    ap = argparse.ArgumentParser(description="Recursively scan 2020 lifestyle footage and build compact contact sheets.")
    ap.add_argument("--source", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--skill-dir", default=str(DEFAULT_SKILL_DIR))
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--max-per-sheet", type=int, default=63)
    args = ap.parse_args()

    src_root = Path(args.source)
    work_dir = Path(args.work)
    skill_dir = Path(args.skill_dir)
    thumb_dir = work_dir / "thumbs"
    sheet_dir = work_dir / "sheets"
    thumb_dir.mkdir(parents=True, exist_ok=True)
    sheet_dir.mkdir(parents=True, exist_ok=True)

    # Discover leaf folders containing video files
    day_groups: dict[str, list[Path]] = {}
    all_vids = sorted(
        [p for p in src_root.rglob("*") if p.is_file() and p.suffix.lower() in VIDEO_EXTS],
        key=lambda p: (str(p.parent), p.name),
    )
    for p in all_vids:
        rel_dir = p.parent.relative_to(src_root)
        # e.g., 01\0119 -> 0119, 07 -> 0700
        parts = rel_dir.parts
        if len(parts) >= 2:
            key = parts[-1]
        elif len(parts) == 1:
            key = f"{parts[0]}00"
        else:
            key = src_root.name
        day_groups.setdefault(key, []).append(p)

    all_items: list[dict] = []
    for day in sorted(day_groups.keys()):
        vids = sorted(day_groups[day], key=lambda p: p.name)
        print(f"Probing {day} ({len(vids)} clips)...", flush=True)
        metas = probe_batch(skill_dir, vids)
        for i, m in enumerate(metas, start=1):
            m["day"] = day
            m["day_index"] = i
            all_items.append(m)

    print(f"Extracting {len(all_items)} thumbnails ({args.workers} workers)...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        processed = list(ex.map(lambda it: extract_thumb(skill_dir, thumb_dir, it), all_items))

    by_day: dict[str, list[dict]] = {}
    for it in processed:
        by_day.setdefault(it["day"], []).append(it)

    # Pack into compact chronological sheets (max_per_sheet tiles per sheet)
    sheets: list[str] = []
    sheet_idx = 1
    buf: list[dict] = []
    buf_days: list[str] = []

    def flush_buf() -> None:
        nonlocal sheet_idx, buf, buf_days
        if not buf:
            return
        span = f"{buf_days[0]}..{buf_days[-1]}" if len(buf_days) > 1 else buf_days[0]
        title = f"2020 Sheet {sheet_idx:02d} | {span} ({len(buf)} clips)"
        out_name = f"sheet_{sheet_idx:02d}_{span.replace('..', '_')}.png"
        sheets.append(str(build_sheet(sheet_dir, title, out_name, buf)))
        sheet_idx += 1
        buf = []
        buf_days = []

    for day in sorted(by_day.keys()):
        items = by_day[day]
        if len(items) > args.max_per_sheet:
            flush_buf()
            chunks = math.ceil(len(items) / args.max_per_sheet)
            chunk_sz = math.ceil(len(items) / chunks)
            for ci in range(chunks):
                sub = items[ci * chunk_sz : (ci + 1) * chunk_sz]
                part_lbl = chr(ord("A") + ci)
                title = f"2020 Sheet {sheet_idx:02d} | {day} Part {part_lbl} (#{sub[0]['day_index']:03d}..#{sub[-1]['day_index']:03d})"
                out_name = f"sheet_{sheet_idx:02d}_{day}_{part_lbl}.png"
                sheets.append(str(build_sheet(sheet_dir, title, out_name, sub)))
                sheet_idx += 1
        else:
            if buf and len(buf) + len(items) > args.max_per_sheet:
                flush_buf()
            buf.extend(items)
            buf_days.append(day)
    flush_buf()

    manifest_path = work_dir / "trip_manifest.json"
    manifest_path.write_text(
        json.dumps({"source": str(src_root), "days": by_day, "total_clips": len(processed), "sheets": sheets}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"DONE: {len(processed)} clips across {len(by_day)} date folder(s) into {len(sheets)} sheets.", flush=True)
    for s in sheets:
        print(s, flush=True)


if __name__ == "__main__":
    main()
