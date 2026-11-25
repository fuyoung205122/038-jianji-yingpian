"""
Build Kyushu 6-Day Trip Vlog V2 (Stabilized & Shake-Eliminated Edition)
using ffmpeg-skill exclusively, including optional vidstab stabilization
on selected clips and full YouTube compliance + contact sheet verification.
"""
from __future__ import annotations

import concurrent.futures
import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(r"e:\2026andigravity2\038-剪輯影片")
WORK_DIR = PROJECT_ROOT / "work" / "trip_v2"
CLIPS_DIR = WORK_DIR / "clips"
DAYS_DIR = WORK_DIR / "days"
MANIFEST_PATH = PROJECT_ROOT / "work" / "trip" / "trip_manifest.json"
STORYBOARD_PATH = PROJECT_ROOT / "src" / "storyboard_trip6d_v2.json"
SKILL_DIR = Path(r"C:\Users\Administrator\.gemini\config\skills\ffmpeg-skill\scripts")
REPORT_JSON_PATH = WORK_DIR / "trip_v2_build_report.json"


def run_skill(script: str, args: list[str], label: str) -> dict:
    cmd = [sys.executable, str(SKILL_DIR / script), *args]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(
            f"[{label}] {script} failed (exit {res.returncode})\n"
            f"CMD: {' '.join(cmd)}\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
        )
    stdout = res.stdout.strip()
    start = stdout.find("{")
    if start == -1:
        return {"raw_stdout": stdout}
    return json.loads(stdout[start:])


def process_one_clip(task: dict) -> dict:
    day = task["day"]
    idx = task["index"]
    raw_out = CLIPS_DIR / f"d{day}_{idx:03d}_raw.mp4"
    final_out = CLIPS_DIR / f"d{day}_{idx:03d}.mp4"
    target = raw_out if task.get("stabilize") else final_out

    res_cut = run_skill(
        "cut.py",
        [
            task["src"],
            "--start",
            f"{task['start']:.3f}",
            "--duration",
            f"{task['dur']:.3f}",
            "--accurate",
            "--fast",
            "--quality",
            "22",
            "--overwrite",
            "-o",
            str(target),
            "--json-brief",
        ],
        label=f"cut {day}-#{idx:03d}",
    )

    stabilized = False
    if task.get("stabilize"):
        res_stab = run_skill(
            "stabilize.py",
            [
                str(raw_out),
                "--shakiness",
                "6",
                "--smoothing",
                "15",
                "--zoom",
                "4",
                "--fast",
                "--quality",
                "22",
                "--overwrite",
                "-o",
                str(final_out),
                "--json-brief",
            ],
            label=f"stabilize {day}-#{idx:03d}",
        )
        stabilized = bool(res_stab.get("verified"))

    return {
        "day": day,
        "index": idx,
        "output": str(final_out),
        "verified": res_cut.get("verified"),
        "stabilized": stabilized,
    }


