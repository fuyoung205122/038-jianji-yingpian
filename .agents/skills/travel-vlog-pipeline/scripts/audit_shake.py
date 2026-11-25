"""
Reusable optical-flow shake auditor for storyboard clips using ffmpeg-skill's
cut.py and scenes.py --shots --json. Flags clips above the stability threshold.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import subprocess
import sys
from pathlib import Path

DEFAULT_SKILL_DIR = Path(r"C:\Users\Administrator\.gemini\config\skills\ffmpeg-skill\scripts")


def audit_one(skill_dir: Path, tmp_dir: Path, task: dict) -> dict:
    clip_path = tmp_dir / f"audit_{task['day']}_{task['index']:03d}.mp4"
    if not clip_path.exists():
        r1 = subprocess.run(
            [
                sys.executable,
                str(skill_dir / "cut.py"),
                task["src"],
                "--start",
                f"{task['start']:.3f}",
                "--duration",
                f"{task['dur']:.3f}",
                "--accurate",
                "--fast",
                "--quality",
                "26",
                "--overwrite",
                "-o",
                str(clip_path),
                "--json-brief",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if r1.returncode != 0:
            task["flow_max"] = 99.0
            task["error"] = r1.stderr[-200:]
            return task

    r2 = subprocess.run(
        [sys.executable, str(skill_dir / "scenes.py"), str(clip_path), "--shots", "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if r2.returncode != 0:
        task["flow_max"] = 99.0
        task["error"] = r2.stderr[-200:]
        return task
    st = r2.stdout.find("{")
    data = json.loads(r2.stdout[st:])
    shots = data.get("shots") or []
    mags = [float(s["flow_magnitude"]) for s in shots if s.get("flow_magnitude") is not None]
    labels = [str(s.get("shot_type") or s.get("label") or "") for s in shots]
    task["flow_max"] = round(max(mags), 3) if mags else 0.0
    task["labels"] = labels
    return task


def main() -> None:
    ap = argparse.ArgumentParser(description="Quantify optical-flow shakiness for storyboard clips.")
    ap.add_argument("--manifest", required=True, help="Path to trip_manifest.json")
    ap.add_argument("--storyboard", required=True, help="Path to storyboard JSON")
    ap.add_argument("--work", required=True, help="Working directory for audit cache and shake_audit.json")
    ap.add_argument("--skill-dir", default=str(DEFAULT_SKILL_DIR), help="Path to ffmpeg-skill/scripts")
    ap.add_argument("--threshold", type=float, default=0.85, help="Flag clips with flow_max >= threshold (default 0.85)")
    ap.add_argument("--workers", type=int, default=6, help="Parallel workers (default 6)")
    args = ap.parse_args()

    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    sb = json.loads(Path(args.storyboard).read_text(encoding="utf-8"))
    lookup = {(d, it["day_index"]): it for d, items in manifest["days"].items() for it in items}

    work_dir = Path(args.work)
    tmp_dir = work_dir / "audit_clips"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    skill_dir = Path(args.skill_dir)

    tasks = []
    for day_obj in sb["days"]:
        day = day_obj["day"]
        for c in day_obj["clips"]:
            info = lookup[(day, c["index"])]
            dur = float(c["dur"])
            src_dur = info["duration"]
            if "start_override" in c:
                start_s = float(c["start_override"])
            else:
                anchor = min(max(src_dur * 0.45, 1.0), max(src_dur - 1.0, 0.2))
                start_s = max(0.3, min(anchor - dur * 0.4, src_dur - dur - 0.2))
            tasks.append(
                {"day": day, "index": c["index"], "dur": dur, "start": start_s, "src": info["path"], "note": c.get("note", "")}
            )

    print(f"Auditing optical-flow stability for {len(tasks)} clips...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        results = list(ex.map(lambda t: audit_one(skill_dir, tmp_dir, t), tasks))

    out_json = work_dir / "shake_audit.json"
    out_json.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

    ranked = sorted(results, key=lambda x: x["flow_max"], reverse=True)
    flagged = [r for r in ranked if r["flow_max"] >= args.threshold]
    print(f"Audit complete: {len(flagged)}/{len(results)} clip(s) >= threshold {args.threshold}")
    for r in ranked[:15]:
        flag = "SHAKE!" if r["flow_max"] >= args.threshold else ("MID" if r["flow_max"] >= 0.65 else "OK")
        print(f"  [{flag:6s}] {r['day']}-#{r['index']:03d} flow={r['flow_max']:5.2f} {r.get('labels', [])} | {r['note']}")


if __name__ == "__main__":
    main()
