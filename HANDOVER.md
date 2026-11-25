# Project Handover

## Project Summary
`038-剪輯影片` 是以本機全域 `ffmpeg-skill`（v4.7.1）與 Python 3 自動化腳本為核心的專業旅遊／生活 Vlog 剪輯專案。目前已完成《九州之旅》單日（1012）與 6 日全紀錄（V3 正式版 92/100 分，含單層硬字幕版與無損軟字幕版）、《日本北陸冬之旅》V2 正式版，以及 **《2020 生活紀事・四季家庭精選》（`D:\素材\2020`，491 支素材 / 61.8 GB，93 / 100 分）** 的完整製作與交付，並維護專案層級 Skill **`travel-vlog-pipeline`**。

## Completed Work
1. **九州 1012 單日五幕精選樣版**：掃描 128 支素材建立 5 張視覺聯絡圖，篩選 47 支精華，交付 `E:\adobe\poto\九州之旅_1012_樣版.mp4`。
2. **九州 6 日全紀錄（V1 → V2 穩定進化版）**：掃描 `1011`～`1016` 全 441 支正式 `.mp4`（自動排除 `00/` 內 `.lrv` 代理檔），透過 `scenes.py --shots` 量化光流抖動並篩測 63 支備選，全面替換 18 支高抖動鏡頭及 3 支手機／手臂穿幫鏡頭，搭配 2 支 `stabilize.py` 光學防手震。
3. **九州 6 日全紀錄 V3 正式版（P0～P4 全套升級，92 / 100 分）**：
   - P0：`crop.py` 精準裁切風鈴隧道（`1984×1116`）消除左下角手機穿幫。
   - P1：新增 3.6 秒高光開場鉤子（Cold Open）接 0.5s fade 進入 3 秒「九州之旅」漸層標題卡。
   - P2：6 支 50→25 fps 原生 0.5× 物理慢動作、Day 4／Day 6 陰天一級色彩校正、CRF 18 `medium` 正式高畫質輸出。
   - P3：10 個右上角極簡半透明繁中地標角標（`msjhbd.ttc`）＋ `.srt` 字幕檔。
   - P4：`-14.2 LUFS / -1.6~-1.7 dBTP` 兩段式 EBU R128 標準化與 YouTube QC 驗證通過。
4. **V3 字幕版本交付與重疊修復**：
   - **無損軟字幕版**：`E:\adobe\poto\九州之旅_6日全紀錄_正式版_v3_含字幕.mp4`（`caption.py --mode mux`, `mov_text`, `zho`, 18/18 PASS / 0 WARN）。
   - **單層大字硬字幕＋右上地標正式版**：`E:\adobe\poto\九州之旅_6日全紀錄_正式版_v3_硬字幕.mp4`（23 句 Day 1–6 繁中旅程淡入淡出硬字幕 `size 22`，移除重複預設軟字幕軌徹底修復雙層重疊，經 10.8s／81.0s 單幀審片確認零換行、零重疊）。
5. **專案層級 Skill 封裝與升級（`travel-vlog-pipeline`）**：建立 `.agents/skills/travel-vlog-pipeline/`（含 `SKILL.md`、3 支參數化腳本、`examples/storyboard.example.json`、`references/qc_and_rubric.md`），後續並為 `build_vlog_master.py` 補齊 `--resume` 斷點續傳與單鏡頭章節相容修正。
6. **2020 生活紀事・四季家庭精選正式版（93 / 100 分）**：新增 `src/scan_2020_sheets.py` 遞迴掃描 `D:\素材\2020`（20 個子資料夾 / 491 支素材 / 61.8 GB），選用 CC BY 4.0 配樂 *Porch Swing Days - slower*（3:36.3），經光流篩測精選 58 支穩定鏡頭（含 240→30fps 0.25× 海灘躍起超慢動作、14 支穩像、28 個右上月份地標角標、52 句單行硬字幕），通過 YouTube QC 0 FAIL（`-14.04 LUFS / -1.77 dBTP`）並交付 `E:\adobe\poto\2020生活紀事_四季精選_正式版.mp4`。

## Current Progress
- 九州 6 日全紀錄 V3 正式版（含單層大字硬字幕版與軟字幕版）製作、審片與交付：**100% 完成（✅ 已驗證）**。
- 2020 生活紀事・四季家庭精選正式版製作、審片與交付：**100% 完成（✅ 已驗證）**。
- 專案層級 Skill `travel-vlog-pipeline` 建置、升級與避坑知識沉澱：**100% 完成（✅ 已驗證）**。
- Git 版本紀錄：已同步提交最新腳本、分鏡、Skill 與交接文件。

