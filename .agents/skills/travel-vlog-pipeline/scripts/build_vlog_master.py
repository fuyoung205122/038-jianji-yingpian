"""
Reusable Travel Vlog Master Builder driven by trip_manifest.json + storyboard.json.
Supports: P0 surgical crop, P1 Cold Open hook, P2 0.5x native slow-motion (50->25fps),
vidstab stabilization, cloudy-day primary color grading, CRF 18/24 export,
P3 corner location tags + SRT generation, P4 BGM mix + 2-pass -14 LUFS + YouTube QC + Look sheets.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import subprocess
import sys
from pathlib import Path

DEFAULT_SKILL_DIR = Path(r"C:\Users\Administrator\.gemini\config\skills\ffmpeg-skill\scripts")


def run_skill(skill_dir: Path, script: str, args: list[str], label: str) -> dict:
    cmd = [sys.executable, str(skill_dir / script), *args]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(
            f"[{label}] {script} failed (exit {res.returncode})\n"
            f"CMD: {' '.join(cmd)}\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
        )
    stdout = res.stdout.strip()
    start = stdout.find("{")
    return json.loads(stdout[start:]) if start != -1 else {"raw_stdout": stdout}


def fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, rem = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def process_clip(skill_dir: Path, task: dict) -> dict:
    tag = task["tag"]
    out_dir = Path(task["out_dir"])
    cur = out_dir / f"{tag}_s0_cut.mp4"
    want_dur = float(task["dur"])
    is_slowmo = bool(task.get("slowmo", False))
    slowmo_factor = float(task.get("slowmo_factor", 0.5))
    cut_dur = round(want_dur * slowmo_factor, 3) if is_slowmo else want_dur
    fps = str(task["fps"])

    expected_final = cur
    if task.get("crop"):
        expected_final = out_dir / f"{tag}_s1_crop.mp4"
    if is_slowmo:
        expected_final = out_dir / f"{tag}_s2_slowmo.mp4"
    if task.get("stabilize"):
        expected_final = out_dir / f"{tag}_s3_stab.mp4"
    if task.get("location"):
        expected_final = out_dir / f"{tag}_s5_loc.mp4"

    if task.get("resume") and expected_final.exists() and expected_final.stat().st_size > 10000:
        try:
            pr = run_skill(skill_dir, "probe.py", [str(expected_final), "--json"], label=f"resume probe {tag}")
            actual_dur = float(pr.get("duration") or want_dur)
            return {
                "tag": tag,
                "output": str(expected_final),
                "actual_dur": actual_dur,
                "slowmo": is_slowmo,
                "cropped": bool(task.get("crop")),
                "stabilized": bool(task.get("stabilize")),
                "location": task.get("location"),
            }
        except Exception:
            pass

    last_res = run_skill(
        skill_dir,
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

    if task.get("crop"):
        cr = task["crop"]
        nxt = out_dir / f"{tag}_s1_crop.mp4"
        last_res = run_skill(
            skill_dir,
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

    if is_slowmo:
        nxt = out_dir / f"{tag}_s2_slowmo.mp4"
        slowmo_args = [
            str(cur),
            "--duration",
            f"{want_dur:.3f}",
            "--method",
            "speed",
            "--fps",
            fps,
            "--fast",
            "--quality",
            "18",
            "--overwrite",
            "-o",
            str(nxt),
            "--json-brief",
        ]
        if task.get("slowmo_smooth"):
            slowmo_args.extend(["--smooth", str(task["slowmo_smooth"])])
        last_res = run_skill(
            skill_dir,
            "fit.py",
            slowmo_args,
            label=f"slowmo {tag}",
        )
        cur = nxt

    if task.get("stabilize"):
        nxt = out_dir / f"{tag}_s3_stab.mp4"
        last_res = run_skill(
            skill_dir,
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

    if task.get("location"):
        nxt_fit = out_dir / f"{tag}_s4_fit.mp4"
        run_skill(
            skill_dir,
            "fit.py",
            [
                str(cur),
                "--aspect",
                "16:9",
                "--width",
                str(task["width"]),
                "--height",
                str(task["height"]),
                "--fit",
                task["fit"],
                "--fps",
                fps,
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
        last_res = run_skill(
            skill_dir,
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

    actual_dur = float((last_res.get("summary") or {}).get("duration_s") or want_dur)
    return {
        "tag": tag,
        "output": str(cur),
        "actual_dur": actual_dur,
        "slowmo": is_slowmo,
        "cropped": bool(task.get("crop")),
        "stabilized": bool(task.get("stabilize")),
        "location": task.get("location"),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Build a YouTube Travel Vlog Master from manifest + storyboard JSON.")
    ap.add_argument("--manifest", required=True, help="Path to trip_manifest.json")
    ap.add_argument("--storyboard", required=True, help="Path to storyboard JSON")
    ap.add_argument("--work", required=True, help="Working directory for intermediates and verified outputs")
    ap.add_argument("--skill-dir", default=str(DEFAULT_SKILL_DIR), help="Path to ffmpeg-skill/scripts")
    ap.add_argument("--workers", type=int, default=6, help="Parallel clip workers (default 6)")
    ap.add_argument("--resume", action="store_true", help="Reuse already verified clip outputs in work/clips")
    args = ap.parse_args()

    work_dir = Path(args.work)
    clips_dir = work_dir / "clips"
    hook_dir = work_dir / "hook"
    days_dir = work_dir / "days"
    for d in (clips_dir, hook_dir, days_dir):
        d.mkdir(parents=True, exist_ok=True)

    skill_dir = Path(args.skill_dir)
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    sb = json.loads(Path(args.storyboard).read_text(encoding="utf-8"))
    clip_lookup = {(d, it["day_index"]): it for d, items in manifest["days"].items() for it in items}

    spec = sb["video_spec"]
    width, height, fps, fit_mode = str(spec["width"]), str(spec["height"]), str(spec["fps"]), spec["fit"]
    font_file = sb["font_file"]
    tr = sb["day_transition"]

    report: dict = {"project": sb["project"], "steps": {}}
    master_segments: list[Path] = []
    hook_sum = 0.0

    # 1. Optional Cold Open Hook
    if sb.get("cold_open"):
        print("[1/7] Building Cold Open Hook...", flush=True)
        hook_tasks = []
        for i, h in enumerate(sb["cold_open"], start=1):
            info = clip_lookup[(h["day"], h["index"])]
            want_dur = float(h["dur"])
            hook_sum += want_dur
            start_s = (
                float(h["start_override"])
                if "start_override" in h
                else max(0.3, min(info["duration"] * 0.45 - want_dur * 0.4, info["duration"] - want_dur - 0.2))
            )
            hook_tasks.append(
                {
                    "tag": f"hook{i}_{h['day']}_{h['index']:03d}",
                    "out_dir": str(hook_dir),
                    "src": info["path"],
                    "start": start_s,
                    "dur": want_dur,
                    "crop": h.get("crop"),
                    "width": width,
                    "height": height,
                    "fps": fps,
                    "fit": fit_mode,
                    "font_file": font_file,
                }
            )
        with concurrent.futures.ThreadPoolExecutor(max_workers=min(3, args.workers)) as ex:
            hook_res = list(ex.map(lambda t: process_clip(skill_dir, t), hook_tasks))
        cold_open_mp4 = work_dir / "cold_open.mp4"
        report["steps"]["cold_open"] = run_skill(
            skill_dir,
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
        master_segments.append(cold_open_mp4)

    # 2. Title Card
    tc = sb["title_card"]
    print("[2/7] Building Title Card...", flush=True)
    title_bg = work_dir / "title_bg.mp4"
    title_card = work_dir / "title_card.mp4"
    run_skill(
        skill_dir,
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
        skill_dir,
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
    master_segments.append(title_card)

    # 3. Process all curated clips
    clip_tasks = []
    for day_obj in sb["days"]:
        day_key = day_obj["day"]
        for c in day_obj["clips"]:
            info = clip_lookup[(day_key, c["index"])]
            want_dur = float(c["dur"])
            slowmo_factor = float(c.get("slowmo_factor", 0.5))
            cut_dur = want_dur * slowmo_factor if c.get("slowmo") else want_dur
            start_s = (
                float(c["start_override"])
                if "start_override" in c
                else max(0.3, min(info["duration"] * 0.45 - cut_dur * 0.4, info["duration"] - cut_dur - 0.2))
            )
            clip_tasks.append(
                {
                    "tag": f"d{day_key}_{c['index']:03d}",
                    "out_dir": str(clips_dir),
                    "src": info["path"],
                    "start": start_s,
                    "dur": want_dur,
                    "crop": c.get("crop"),
                    "slowmo": bool(c.get("slowmo", False)),
                    "slowmo_factor": slowmo_factor,
                    "slowmo_smooth": c.get("slowmo_smooth"),
                    "stabilize": bool(c.get("stabilize", False)),
                    "location": c.get("location"),
                    "width": width,
                    "height": height,
                    "fps": fps,
                    "fit": fit_mode,
                    "font_file": font_file,
                    "resume": args.resume,
                }
            )
    print(f"[3/7] Processing {len(clip_tasks)} curated clips ({args.workers} workers)...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        clip_res = list(ex.map(lambda t: process_clip(skill_dir, t), clip_tasks))
    clip_out_map = {r["tag"]: r["output"] for r in clip_res}
    clip_dur_map = {r["tag"]: r["actual_dur"] for r in clip_res}
    report["steps"]["clips"] = {
        "count": len(clip_res),
        "slowmo_count": sum(1 for r in clip_res if r["slowmo"]),
        "cropped_count": sum(1 for r in clip_res if r["cropped"]),
        "stabilized_count": sum(1 for r in clip_res if r["stabilized"]),
        "location_tag_count": sum(1 for r in clip_res if r["location"]),
    }

    # 4. Join each day + optional primary color grade
    day_reports = []
    print("[4/7] Joining days & applying primary color grade...", flush=True)
    for day_obj in sb["days"]:
        day_key = day_obj["day"]
        inputs = [clip_out_map[f"d{day_key}_{c['index']:03d}"] for c in day_obj["clips"]]
        day_joined = days_dir / f"day_{day_key}_joined.mp4"
        if len(inputs) == 1:
            res_day = run_skill(
                skill_dir,
                "fit.py",
                [
                    inputs[0],
                    "--aspect",
                    "16:9",
                    "--width",
                    width,
                    "--height",
                    height,
                    "--fit",
                    fit_mode,
                    "--fps",
                    fps,
                    "--quality",
                    "18",
                    "--fast",
                    "--overwrite",
                    "-o",
                    str(day_joined),
                    "--json-brief",
                ],
                label=f"fit single-clip day {day_key}",
            )
        else:
            res_day = run_skill(
                skill_dir,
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
            day_graded = days_dir / f"day_{day_key}_graded.mp4"
            res_cg = run_skill(
                skill_dir,
                "color.py",
                [
                    str(day_joined),
                    "--correct",
                    "--exposure",
                    str(cg.get("exposure", 0)),
                    "--contrast",
                    str(cg.get("contrast", 1)),
                    "--saturation",
                    str(cg.get("saturation", 1)),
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
            day_reports.append({"day": day_key, "summary": res_cg.get("summary"), "graded": True})
        else:
            day_reports.append({"day": day_key, "summary": res_day.get("summary"), "graded": False})
        master_segments.append(final_day)
    report["steps"]["days"] = day_reports

    # 5. Master join with 0.5s fade crossfades
    master_raw = work_dir / "master_raw.mp4"
    print("[5/7] Master joining all segments with crossfades...", flush=True)
    report["steps"]["join_master"] = run_skill(
        skill_dir,
        "join.py",
        [
            *[str(p) for p in master_segments],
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
        label="master join",
    )

    # 5b. Build frame-synced SRT & optionally burn subtitles into 1080p master (before audio/loudness)
    out_video = Path(sb.get("work_output_video") or (work_dir / "output_youtube.mp4"))
    out_preview = Path(sb.get("work_output_preview") or (work_dir / "output_preview.png"))
    out_srt = Path(sb.get("work_output_srt") or (work_dir / "output_locations.srt"))
    out_video.parent.mkdir(parents=True, exist_ok=True)
    out_srt.parent.mkdir(parents=True, exist_ok=True)

    burn_cfg = sb.get("burn_subtitles")
    burn_enabled = bool(burn_cfg is True or (isinstance(burn_cfg, dict) and burn_cfg.get("enabled", True)))
    if isinstance(burn_cfg, bool):
        burn_cfg = {}

    srt_cues: list[tuple[float, float, str]] = []
    tr_dur = float(tr["duration"])
    actual_hook_dur = float((report["steps"].get("cold_open", {}).get("summary") or {}).get("duration_s") or hook_sum)
    if sb.get("cold_open_subtitle") and actual_hook_dur > 0:
        srt_cues.append((0.2, max(1.2, actual_hook_dur - tr_dur - 0.15), sb["cold_open_subtitle"]))

    title_start = max(0.0, actual_hook_dur - tr_dur) if actual_hook_dur > 0 else 0.0
    if tc.get("subtitle"):
        srt_cues.append((title_start + 0.25, title_start + float(tc["duration"]) - tr_dur - 0.15, tc["subtitle"]))
    elif not burn_enabled:
        srt_cues.append((title_start + 0.1, title_start + float(tc["duration"]) - tr_dur - 0.1, tc["text"]))

    t_cursor = title_start + float(tc["duration"]) - tr_dur
    for d_idx, day_obj in enumerate(sb["days"]):
        if d_idx > 0:
            t_cursor -= tr_dur
        day_key = day_obj["day"]
        day_t = t_cursor
        clips_in_day = day_obj["clips"]
        has_next_day = d_idx < len(sb["days"]) - 1
        for c_idx, c in enumerate(clips_in_day):
            tag = f"d{day_key}_{c['index']:03d}"
            dur = float(clip_dur_map.get(tag) or c["dur"])
            sub_txt = c.get("subtitle")
            if not sub_txt and c.get("location") and not burn_enabled:
                sub_txt = f"📍 {c['location']}"
            if sub_txt:
                is_last_in_day = c_idx == len(clips_in_day) - 1
                tail_pad = (tr_dur + 0.18) if (is_last_in_day and has_next_day) else 0.15
                c_start = day_t + 0.15
                c_end = day_t + max(1.1, dur - tail_pad)
                srt_cues.append((c_start, c_end, sub_txt))
            day_t += dur
        actual_day_dur = float((day_reports[d_idx].get("summary") or {}).get("duration_s") or (day_t - t_cursor))
        t_cursor += actual_day_dur

    # Enforce strict monotonic non-overlapping cues (minimum 0.15s clean gap between subtitles)
    clean_cues: list[tuple[float, float, str]] = []
    for c_start, c_end, txt in srt_cues:
        if clean_cues:
            prev_s, prev_e, prev_txt = clean_cues[-1]
            if prev_e > c_start - 0.15:
                clamped_prev_e = max(prev_s + 0.8, c_start - 0.15)
                clean_cues[-1] = (prev_s, clamped_prev_e, prev_txt)
                c_start = max(c_start, clamped_prev_e + 0.15)
        if c_end < c_start + 0.8:
            c_end = c_start + 0.8
        clean_cues.append((c_start, c_end, txt))

    srt_lines: list[str] = [
        f"{idx}\n{fmt_srt_time(cs)} --> {fmt_srt_time(ce)}\n{txt}\n"
        for idx, (cs, ce, txt) in enumerate(clean_cues, start=1)
    ]
    cue_idx = len(clean_cues) + 1
    out_srt.write_text("\n".join(srt_lines), encoding="utf-8")

    video_for_audio = master_raw
    if burn_enabled and srt_lines:
        master_captioned = work_dir / "master_captioned.mp4"
        print(f"[5b/7] Burning {cue_idx - 1} subtitles into 1080p master...", flush=True)
        cap_args = [
            str(master_raw),
            "--mode",
            "burn",
            "--srt",
            str(out_srt),
            "--language",
            str(burn_cfg.get("language", "zh")),
            "--font",
            str(burn_cfg.get("font", "Microsoft JhengHei")),
            "--fonts-dir",
            str(burn_cfg.get("fonts_dir", r"C:\Windows\Fonts")),
            "--font-size",
            str(burn_cfg.get("font_size", 16)),
            "--color",
            str(burn_cfg.get("color", "FFFFFF")),
            "--outline-color",
            str(burn_cfg.get("outline_color", "000000")),
            "--outline",
            str(burn_cfg.get("outline", 1.5)),
            "--shadow",
            str(burn_cfg.get("shadow", 1)),
            "--position",
            str(burn_cfg.get("position", "bottom")),
            "--margin",
            str(burn_cfg.get("margin", 16)),
            "--max-lines",
            str(burn_cfg.get("max_lines", 2)),
            "--animate",
            str(burn_cfg.get("animate", "fade")),
            "--emoji",
            "none",
            "--quality",
            "18",
            "--fast",
            "--overwrite",
            "-o",
            str(master_captioned),
            "--json-brief",
        ]
        if burn_cfg.get("bold", True):
            cap_args.append("--bold")
        if burn_cfg.get("box", False):
            cap_args.append("--box")
        report["steps"]["caption"] = run_skill(skill_dir, "caption.py", cap_args, label="burn captions")
        video_for_audio = master_captioned

    # 6. Audio mix + 2-pass -14 LUFS loudnorm
    mixed_path = work_dir / "master_mixed.mp4"
    loud_path = work_dir / "master_loudnorm.mp4"
    print("[6/7] Audio mixing & 2-pass EBU R128 -14 LUFS...", flush=True)
    report["steps"]["audio"] = run_skill(
        skill_dir,
        "audio.py",
        [
            str(video_for_audio),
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
        label="audio mix",
    )
    report["steps"]["loudness"] = run_skill(
        skill_dir,
        "loudness.py",
        [str(mixed_path), "-I", "-14", "--tp", "-1.6", "--overwrite", "-o", str(loud_path), "--json-brief"],
        label="loudnorm",
    )

    # 7. Export YouTube delivery + Preview + QC check
    print("[7/7] Exporting YouTube Master + Preview + QC...", flush=True)
    export_args = [
        str(loud_path),
        "--preset",
        "youtube",
        "--fit",
        fit_mode,
        "--crf",
        str(spec.get("export_crf", 18)),
        "--no-normalize",
        "--overwrite",
        "-o",
        str(out_video),
        "--json-brief",
    ]
    if spec.get("export_fast"):
        export_args.append("--fast")
    res_export = run_skill(skill_dir, "export.py", export_args, label="export youtube")
    report["steps"]["export"] = res_export

    report["steps"]["look"] = run_skill(
        skill_dir,
        "look.py",
        [str(out_video), "--tiles", "4x3", "--width", "1600", "-o", str(out_preview), "--overwrite", "--json-brief"],
        label="look preview",
    )

    ident = res_export.get("output_identity") or {}
    expect_args = ["--expect-identity", f"{ident['size']}:{ident['mtime_ns']}"] if ident.get("size") and ident.get("mtime_ns") else []
    chk = subprocess.run(
        [sys.executable, str(skill_dir / "check.py"), str(out_video), "--platform", "youtube", *expect_args, "--content", "--json"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    chk_st = chk.stdout.find("{")
    res_check = json.loads(chk.stdout[chk_st:]) if chk_st != -1 else {"raw": chk.stdout}
    report["steps"]["check"] = {
        "exit_code": chk.returncode,
        "ok": res_check.get("ok"),
        "failed": res_check.get("failed"),
        "warnings": res_check.get("warnings"),
        "checks": res_check.get("checks"),
    }

    report_path = work_dir / "build_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"ALL DONE! Video={out_video} | Check ok={res_check.get('ok')} failed={res_check.get('failed')}", flush=True)


if __name__ == "__main__":
    main()
