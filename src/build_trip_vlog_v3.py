"""
Build Kyushu 6-Day Trip Vlog V3 Master Edition (P0-P4 All-In):
  - P0: Surgical crop on 1012-#029 (wind-chime tunnel) to eliminate phone-screen intrusion
  - P1: 3.6s Cold Open Hook (3 iconic 1.2s hero flashes) -> 0.5s fade -> 3s title card
  - P2: 6 native 0.5x smooth slow-motion heroes (50fps -> 25fps), 2 vidstab stabilized clips,
        subtle cloudy-day primary color matching (Day 4 & Day 6), CRF 18 medium-preset master export
  - P3: 10 minimalist translucent corner location tags + matching Traditional Chinese .srt file
  - P4: Balanced BGM + subtle ambience + 2-pass EBU R128 -14 LUFS + full YouTube QC + Look sheets
All video/audio operations run exclusively through ffmpeg-skill scripts.
"""
from __future__ import annotations

import concurrent.futures
import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(r"e:\2026andigravity2\038-剪輯影片")
WORK_DIR = PROJECT_ROOT / "work" / "trip_v3"
CLIPS_DIR = WORK_DIR / "clips"
HOOK_DIR = WORK_DIR / "hook"
DAYS_DIR = WORK_DIR / "days"
MANIFEST_PATH = PROJECT_ROOT / "work" / "trip" / "trip_manifest.json"
STORYBOARD_PATH = PROJECT_ROOT / "src" / "storyboard_trip6d_v3.json"
SKILL_DIR = Path(r"C:\Users\Administrator\.gemini\config\skills\ffmpeg-skill\scripts")
REPORT_JSON_PATH = WORK_DIR / "trip_v3_build_report.json"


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


def fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, rem = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def process_clip(task: dict) -> dict:
    tag = task["tag"]
    out_dir = Path(task["out_dir"])
    cur = out_dir / f"{tag}_s0_cut.mp4"
    want_dur = float(task["dur"])
    is_slowmo = bool(task.get("slowmo", False))
    cut_dur = round(want_dur / 2.0, 3) if is_slowmo else want_dur

    # Step 1: High-quality accurate cut (CRF 18 intermediate)
    run_skill(
        "cut.py",
        [
            task["src"],
            "--start",
            f"{task['start']:.3f}",
            "--duration",
            f"{cut_dur:.3f}",
            "--accurate",
            "--fast",
            "--quality",
            "18",
            "--overwrite",
            "-o",
            str(cur),
            "--json-brief",
        ],
        label=f"cut {tag}",
    )

    # Step 2 (optional P0 surgical crop)
    if task.get("crop"):
        cr = task["crop"]
        nxt = out_dir / f"{tag}_s1_crop.mp4"
        run_skill(
            "crop.py",
            [
                str(cur),
                "--x",
                str(cr["x"]),
                "--y",
                str(cr["y"]),
                "--width",
                str(cr["width"]),
                "--height",
                str(cr["height"]),
                "--fast",
                "--quality",
                "18",
                "--overwrite",
                "-o",
                str(nxt),
                "--json-brief",
            ],
            label=f"crop {tag}",
        )
        cur = nxt

    # Step 3 (optional P2 native 0.5x smooth slow-motion: 50fps -> 25fps)
    if is_slowmo:
        nxt = out_dir / f"{tag}_s2_slowmo.mp4"
        run_skill(
            "fit.py",
            [
                str(cur),
                "--duration",
                f"{want_dur:.3f}",
                "--method",
                "speed",
                "--fps",
                "25",
                "--fast",
                "--quality",
                "18",
                "--overwrite",
                "-o",
                str(nxt),
                "--json-brief",
            ],
            label=f"slowmo {tag}",
        )
        cur = nxt

    # Step 4 (optional vidstab stabilization)
    if task.get("stabilize"):
        nxt = out_dir / f"{tag}_s3_stab.mp4"
        run_skill(
            "stabilize.py",
            [
                str(cur),
                "--shakiness",
                "6",
                "--smoothing",
                "15",
                "--zoom",
                "4",
                "--fast",
                "--quality",
                "18",
                "--overwrite",
                "-o",
                str(nxt),
                "--json-brief",
            ],
            label=f"stab {tag}",
        )
        cur = nxt

    # Step 5: Normalize to exact 1920x1080@25fps before any location text overlay
    if task.get("location"):
        nxt_fit = out_dir / f"{tag}_s4_fit.mp4"
        run_skill(
            "fit.py",
            [
                str(cur),
                "--aspect",
                "16:9",
                "--width",
                "1920",
                "--height",
                "1080",
                "--fit",
                "crop",
                "--fps",
                "25",
                "--fast",
                "--quality",
                "18",
                "--overwrite",
                "-o",
                str(nxt_fit),
                "--json-brief",
            ],
            label=f"fit {tag}",
        )
        nxt_ov = out_dir / f"{tag}_s5_loc.mp4"
        ov_end = round(max(1.8, want_dur - 0.15), 2)
        run_skill(
            "overlay.py",
            [
                str(nxt_fit),
                "--text",
                task["location"],
                "--position",
                "top-right",
                "--margin",
                "48",
                "--font-file",
                task["font_file"],
                "--font-size",
                "36",
                "--font-color",
                "white",
                "--border",
                "0",
                "--box",
                "--box-color",
                "black@0.48",
                "--start",
                "0.15",
                "--end",
                f"{ov_end}",
                "--fade",
                "0.35",
                "--fast",
                "--quality",
                "18",
                "--overwrite",
                "-o",
                str(nxt_ov),
                "--json-brief",
            ],
            label=f"overlay {tag}",
        )
        cur = nxt_ov

    return {
        "tag": tag,
        "output": str(cur),
        "slowmo": is_slowmo,
        "cropped": bool(task.get("crop")),
        "stabilized": bool(task.get("stabilize")),
        "location": task.get("location"),
    }