def main() -> None:
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    DAYS_DIR.mkdir(parents=True, exist_ok=True)

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    sb = json.loads(STORYBOARD_PATH.read_text(encoding="utf-8"))
    clip_lookup = {(d, it["day_index"]): it for d, items in manifest["days"].items() for it in items}

    # Verify sum of clip durations before running
    total_net = sum(float(c["dur"]) for d in sb["days"] for c in d["clips"])
    print(f"Planned net clip duration: {total_net:.2f}s (target ~176.32s)", flush=True)

    spec = sb["video_spec"]
    width, height, fps = str(spec["width"]), str(spec["height"]), str(spec["fps"])
    fit_mode, crf = spec["fit"], str(spec.get("crf", 24))
    fast_flag = ["--fast"] if spec.get("fast", True) else []
    title_card = Path(sb["title_card"]["reuse_path"])

    report: dict = {"project": sb["project"], "steps": {}}

    # 1. Cut (and optionally vidstab-stabilize) all clips in parallel
    tasks = []
    for day_obj in sb["days"]:
        day_key = day_obj["day"]
        for c in day_obj["clips"]:
            info = clip_lookup[(day_key, c["index"])]
            src_dur = info["duration"]
            want_dur = float(c["dur"])
            anchor = min(max(src_dur * 0.45, 1.0), max(src_dur - 0.8, 0.2))
            start_s = max(0.3, min(anchor - want_dur * 0.4, src_dur - want_dur - 0.2))
            tasks.append(
                {
                    "day": day_key,
                    "index": c["index"],
                    "src": info["path"],
                    "start": start_s,
                    "dur": want_dur,
                    "stabilize": bool(c.get("stabilize", False)),
                }
            )

    print(f"[1/5] Processing {len(tasks)} shake-verified clips (6 workers)...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        cut_results = list(ex.map(process_one_clip, tasks))
    report["steps"]["cuts"] = {
        "count": len(cut_results),
        "all_verified": all(r["verified"] for r in cut_results),
        "stabilized_count": sum(1 for r in cut_results if r["stabilized"]),
    }
    print(f"   Done: {report['steps']['cuts']}", flush=True)

    # 2. Join each day (hard cuts, 1920x1080@25fps crop)
    day_files: list[Path] = []
    day_reports = []
    print("[2/5] Joining 6 days...", flush=True)
    for day_obj in sb["days"]:
        day_key = day_obj["day"]
        inputs = [str(CLIPS_DIR / f"d{day_key}_{c['index']:03d}.mp4") for c in day_obj["clips"]]
        day_out = DAYS_DIR / f"day_{day_key}.mp4"
        res_day = run_skill(
            "join.py",
            [
                *inputs,
                "--transition",
                "none",
                "--width",
                width,
                "--height",
                height,
                "--fps",
                fps,
                "--fit",
                fit_mode,
                "--on-silent",
                "warn",
                "--quality",
                "22",
                *fast_flag,
                "--overwrite",
                "-o",
                str(day_out),
                "--json-brief",
            ],
            label=f"join day {day_key}",
        )
        day_files.append(day_out)
        day_reports.append({"day": day_key, "summary": res_day.get("summary"), "verified": res_day.get("verified")})
        print(f"   Day {day_key}: {res_day.get('summary')}", flush=True)
    report["steps"]["days"] = day_reports

    # 3. Join title card + 6 days (0.5s fade transitions)
    master_raw = WORK_DIR / "trip_v2_raw.mp4"
    tr = sb["day_transition"]
    print("[3/5] Joining title card + 6 days with 0.5s fade...", flush=True)
    res_join = run_skill(
        "join.py",
        [
            str(title_card),
            *[str(p) for p in day_files],
            "--transition",
            tr["type"],
            "--duration",
            str(tr["duration"]),
            "--width",
            width,
            "--height",
            height,
            "--fps",
            fps,
            "--fit",
            fit_mode,
            "--on-silent",
            "warn",
            "--quality",
            "22",
            *fast_flag,
            "--overwrite",
            "-o",
            str(master_raw),
            "--json-brief",
        ],
        label="join master v2",
    )
    report["steps"]["join_master"] = res_join
    print(f"   Master V2: {res_join.get('summary')}", flush=True)

    # 4. Audio mix + 2-pass EBU R128 -14 LUFS
    mixed_path = WORK_DIR / "trip_v2_mixed.mp4"
    loud_path = WORK_DIR / "trip_v2_loudnorm.mp4"
    print("[4/5] Audio mixing + 2-pass loudnorm -14 LUFS...", flush=True)
    report["steps"]["audio"] = run_skill(
        "audio.py",
        [
            str(master_raw),
            "--gain",
            "-20",
            "--music",
            sb["music_path"],
            "--music-volume",
            "-2",
            "--fade-in",
            "0.5",
            "--fade-out",
            "2.5",
            "--stereo",
            "--overwrite",
            "-o",
            str(mixed_path),
            "--json-brief",
        ],
        label="audio v2",
    )
    res_loud = run_skill(
        "loudness.py",
        [
            str(mixed_path),
            "-I",
            "-14",
            "--tp",
            "-1",
            "--overwrite",
            "-o",
            str(loud_path),
            "--json-brief",
        ],
        label="loudness v2",
    )
    report["steps"]["loudness"] = res_loud
    print(f"   Loudnorm V2: {res_loud.get('summary')}", flush=True)

    # 5. Export YouTube sample + preview + check
    out_video = Path(sb["work_output_video"])
    out_preview = Path(sb["work_output_preview"])
    print("[5/5] Exporting V2 YouTube sample + preview + check...", flush=True)
    res_export = run_skill(
        "export.py",
        [
            str(loud_path),
            "--preset",
            "youtube",
            "--fit",
            fit_mode,
            "--crf",
            crf,
            "--no-normalize",
            *fast_flag,
            "--overwrite",
            "-o",
            str(out_video),
            "--json-brief",
        ],
        label="export v2",
    )
    report["steps"]["export"] = res_export

    report["steps"]["look"] = run_skill(
        "look.py",
        [
            str(out_video),
            "--tiles",
            "4x3",
            "--width",
            "1600",
            "-o",
            str(out_preview),
            "--overwrite",
            "--json-brief",
        ],
        label="look v2",
    )

    ident = res_export.get("output_identity") or {}
    expect_id_args = (
        ["--expect-identity", f"{ident['size']}:{ident['mtime_ns']}"]
        if ident.get("size") and ident.get("mtime_ns")
        else []
    )
    chk = subprocess.run(
        [
            sys.executable,
            str(SKILL_DIR / "check.py"),
            str(out_video),
            "--platform",
            "youtube",
            *expect_id_args,
            "--content",
            "--json",
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    chk_start = chk.stdout.find("{")
    res_check = json.loads(chk.stdout[chk_start:]) if chk_start != -1 else {"raw": chk.stdout}
    report["steps"]["check"] = {
        "exit_code": chk.returncode,
        "ok": res_check.get("ok"),
        "failed": res_check.get("failed"),
        "warnings": res_check.get("warnings"),
        "checks": res_check.get("checks"),
    }

    REPORT_JSON_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"ALL DONE V2! ok={res_check.get('ok')} failed={res_check.get('failed')} warnings={res_check.get('warnings')}", flush=True)


if __name__ == "__main__":
    main()
