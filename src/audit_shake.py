"""
Audit optical-flow motion / shakiness across all 58 clips of the 6-day Kyushu vlog
using ffmpeg-skill's scenes.py --shots --json, mapping each clip to its exact
timeline position in 九州之旅_全紀錄_樣版.mp4.
"""
from __future__ import annotations

import concurrent.futures
import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(r"e:\2026andigravity2\038-剪輯影片")
STORYBOARD_PATH = PROJECT_ROOT / "src" / "storyboard_trip6d.json"
CLIPS_DIR = PROJECT_ROOT / "work" / "trip" / "clips"
SKILL_DIR = Path(r"C:\Users\Administrator\.gemini\config\skills\ffmpeg-skill\scripts")
OUT_JSON = PROJECT_ROOT / "work" / "trip" / "shake_audit.json"


def measure_clip(item: dict) -> dict:
    cmd = [
        sys.executable,
        str(SKILL_DIR / "scenes.py"),
        item["clip_path"],
        "--shots",
        "--json",
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        item["error"] = res.stderr.strip()
        item["flow_max"] = -1.0
        return item
    stdout = res.stdout.strip()
    start = stdout.find("{")
    data = json.loads(stdout[start:])
    shots = data.get("shots") or data.get("scenes") or []
    mags = []
    labels = []
    for s in shots:
        if "flow_magnitude" in s and s["flow_magnitude"] is not None:
            mags.append(float(s["flow_magnitude"]))
        if s.get("shot_type") or s.get("label") or s.get("motion"):
            labels.append(str(s.get("shot_type") or s.get("label") or s.get("motion")))
    item["shots_raw"] = shots
    item["flow_max"] = round(max(mags), 3) if mags else 0.0
    item["flow_avg"] = round(sum(mags) / len(mags), 3) if mags else 0.0
    item["labels"] = labels
    item["scene_cuts"] = len(data.get("scenes") or [])
    return item


def main() -> None:
    sb = json.loads(STORYBOARD_PATH.read_text(encoding="utf-8"))
    # Reconstruct approximate timeline timecodes (title 3.0s, 0.5s fade per day boundary)
    t = 3.0
    items = []
    for day_obj in sb["days"]:
        t -= 0.5  # overlap with previous segment
        day_key = day_obj["day"]
        for c in day_obj["clips"]:
            dur = float(c["dur"])
            items.append(
                {
                    "day": day_key,
                    "index": c["index"],
                    "note": c["note"],
                    "dur": dur,
                    "t_start": round(t, 2),
                    "t_end": round(t + dur, 2),
                    "clip_path": str(CLIPS_DIR / f"d{day_key}_{c['index']:03d}.mp4"),
                }
            )
            t += dur

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(measure_clip, items))

    OUT_JSON.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    # Print timeline + ranked shakiness
    ranked = sorted(results, key=lambda x: x["flow_max"], reverse=True)
    print("=== TOP 25 HIGHEST MOTION / SHAKINESS CLIPS ===")
    for r in ranked[:25]:
        print(
            f"{r['t_start']:6.1f}s-{r['t_end']:5.1f}s | {r['day']}-#{r['index']:03d} | "
            f"flow_max={r['flow_max']:6.2f} avg={r['flow_avg']:6.2f} cuts={r['scene_cuts']} "
            f"labels={r['labels']} | {r['note']}"
        )
    print("\n=== FIRST 8 CLIPS ON TIMELINE ===")
    for r in results[:8]:
        print(
            f"{r['t_start']:6.1f}s-{r['t_end']:5.1f}s | {r['day']}-#{r['index']:03d} | "
            f"flow_max={r['flow_max']:6.2f} avg={r['flow_avg']:6.2f} labels={r['labels']} | {r['note']}"
        )


if __name__ == "__main__":
    main()
