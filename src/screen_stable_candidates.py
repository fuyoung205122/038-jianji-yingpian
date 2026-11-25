"""
Screen clean visual candidates across all 6 days for optical-flow stability
(scenes.py --shots) so every shaky or occluded clip in V1 can be replaced with
a verified stable clip.
"""
from __future__ import annotations

import concurrent.futures
import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(r"e:\2026andigravity2\038-剪輯影片")
MANIFEST_PATH = PROJECT_ROOT / "work" / "trip" / "trip_manifest.json"
AUDIT_V1_PATH = PROJECT_ROOT / "work" / "trip" / "shake_audit.json"
CAND_DIR = PROJECT_ROOT / "work" / "trip" / "cand_clips"
SKILL_DIR = Path(r"C:\Users\Administrator\.gemini\config\skills\ffmpeg-skill\scripts")
OUT_JSON = PROJECT_ROOT / "work" / "trip" / "stable_candidates.json"

# Clean visually inspected candidate replacements per day (from the 6-day contact sheets)
CANDIDATES = {
    "1011": [
        (2, "飛機機艙窗景"),
        (11, "抵達機場行李轉盤"),
        (12, "抵達機場5號行李轉盤"),
        (15, "機場候機大廳"),
        (19, "明亮機場大廳漫步"),
        (26, "日本生鮮海鮮超市"),
        (27, "滿滿日本泡麵貨架"),
        (29, "日本超市熟食燈海"),
        (30, "超市逛街生活感"),
    ],
    "1012": [
        (12, "夾取早餐生活感"),
        (18, "清晨藍天與旅伴"),
        (20, "神社藍天綠樹參道"),
        (24, "神社華麗木雕拱門"),
        (28, "陽光神社庭園"),
        (37, "御本殿宏偉側拍"),
        (39, "穿過大鳥居回望參道"),
        (43, "大紅鳥居與商店街"),
        (56, "森林微秋翠綠樹冠"),
        (60, "日式木屋與日光光斑"),
        (62, "參天巨木藍天白雲"),
        (66, "糸島無敵藍天海岸"),
        (83, "夕陽餘暉藍天過場"),
        (97, "溫馨日式吧台美食"),
        (119, "霓虹閃耀日本夜巷"),
        (126, "深夜車站平靜漫步"),
    ],
    "1013": [
        (16, "溫暖飯店大廳出發"),
        (25, "神社本殿與藍天白雲"),
        (26, "藍天神社殿堂全景"),
        (29, "紅白神社與晴空"),
        (34, "關門大橋海濱仰望"),
        (44, "門司港海濱廣場"),
        (46, "門司港歐風復古鐘樓"),
        (72, "太宰府古木石鳥居"),
        (84, "太宰府商店街鳥居"),
        (103, "居酒屋美食近景"),
        (112, "黃昏都會林蔭大道"),
        (124, "夜晚溫馨金色燈飾拱廊"),
    ],
    "1014": [
        (10, "復古木造工藝老店"),
        (12, "熱鬧傳統伴手禮老舖"),
        (14, "現代木質展覽大廳"),
        (16, "由布院老街漫步"),
        (18, "由布院藍天群山街景"),
        (22, "由布院童話木屋大道"),
        (26, "日式暖簾小店特寫"),
        (35, "暖光木質主題館"),
    ],
    "1015": [
        (6, "林間觀景亭與綠意"),
        (10, "幽靜森林木屋參道"),
        (20, "陽光穿透高聳密林"),
        (29, "高千穗峽谷溪石步道"),
        (34, "陽光林蔭山路"),
        (43, "藍天現代火車站月台"),
        (47, "月台俯瞰鐵道藍天"),
        (51, "熊本熊彩繪車廂全景"),
        (54, "復古鐵道月台光影"),
        (60, "歐風紅磚夕陽街角"),
    ],
    "1016": [
        (9, "熊本城傳統瓦頂城垣"),
        (11, "城垣展望與旅伴"),
        (19, "天守閣歷史展間"),
        (31, "熊本城空中綠蔭長橋"),
        (33, "雄偉石垣護城河道"),
        (34, "城彩苑古意木造廣場"),
        (38, "城彩苑傳統街巷"),
        (41, "溫馨木質咖啡甜點店"),
    ],
}


def test_candidate(task: dict) -> dict:
    day, idx = task["day"], task["index"]
    clip_out = CAND_DIR / f"c{day}_{idx:03d}.mp4"
    if not clip_out.exists():
        cmd_cut = [
            sys.executable,
            str(SKILL_DIR / "cut.py"),
            task["src"],
            "--start",
            f"{task['start']:.2f}",
            "--duration",
            "3.0",
            "--accurate",
            "--fast",
            "--quality",
            "26",
            "--overwrite",
            "-o",
            str(clip_out),
            "--json-brief",
        ]
        r1 = subprocess.run(cmd_cut, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r1.returncode != 0:
            task["flow_max"] = 99.0
            task["error"] = r1.stderr[-200:]
            return task

    cmd_sc = [sys.executable, str(SKILL_DIR / "scenes.py"), str(clip_out), "--shots", "--json"]
    r2 = subprocess.run(cmd_sc, capture_output=True, text=True, encoding="utf-8", errors="replace")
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
    CAND_DIR.mkdir(parents=True, exist_ok=True)
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    lookup = {(d, it["day_index"]): it for d, items in manifest["days"].items() for it in items}

    tasks = []
    for day, cands in CANDIDATES.items():
        for idx, note in cands:
            info = lookup[(day, idx)]
            dur = info["duration"]
            anchor = min(max(dur * 0.45, 1.0), max(dur - 1.5, 0.2))
            start_s = max(0.3, min(anchor - 1.2, dur - 3.2))
            tasks.append({"day": day, "index": idx, "note": note, "src": info["path"], "start": start_s})

    print(f"Screening {len(tasks)} clean replacement candidates (8 workers)...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(test_candidate, tasks))

    by_day: dict[str, list[dict]] = {}
    for r in results:
        by_day.setdefault(r["day"], []).append(r)

    OUT_JSON.write_text(json.dumps(by_day, ensure_ascii=False, indent=2), encoding="utf-8")

    # Also print V1 stable clips (< 0.85) + new candidates sorted by stability
    v1 = json.loads(AUDIT_V1_PATH.read_text(encoding="utf-8"))
    for day in sorted(CANDIDATES.keys()):
        print(f"\n=== DAY {day} ===")
        v1_day = sorted([x for x in v1 if x["day"] == day], key=lambda x: x["flow_max"])
        print("  [V1 clips]")
        for x in v1_day:
            mark = "OK" if x["flow_max"] < 0.70 else ("MID" if x["flow_max"] < 0.90 else "SHAKE!")
            print(f"    {day}-#{x['index']:03d} flow={x['flow_max']:5.2f} [{mark:6s}] {x['labels']} | {x['note']}")
        print("  [New candidates]")
        for x in sorted(by_day[day], key=lambda x: x["flow_max"]):
            mark = "GREAT" if x["flow_max"] < 0.45 else ("OK" if x["flow_max"] < 0.70 else "HIGH")
            print(f"    {day}-#{x['index']:03d} flow={x['flow_max']:5.2f} [{mark:6s}] {x['labels']} | {x['note']}")


if __name__ == "__main__":
    main()
