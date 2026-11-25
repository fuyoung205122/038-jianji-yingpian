# 變更紀錄 (Changelog)

## [2026-11-25]
- Initial Commit (`b87beba`): 建立專案結構與核心規範文件
- 環境建置：安裝全域技能 `ffmpeg-skill` v4.7.1（MIT License）至 `C:\Users\Administrator\.gemini\config\skills\ffmpeg-skill`，並驗證 Python 3.12.10 與 FFmpeg 8.1.1 環境
- 架構更新：更新 `architecture.md` 定案 `ffmpeg-skill`＋Python 自動化五幕／多日旅遊 Vlog 管線；於 `.gitignore` 新增 `work/` 排除大型中繼檔
- 剪輯產出（九州 1012 單日樣版）：新增 `src/make_contact_sheets.py`、`src/storyboard_act5.json`、`src/build_vlog.py`，輸出 `E:\adobe\poto\九州之旅_1012_樣版.mp4`（47 支精選，2:56，-14.2 LUFS）
- 剪輯產出（九州 6 日全紀錄 V1 → V2）：新增 `src/make_trip_sheets.py`、`src/build_trip_vlog.py`、`src/audit_shake.py`、`src/screen_stable_candidates.py`、`src/build_trip_vlog_v2.py`；透過光流實測淘汰全片 18 支高抖動鏡頭並導入 `stabilize.py`，交付 `九州之旅_全紀錄_樣版.mp4` 與 `九州之旅_全紀錄_樣版_v2.mp4`
- 剪輯產出（九州 6 日全紀錄 V3 正式版）：新增 `src/storyboard_trip6d_v3.json`、`src/build_trip_vlog_v3.py`，完成 P0 風鈴去手機裁切、P1 3.6s Cold Open、P2 6 支 0.5× 物理慢動作＋陰天調色＋CRF 18 `medium` 正式壓製、P3 10 個右上地標角標＋`.srt` 字幕，交付 `E:\adobe\poto\九州之旅_6日全紀錄_正式版_v3.mp4`（18 PASS / 0 FAIL，專業複評 92 / 100 分）
- 專案 Skill 封裝（v1.0）：建立 `.agents/skills/travel-vlog-pipeline/`（含 `SKILL.md`、參數化 `scripts/`、`examples/storyboard.example.json`、`references/qc_and_rubric.md`），並完成編譯與 CLI 驗證
- 專案 Skill 升級（v1.1）：
  - `build_vlog_master.py` 新增 **底部硬字幕燒錄**（`burn_subtitles` 透過 `caption.py --mode burn` 嚴格置於 `join → caption → audio → loudness → export` 順序、實測片段長度同步 SRT、採用 ASS `PlayResY=288` 電影級單行參數 `font_size: 16 / margin: 16 / outline: 1.5`）及自訂 **`slowmo_factor`**（支援 50→30fps 原生 `0.6×` 物理慢動作）
  - 修復 `audit_shake.py` 於單支錯誤片段缺少 `labels` 鍵值時的 `KeyError`
- 剪輯產出（日本北陸 5 日全紀錄 V1 快速審片樣版）：掃描 `E:\adobe\poto\日本北陸` 791 支素材（163.63 GB）產出 10 張聯絡圖、光流篩測 146 支候選窗口，新增 `src/storyboard_hokuriku_v1.json`，交付 `E:\adobe\poto\日本北陸冬之旅_5日全紀錄_樣版_v1.mp4`（63 條底部硬字幕＋23 個右上角標，18 PASS / 0 FAIL，89 / 100 分）
- 剪輯產出（日本北陸 5 日全紀錄 V2 正式高畫質版）：新增 `src/storyboard_hokuriku_v2.json`，完成 P0 三處遮擋鏡頭純淨替換（松本城、一蘭拉麵、宇治平等院）、P1 精準對齊 `240.23 s` 貼合 240s 音樂、P2 4 支 Day 5 `0.6×` 物理慢動作＋4 支 `vidstab`＋Day 2/3 雪天調色＋`CRF 18` `medium` 正式壓製（`434.8 MB`、`-14.02 LUFS / -2.39 dBTP`），交付 `E:\adobe\poto\日本北陸冬之旅_5日全紀錄_正式版_v2.mp4`（18 PASS / 0 FAIL，專業複評 94 / 100 分）
- 專案交接：依 `project-handover` 標準更新 `HANDOVER.md`、`progress.md`、`changelog.md`、`next_steps.md` 與 `travel-vlog-pipeline/SKILL.md`
