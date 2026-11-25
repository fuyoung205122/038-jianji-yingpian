"""
Build the Kyushu 1012 5-Act Narrative Sample Vlog (Option B) using ffmpeg-skill scripts exclusively.
Non-destructive: never writes to the source media directory.
"""
from __future__ import annotations

import concurrent.futures
import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(r"e:\2026andigravity2\038-剪輯影片")
WORK_DIR = PROJECT_ROOT / "work"
CLIPS_DIR = WORK_DIR / "clips"
ACTS_DIR = WORK_DIR / "acts"
MANIFEST_PATH = WORK_DIR / "clips_manifest.json"
STORYBOARD_PATH = PROJECT_ROOT / "src" / "storyboard_act5.json"
SKILL_DIR = Path(r"C:\Users\Administrator\.gemini\config\skills\ffmpeg-skill\scripts")
REPORT_JSON_PATH = WORK_DIR / "build_report.json"


def run_skill(script: str, args: list[str], label: str) -> dict:
    cmd = [sys.executable, str(SKILL_DIR / script), *args]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if res.returncode != 0:
        raise RuntimeError(
            f"[{label}] {script} failed (exit {res.returncode})\n"
            f"CMD: {' '.join(cmd)}\n"
            f"STDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
        )
    # Extract JSON payload (last JSON object in stdout)
    stdout = res.stdout.strip()
    start = stdout.find("{")
    if start == -1:
        return {"raw_stdout": stdout}
    return json.loads(stdout[start:])


def cut_one_clip(task: dict) -> dict:
    act = task["act"]
    idx = task["index"]
    src = task["src"]
    start_s = task["start"]
    dur_s = task["dur"]
    out_path = CLIPS_DIR / f"act{act}_clip_{idx:03d}.mp4"
    result = run_skill(
        "cut.py",
        [
            src,
            "--start",
            f"{start_s:.3f}",
            "--duration",
            f"{dur_s:.3f}",
            "--accurate",
            "--fast",
            "--quality",
            "22",
            "--overwrite",
            "-o",
            str(out_path),
            "--json-brief",
        ],
        label=f"cut act{act} #{idx:03d}",
    )
    return {
        "act": act,
        "index": idx,
        "output": str(out_path),
        "verified": result.get("verified"),
        "duration_s": (result.get("summary") or {}).get("duration_s"),
    }


