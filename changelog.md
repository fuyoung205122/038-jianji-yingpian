# 變更紀錄 (Changelog)

## [2026-11-25]
- Initial Commit (`b87beba`): 建立專案結構與核心規範文件
- 環境建置：安裝全域技能 `ffmpeg-skill` v4.7.1（MIT License）至 `C:\Users\Administrator\.gemini\config\skills\ffmpeg-skill`，並驗證 Python 3.12.10 與 FFmpeg 8.1.1 環境
- 架構更新：更新 `architecture.md` 定案 `ffmpeg-skill`＋Python 自動化五幕／多日旅遊 Vlog 管線；於 `.gitignore` 新增 `work/` 排除大型中繼檔
- 剪輯產出（1012 單日樣版）：新增 `src/make_contact_sheets.py`、`src/storyboard_act5.json`、`src/build_vlog.py`，輸出 `E:\adobe\poto\九州之旅_1012_樣版.mp4`（47 支精選，2:56，-14.2 LUFS）
- 剪輯產出（6 日全紀錄 V1 → V2）：新增 `src/make_trip_sheets.py`、`src/build_trip_vlog.py`、`src/audit_shake.py`、`src/screen_stable_candidates.py`、`src/build_trip_vlog_v2.py`；透過光流實測淘汰全片 18 支高抖動鏡頭並導入 `stabilize.py`，交付 `九州之旅_全紀錄_樣版.mp4` 與 `九州之旅_全紀錄_樣版_v2.mp4`
- 剪輯產出（6 日全紀錄 V3 正式版）：新增 `src/storyboard_trip6d_v3.json`、`src/build_trip_vlog_v3.py`，完成 P0 風鈴去手機裁切、P1 3.6s Cold Open、P2 6 支 0.5× 物理慢動作＋陰天調色＋CRF 18 `medium` 正式壓製、P3 10 個右上地標角標＋`.srt` 字幕，交付 `E:\adobe\poto\九州之旅_6日全紀錄_正式版_v3.mp4`（專業複評 92 / 100 分）
- 專案 Skill 封裝：建立 `.agents/skills/travel-vlog-pipeline/`（含 `SKILL.md`、參數化 `scripts/`、`examples/storyboard.example.json`、`references/qc_and_rubric.md`），並完成編譯與 CLI 驗證
- 字幕版本交付與修復：新增無損內封軟字幕版 `九州之旅_6日全紀錄_正式版_v3_含字幕.mp4`（18/18 PASS, 0 WARN）與單層大字旅程硬字幕＋右上地標版 `九州之旅_6日全紀錄_正式版_v3_硬字幕.mp4`（23 句 `size 22` 單行淡入淡出硬字幕，移除預設軟字幕軌徹底修復播放器雙層重疊問題，並將此避坑原則同步寫入 Skill 參考文件）
- 專案交接：更新 `progress.md`、`changelog.md`、`next_steps.md` 與 `HANDOVER.md`
- 管線強化：`build_vlog_master.py` 新增 `--resume` 斷點續傳（避免 4K 併發 OOM 後重頭壓製）與單鏡頭章節自動改走 `fit.py` 相容修正
- 剪輯產出（2020 生活紀事四季家庭精選）：新增 `src/scan_2020_sheets.py`（遞迴掃描多層年月資料夾並於聯絡圖標註方向／幀率／靜音）與 `src/storyboard_life2020_v1.json`；掃描 `D:\素材\2020` 共 491 支素材、選用 CC BY 4.0 配樂 *Porch Swing Days - slower*（3:36.3）、光流篩選 58 支穩定鏡頭（含 240→30fps 0.25× 海灘躍起超慢動作與 52 句單行硬字幕），並以無損複製校正 True Peak 至 `-14.04 LUFS / -1.77 dBTP`（YouTube QC 0 FAIL，93 / 100 分），交付 `E:\adobe\poto\2020生活紀事_四季精選_正式版.mp4`