## Next Steps
1. **確認最新成片並準備發布**：檢視 `E:\adobe\poto\2020生活紀事_四季精選_正式版.mp4`（3:34.4，93/100 分，單層 52 句繁中硬字幕＋右上月份地標）與 `E:\adobe\poto\九州之旅_6日全紀錄_正式版_v3_硬字幕.mp4`。如需調整《2020 生活紀事》台詞或更換備選配樂（`work/life2020/music/Windswept.mp3` 或 `Life_of_Riley.mp3`），修改 `src/storyboard_life2020_v1.json` 搭配 `--resume` 即可快速重產。
2. **套用 `travel-vlog-pipeline` 製作下一支影片**：未來處理 `D:\素材\2021` 或其他旅遊／生活素材資料夾時，直接依 `.agents/skills/travel-vlog-pipeline/SKILL.md`（多層年月目錄可搭配 `src/scan_2020_sheets.py`）執行標準 6 階段管線。
3. **（選用）空間清理與工具更新**：確認不需中繼檔後可清空 `work/`；視需要執行 `winget upgrade Gyan.FFmpeg` 升級至 8.1.2+。

## Key Decisions
- **硬字幕與軟字幕分離交付**：燒入硬字幕（`--mode burn`）的檔案絕不再同時 `--mode mux --default-track` 內封軟字幕，避免播放器疊加雙層重疊字；需 CC 軟字幕則另存無損封裝版。
- **50 fps → 25 fps 整除轉換**：避免 30 fps 掉幀頓挫，並讓 6 支核心大景得以做出物理無殘影 0.5× 慢動作。
- **同幕硬切、換幕 0.5 秒淡入淡出**：避免視覺疲勞，維持電影敘事流暢度。
- **非破壞性＋最小化沙盒外執行**：所有中繼檔與驗證皆於專案 `work/` 內完成，僅最後複製驗證完畢之成品至 `E:\adobe\poto\`。

## Technical Architecture
- **專案 Skill**：`.agents/skills/travel-vlog-pipeline/`（Workspace-level Skill，Antigravity 自動優先載入）
- **底層影音工具鏈**：全域 `C:\Users\Administrator\.gemini\config\skills\ffmpeg-skill`（v4.7.1，FFmpeg 8.1.1）
- **執行環境**：Windows + PowerShell + Python 3.12.10 + Pillow 12.2.0
- **管線結構**：`scan_sheets.py` → `audit_shake.py` → `storyboard.json` → `build_vlog_master.py` →（選用）`caption.py --mode burn` 或 `--mode mux`

## Important Files
- **最終交付成品（`E:\adobe\poto\`）**：
  - `2020生活紀事_四季精選_正式版.mp4`（93/100 分：3:34.4、52 句單層繁中硬字幕＋28 個右上月份地標、`-14.04 LUFS / -1.77 dBTP`、401.3 MB）
  - `2020生活紀事_四季精選_正式版_preview.png`、`2020生活紀事_四季精選_subtitles.srt`
  - `九州之旅_6日全紀錄_正式版_v3_硬字幕.mp4`（推薦九州最終版：單層大字 23 句旅程硬字幕＋10 個右上地標角標，292.73 MB）
  - `九州之旅_6日全紀錄_正式版_v3_含字幕.mp4`（無損內封軟字幕版，18/18 PASS / 0 WARN）
- **專案層級 Skill**：`.agents/skills/travel-vlog-pipeline/SKILL.md`、`scripts/`（含支援 `--resume` 與單鏡頭章節之 `build_vlog_master.py`）、`examples/`、`references/qc_and_rubric.md`
- **專案實作與分鏡**：`src/scan_2020_sheets.py`、`src/storyboard_life2020_v1.json`、`src/storyboard_trip6d_v3.json`、`src/storyboard_hokuriku_v2.json`
- **專案管理文件**：`architecture.md`、`progress.md`、`changelog.md`、`next_steps.md`、`HANDOVER.md`

## Known Issues
- **V3 開場 0.6s Hook 極左下邊緣**：`1012-#029` 在 Cold Open 0.6s 處左下極邊緣仍殘留極微細藍邊（正片 37.5s 已 100% 乾淨），如需調整可微調 `cold_open[0].crop.x` 至 `792` 重跑。
- **沙盒外部寫入限制**：`E:\adobe\poto\` 位於工作區外，需先於工作區 `work/` 完成建置與驗證，再單獨複製交付。
- **FFmpeg 版本安全提示**：本機 `ffmpeg 8.1.1` 低於修復 MagicYUV `CVE-2026-8461` 的 `8.1.2`，可視需要升級。
- **工作目錄體積**：`work/` 保留今日多輪中繼檔（已 gitignored），確認無須重跑後可清理。

## Continuation Prompt
```text
早安，這是長期專案「038-剪輯影片」。請先閱讀 HANDOVER.md 與 progress.md 了解最新進度，再查看 next_steps.md 告訴我今天的第一件任務。本專案已完成《九州之旅》V3、《日本北陸冬之旅》V2 與《2020 生活紀事・四季家庭精選》（93/100 分）正式版交付，並維護專案層級 Skill「.agents/skills/travel-vlog-pipeline/SKILL.md」（依賴全域 ffmpeg-skill，且 build_vlog_master.py 已支援 --resume 與單鏡頭章節）；處理 4K/2.7K 素材建議使用 --workers 1 避免併發記憶體上限。
```