def main() -> None:
    CLIPS_DIR.mkdir(parents=True, exist_ok=True)
    ACTS_DIR.mkdir(parents=True, exist_ok=True)

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    sb = json.loads(STORYBOARD_PATH.read_text(encoding="utf-8"))
    clip_by_index = {c["index"]: c for c in manifest["clips"]}

    spec = sb["video_spec"]
    width = str(spec["width"])
    height = str(spec["height"])
    fps = str(spec["fps"])
    fit_mode = spec["fit"]
    fast_flag = ["--fast"] if spec.get("fast", True) else []

    report: dict = {"project": sb["project"], "steps": {}}

    # 1. Title card (reuse if already created, or regenerate cleanly)
    title_bg = WORK_DIR / "title_bg.mp4"
    title_card = WORK_DIR / "title_card.mp4"
    tc = sb["title_card"]
    print("[1/6] Ensuring 3s title card...", flush=True)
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
            *fast_flag,
            "--overwrite",
            "--json-brief",
        ],
        label="title_bg",
    )
    res_title = run_skill(
        "overlay.py",
        [
            str(title_bg),
            "--text",
            tc["text"],
            "--position",
            "center",
            "--font-file",
            tc["font_file"],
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
            *fast_flag,
            "--overwrite",
            "-o",
            str(title_card),
            "--json-brief",
        ],
        label="title_card",
    )
    report["steps"]["title_card"] = res_title

    # 2. Cut 47 curated clips in parallel (centered around the verified 45% contact-sheet frame)
    cut_tasks = []
    for act_obj in sb["acts"]:
        act_num = act_obj["act"]
        for c in act_obj["clips"]:
            info = clip_by_index[c["index"]]
            src_dur = info["duration"]
            want_dur = float(c["dur"])
            anchor = min(max(src_dur * 0.45, 1.5), src_dur - 1.0)
            start_s = max(0.3, min(anchor - want_dur * 0.4, src_dur - want_dur - 0.2))
            cut_tasks.append(
                {
                    "act": act_num,
                    "index": c["index"],
                    "src": info["path"],
                    "start": start_s,
                    "dur": want_dur,
                }
            )

    print(f"[2/6] Cutting {len(cut_tasks)} curated clips in parallel...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        cut_results = list(ex.map(cut_one_clip, cut_tasks))
    report["steps"]["cuts"] = {"count": len(cut_results), "all_verified": all(r["verified"] for r in cut_results)}

    # 3. Join clips inside each act with clean hard cuts + normalize to 1920x1080@25fps (fit crop)
    act_files: list[Path] = []
    act_reports = []
    print("[3/6] Joining each of the 5 acts (hard cuts, 1920x1080@25fps, crop)...", flush=True)
    for act_obj in sb["acts"]:
        act_num = act_obj["act"]
        inputs = [str(CLIPS_DIR / f"act{act_num}_clip_{c['index']:03d}.mp4") for c in act_obj["clips"]]
        act_out = ACTS_DIR / f"act{act_num}.mp4"
        res_act = run_skill(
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
                str(act_out),
                "--json-brief",
            ],
            label=f"join act{act_num}",
        )
        act_files.append(act_out)
        act_reports.append({"act": act_num, "summary": res_act.get("summary"), "verified": res_act.get("verified")})
        print(f"   Act {act_num} done: {res_act.get('summary')}", flush=True)
    report["steps"]["acts"] = act_reports

    # 4. Join Title Card + 5 Acts with 0.5s fade crossfades between acts
    vlog_raw = WORK_DIR / "vlog_video_raw.mp4"
    tr = sb["act_transition"]
    print("[4/6] Joining title card + 5 acts with 0.5s fade transitions...", flush=True)
    res_join = run_skill(
        "join.py",
        [
            str(title_card),
            *[str(p) for p in act_files],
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
            str(vlog_raw),
            "--json-brief",
        ],
        label="join master",
    )
    report["steps"]["join_master"] = res_join
    print(f"   Master picture joined: {res_join.get('summary')}", flush=True)

    # 5. Audio mix (ambient -20 dB + BGM 麥田快門.mp3 -2 dB + fade-in/out) -> 2-pass EBU R128 -14 LUFS
    vlog_mixed = WORK_DIR / "vlog_mixed.mp4"
    vlog_loudnorm = WORK_DIR / "vlog_loudnorm.mp4"
    print("[5/6] Mixing BGM + subtle ambience and normalizing to -14 LUFS...", flush=True)
    res_audio = run_skill(
        "audio.py",
        [
            str(vlog_raw),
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
            str(vlog_mixed),
            "--json-brief",
        ],
        label="audio mix",
    )
    report["steps"]["audio"] = res_audio

    res_loud = run_skill(
        "loudness.py",
        [
            str(vlog_mixed),
            "-I",
            "-14",
            "--tp",
            "-1",
            "--overwrite",
            "-o",
            str(vlog_loudnorm),
            "--json-brief",
        ],
        label="loudness",
    )
    report["steps"]["loudness"] = res_loud
    print(f"   Loudness normalized: {res_loud.get('summary')}", flush=True)

    # 6. Export YouTube sample (--fast --crf 24, --no-normalize since already at -14 LUFS) + Check + Preview
    out_video = Path(sb["output_video"])
    out_preview = Path(sb["output_preview"])
    print(f"[6/6] Exporting YouTube sample -> {out_video} ...", flush=True)
    res_export = run_skill(
        "export.py",
        [
            str(vlog_loudnorm),
            "--preset",
            "youtube",
            "--fit",
            fit_mode,
            "--crf",
            "24",
            "--no-normalize",
            *fast_flag,
            "--overwrite",
            "-o",
            str(out_video),
            "--json",
        ],
        label="export youtube",
    )
    report["steps"]["export"] = {
        "output": res_export.get("output"),
        "verified": res_export.get("verified"),
        "output_identity": res_export.get("output_identity"),
        "probe": res_export.get("probe"),
        "loudness": res_export.get("loudness"),
    }

    ident = res_export.get("output_identity") or {}
    expect_id_args = (
        ["--expect-identity", f"{ident['size']}:{ident['mtime_ns']}"]
        if ident.get("size") and ident.get("mtime_ns")
        else []
    )
    # check.py returns exit 1 on FAIL, so capture without throwing to record full JSON
    check_cmd = [
        sys.executable,
        str(SKILL_DIR / "check.py"),
        str(out_video),
        "--platform",
        "youtube",
        *expect_id_args,
        "--content",
        "--json",
    ]
    chk = subprocess.run(check_cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    chk_start = chk.stdout.find("{")
    res_check = json.loads(chk.stdout[chk_start:]) if chk_start != -1 else {"raw": chk.stdout, "stderr": chk.stderr}
    report["steps"]["check"] = res_check

    res_look = run_skill(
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
        label="look preview",
    )
    report["steps"]["look"] = res_look

    REPORT_JSON_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("ALL DONE!", flush=True)
    print(f"Video:   {out_video}", flush=True)
    print(f"Preview: {out_preview}", flush=True)
    print(f"Check exit={chk.returncode}", flush=True)


if __name__ == "__main__":
    main()