def main() -> None:
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    HOOK_DIR.mkdir(parents=True, exist_ok=True)
    DAYS_DIR.mkdir(parents=True, exist_ok=True)

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    sb = json.loads(STORYBOARD_PATH.read_text(encoding="utf-8"))
    clip_lookup = {(d, it["day_index"]): it for d, items in manifest["days"].items() for it in items}

    spec = sb["video_spec"]
    width, height, fps = str(spec["width"]), str(spec["height"]), str(spec["fps"])
    fit_mode = spec["fit"]
    font_file = sb["font_file"]

    hook_sum = sum(float(h["dur"]) for h in sb["cold_open"])
    days_sum = sum(float(c["dur"]) for d in sb["days"] for c in d["clips"])
    est_total = hook_sum + float(sb["title_card"]["duration"]) + days_sum - 7 * float(sb["day_transition"]["duration"])
    print(f"V3 Planned total: hook={hook_sum:.2f}s + title=3.00s + days={days_sum:.2f}s - 3.50s = {est_total:.2f}s", flush=True)

    report: dict = {"project": sb["project"], "steps": {}}

    # 1. Build Cold Open Hook (3 x 1.2s clips -> hard-cut join)
    print("[1/7] Building 3.6s Cold Open Hook...", flush=True)
    hook_tasks = []
    for i, h in enumerate(sb["cold_open"], start=1):
        info = clip_lookup[(h["day"], h["index"])]
        src_dur = info["duration"]
        want_dur = float(h["dur"])
        if "start_override" in h:
            start_s = float(h["start_override"])
        else:
            anchor = min(max(src_dur * 0.45, 1.0), max(src_dur - 1.0, 0.2))
            start_s = max(0.3, min(anchor - want_dur * 0.4, src_dur - want_dur - 0.2))
        hook_tasks.append(
            {
                "tag": f"hook{i}_{h['day']}_{h['index']:03d}",
                "out_dir": str(HOOK_DIR),
                "src": info["path"],
                "start": start_s,
                "dur": want_dur,
                "crop": h.get("crop"),
                "font_file": font_file,
            }
        )
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        hook_res = list(ex.map(process_clip, hook_tasks))

    cold_open_mp4 = WORK_DIR / "cold_open.mp4"
    res_hook_join = run_skill(
        "join.py",
        [
            *[r["output"] for r in hook_res],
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
            "18",
            "--fast",
            "--overwrite",
            "-o",
            str(cold_open_mp4),
            "--json-brief",
        ],
        label="join cold_open",
    )
    report["steps"]["cold_open"] = res_hook_join
    print(f"   Cold open ready: {res_hook_join.get('summary')}", flush=True)

    # 2. High-quality 3s Title Card (CRF 18)
    print("[2/7] Creating 3s Title Card...", flush=True)
    tc = sb["title_card"]
    title_bg = WORK_DIR / "title_bg.mp4"
    title_card = WORK_DIR / "title_card.mp4"
    run_skill(
        "background.py",
        [
            "-o",
            str(title_bg),
            "--duration",
            str(tc["duration"]),
            "--width",
            width,
            "--height",
            height,
            "--fps",
            fps,
            "--gradient",
            tc["gradient"],
            "--angle",
            str(tc["angle"]),
            "--quality",
            "18",
            "--fast",
            "--overwrite",
            "--json-brief",
        ],
        label="title_bg",
    )
    run_skill(
        "overlay.py",
        [
            str(title_bg),
            "--text",
            tc["text"],
            "--position",
            "center",
            "--font-file",
            font_file,
            "--font-size",
            str(tc["font_size"]),
            "--font-color",
            "white",
            "--border",
            "3",
            "--border-color",
            "black",
            "--start",
            "0",
            "--end",
            str(tc["duration"]),
            "--fade",
            "0.5",
            "--quality",
            "18",
            "--fast",
            "--overwrite",
            "-o",
            str(title_card),
            "--json-brief",
        ],
        label="title_card",
    )

    # 3. Process all 55 clips across 6 days (crop / 0.5x slowmo / vidstab / location tag)
    clip_tasks = []
    for day_obj in sb["days"]:
        day_key = day_obj["day"]
        for c in day_obj["clips"]:
            info = clip_lookup[(day_key, c["index"])]
            src_dur = info["duration"]
            want_dur = float(c["dur"])
            cut_dur = want_dur / 2.0 if c.get("slowmo") else want_dur
            if "start_override" in c:
                start_s = float(c["start_override"])
            else:
                anchor = min(max(src_dur * 0.45, 1.0), max(src_dur - 1.0, 0.2))
                start_s = max(0.3, min(anchor - cut_dur * 0.4, src_dur - cut_dur - 0.2))
            clip_tasks.append(
                {
                    "tag": f"d{day_key}_{c['index']:03d}",
                    "out_dir": str(CLIPS_DIR),
                    "src": info["path"],
                    "start": start_s,
                    "dur": want_dur,
                    "crop": c.get("crop"),
                    "slowmo": bool(c.get("slowmo", False)),
                    "stabilize": bool(c.get("stabilize", False)),
                    "location": c.get("location"),
                    "font_file": font_file,
                }
            )

    print(f"[3/7] Processing {len(clip_tasks)} curated clips (crop/slowmo/stabilize/location tags, 6 workers)...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as ex:
        clip_res = list(ex.map(process_clip, clip_tasks))
    clip_out_map = {r["tag"]: r["output"] for r in clip_res}
    report["steps"]["clips"] = {
        "count": len(clip_res),
        "slowmo_count": sum(1 for r in clip_res if r["slowmo"]),
        "cropped_count": sum(1 for r in clip_res if r["cropped"]),
        "stabilized_count": sum(1 for r in clip_res if r["stabilized"]),
        "location_tag_count": sum(1 for r in clip_res if r["location"]),
    }
    print(f"   Clips done: {report['steps']['clips']}", flush=True)

    # 4. Join each day + subtle primary color matching on cloudy days (Day 4 & Day 6)
    day_files: list[Path] = []
    day_reports = []
    print("[4/7] Joining 6 days + subtle cloudy-day primary color matching...", flush=True)
    for day_obj in sb["days"]:
        day_key = day_obj["day"]
        inputs = [clip_out_map[f"d{day_key}_{c['index']:03d}"] for c in day_obj["clips"]]
        day_joined = DAYS_DIR / f"day_{day_key}_joined.mp4"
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
                "18",
                "--fast",
                "--overwrite",
                "-o",
                str(day_joined),
                "--json-brief",
            ],
            label=f"join day {day_key}",
        )
        final_day = day_joined
        if day_obj.get("color_grade"):
            cg = day_obj["color_grade"]
            day_graded = DAYS_DIR / f"day_{day_key}_graded.mp4"
            res_cg = run_skill(
                "color.py",
                [
                    str(day_joined),
                    "--correct",
                    "--exposure",
                    str(cg["exposure"]),
                    "--contrast",
                    str(cg["contrast"]),
                    "--saturation",
                    str(cg["saturation"]),
                    "--quality",
                    "18",
                    "--fast",
                    "--overwrite",
                    "-o",
                    str(day_graded),
                    "--json-brief",
                ],
                label=f"color day {day_key}",
            )
            final_day = day_graded
            day_reports.append({"day": day_key, "summary": res_cg.get("summary"), "graded": True, "verified": res_cg.get("verified")})
        else:
            day_reports.append({"day": day_key, "summary": res_day.get("summary"), "graded": False, "verified": res_day.get("verified")})
        day_files.append(final_day)
        print(f"   Day {day_key} ready (graded={bool(day_obj.get('color_grade'))}): {day_reports[-1]['summary']}", flush=True)
    report["steps"]["days"] = day_reports

    # 5. Master join: Cold Open + Title Card + 6 Days with 0.5s fade crossfades
    master_raw = WORK_DIR / "trip_v3_raw.mp4"
    tr = sb["day_transition"]
    print("[5/7] Master joining Cold Open + Title + 6 Days with 0.5s fade...", flush=True)
    res_join = run_skill(
        "join.py",
        [
            str(cold_open_mp4),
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
            "18",
            "--fast",
            "--overwrite",
            "-o",
            str(master_raw),
            "--json-brief",
        ],
        label="master join v3",
    )
    report["steps"]["join_master"] = res_join
    print(f"   Master V3 joined: {res_join.get('summary')}", flush=True)

    # 6. Audio mix + 2-pass EBU R128 -14 LUFS
    mixed_path = WORK_DIR / "trip_v3_mixed.mp4"
    loud_path = WORK_DIR / "trip_v3_loudnorm.mp4"
    print("[6/7] Audio mixing + 2-pass loudnorm -14 LUFS...", flush=True)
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
            "0.4",
            "--fade-out",
            "2.5",
            "--stereo",
            "--overwrite",
            "-o",
            str(mixed_path),
            "--json-brief",
        ],
        label="audio v3",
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
        label="loudness v3",
    )
    report["steps"]["loudness"] = res_loud
    print(f"   Loudnorm V3: {res_loud.get('summary')}", flush=True)

    # 7. Final High-Quality YouTube Master Export (CRF 18, standard medium preset, no --fast)
    out_video = Path(sb["work_output_video"])
    out_preview = Path(sb["work_output_preview"])
    out_srt = Path(sb["work_output_srt"])
    print("[7/7] Exporting CRF 18 YouTube Master + SRT + Preview + QC Check...", flush=True)
    export_args = [
        str(loud_path),
        "--preset",
        "youtube",
        "--fit",
        fit_mode,
        "--crf",
        str(spec["export_crf"]),
        "--no-normalize",
        "--overwrite",
        "-o",
        str(out_video),
        "--json-brief",
    ]
    if spec.get("export_fast"):
        export_args.append("--fast")
    res_export = run_skill("export.py", export_args, label="export v3 master")
    report["steps"]["export"] = res_export

    # Generate accurate SRT subtitle file with location & day chapter markers
    srt_lines: list[str] = []
    cue_idx = 1
    srt_lines.append(f"{cue_idx}\n{fmt_srt_time(3.2)} --> {fmt_srt_time(6.0)}\n九州之旅 · 六日全紀錄\n")
    cue_idx += 1
    # Walk timeline using actual day durations from day_reports
    t_cursor = hook_sum + float(tc["duration"]) - 2 * float(tr["duration"])
    for d_idx, day_obj in enumerate(sb["days"]):
        if d_idx > 0:
            t_cursor -= float(tr["duration"])
        day_t = t_cursor
        for c in day_obj["clips"]:
            dur = float(c["dur"])
            if c.get("location"):
                srt_lines.append(
                    f"{cue_idx}\n{fmt_srt_time(day_t + 0.15)} --> {fmt_srt_time(day_t + max(2.2, dur - 0.15))}\n"
                    f"📍 {c['location']}\n"
                )
                cue_idx += 1
            day_t += dur
        actual_day_dur = float((day_reports[d_idx].get("summary") or {}).get("duration_s") or (day_t - t_cursor))
        t_cursor += actual_day_dur
    out_srt.write_text("\n".join(srt_lines), encoding="utf-8")

    # Preview contact sheet + targeted P0/P1/P3 verification frames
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
        label="look v3 preview",
    )
    report["steps"]["look_spot"] = run_skill(
        "look.py",
        [
            str(out_video),
            "--at",
            "0.6",
            "--at",
            "4.5",
            "--at",
            "37.5",
            "--at",
            "156.0",
            "--width",
            "960",
            "--no-timecode",
            "-o",
            str(WORK_DIR / "spot_check"),
            "--overwrite",
            "--json-brief",
        ],
        label="look v3 spot checks",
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
    print(f"ALL DONE V3 MASTER! ok={res_check.get('ok')} failed={res_check.get('failed')} warnings={res_check.get('warnings')}", flush=True)


if __name__ == "__main__":
    main()
