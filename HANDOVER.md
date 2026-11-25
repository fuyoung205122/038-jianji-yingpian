# Project Handover

## Project Summary
`038-剪輯影片` 是以本機全域 `ffmpeg-skill`（v4.7.1）與 Python 3 自動化管線為核心的專業旅遊 Vlog 剪輯專案，並已將實戰驗證的 6 階段自動化剪輯流程封裝為專案層級 Skill **`travel-vlog-pipeline`**（`.agents/skills/travel-vlog-pipeline/`）。目前已完成兩大旅遊專案的正式高畫質交付：
1. **《九州之旅》6 日全紀錄 V3 正式版**（441 支素材 / 138.55 GB → `1080p25, CRF 18, -14.2 LUFS`，YouTube QC 0 FAIL，**92 / 100 分**）。
2. **《日本北陸冬之旅》5 日全紀錄 V2 正式版**（791 支素材 / 163.63 GB → `1080p30, CRF 18, -14.02 LUFS`，含 **63 條底部電影級繁中硬字幕燒錄**＋23 個右上地標角標＋4 支 50→30fps `0.6×` 物理慢動作，YouTube QC 0 FAIL，**94 / 100 分**）。

## Completed Work
1. **九州系列交付（1012 單日樣版 → 6 日全紀錄 V1/V2 → V3 正式版，92 / 100 分）**：
   - 掃描 441 支原始 `.mp4`（排除 `00/` `.lrv` 代理檔），光流量化汰除 18 支高抖動片段與 3 支穿幫鏡頭。
   - V3 完成 P0 風鈴隧道去手機裁切（`1984×1116`）、P1 3.6s Cold Open＋漸層標題卡、P2 6 支 0.5× 物理慢動作（50→25fps）＋陰天一級調色＋CRF 18 `medium` 壓製、P3 10 個右上角標＋`.srt`、P4 `-14.2 LUFS` 與 YouTube QC 通過，交付 `E:\adobe\poto\九州之旅_6日全紀錄_正式版_v3.mp4`。
2. **日本北陸 5 日全紀錄（V1 快速審片樣版 89 分 → V2 電影級正式版，94 / 100 分）**：
   - **階段 1（聯絡圖視覺選片）**：掃描 `E:\adobe\poto\日本北陸`（`0205`～`0209`，自動忽略 `LRV`）共 **791 支素材（163.63 GB）** 產出 10 張聯絡圖，逐張親眼核對 5 日實景（名古屋啟程 → 國寶松本城＆惠那峽雪景遊船 → 新穗高雪山纜車＆金澤兼六園雪吊 → 北陸雪原＆熱田神宮＆名花之里冬季燈海＆一蘭拉麵 → 宇治平等院＆臨空城摩天輪＆關西機場）。
   - **階段 2（光流抖動體檢）**：量化篩測 126 支候選鏡頭與 20 支核心 Hero 入點，嚴格保留 `flow_max < 0.65`（開場 3 鏡與片尾 2 鏡皆 `< 0.45`），關鍵移動鏡啟用 `vidstab` 兩段式穩像。
   - **V1 快速審片樣版（CRF 24，89 / 100 分）**：首次導入底部繁中硬字幕燒錄，視覺審片即時發現並修正 `caption.py` 的 ASS `PlayResY=288` 字號座標問題（`44→16pt`、`margin 52→16`、`outline 3→1.5`，達成零斷行 `5.56%` 單行電影比例），交付 `E:\adobe\poto\日本北陸冬之旅_5日全紀錄_樣版_v1.mp4`。
   - **V2 正式高畫質版（P0～P2 全套升級，CRF 18 `medium`，94 / 100 分）**：
     - **P0（視覺純淨度）**：分段審片替換 V1 抓出的 3 支局部遮擋鏡頭（松本城改 `0206-#008@0.8s`＋`#012@2.0s` Castlegram 框景、一蘭拉麵改 `0208-#187@11.2s` 純淨黑碗夾麵、宇治平等院改 `0209-#034@11.5s` 鳳凰堂藍天全景與 `#041@7.0s` 朱紅鐘樓）。
     - **P1（音樂尾音對齊）**：總長精準補齊至 **`240.23 s`**，貼合背景音樂《旅遊合掌村.mp3》（`240.00 s`）完整尾音與 2.5s 自然淡出。
     - **P2（畫質與物理慢動作）**：針對 Day 5（50fps 原片）於 30fps 主軸啟用 **4 支原生 `0.6×` 物理慢動作**（無插幀殘影）、4 支 `vidstab` 穩像、Day 2/3 雪景一級色彩校正、關閉 `--fast` 以 **CRF 18 `medium`** 輸出（`434.8 MB`），兩段式響度 `-14.02 LUFS / -2.39 dBTP`，通過 `check.py --platform youtube --content`（18 PASS / 0 FAIL / 1 WARN）與單幀視覺審片，交付 `E:\adobe\poto\日本北陸冬之旅_5日全紀錄_正式版_v2.mp4`。
3. **專案 Skill `travel-vlog-pipeline` 持續進化（v1.0 → v1.1）**：
   - `build_vlog_master.py` 新增 **底部繁中硬字幕燒錄**（嚴格遵守 `join → caption → audio → loudness → export` 順序、以實測片段長度對齊 SRT、預設電影級 ASS `16pt / margin 16 / outline 1.5`）與自訂 **`slowmo_factor`**（支援 `50→25fps` 的 `0.5×` 與 `50→30fps` 的 `0.6×`）。
   - 修復 `audit_shake.py` 單支錯誤片段缺少 `labels` 鍵值導致列印報錯之問題（改 `r.get('labels', [])`）。

## Current Progress
- 《九州之旅》6 日全紀錄 V3 正式版（92 / 100 分）：**100% 完成並交付（✅ 已驗證）**。
- 《日本北陸冬之旅》5 日全紀錄 V1 樣版（89 / 100 分）與 V2 正式版（94 / 100 分）：**100% 完成並交付（✅ 已驗證）**。
- 專案 Skill `travel-vlog-pipeline`（v1.1，含硬字幕與 `slowmo_factor`）：**100% 完成並實戰驗證（✅ 已驗證）**。
- Git 版本提交：尚未 commit（目前 `.gitignore`、`architecture.md`、`HANDOVER.md`、`progress.md`、`changelog.md`、`next_steps.md` 已修改，`.agents/` 與 `src/` 待納入首次完整提交）。

## Next Steps
1. **確認《日本北陸冬之旅》V2 正式版觀影回饋**：播放 [日本北陸冬之旅_5日全紀錄_正式版_v2.mp4](file:///E:/adobe/poto/日本北陸冬之旅_5日全紀錄_正式版_v2.mp4) 確認畫面、字幕文案與音樂收尾，確認滿意即可上傳 YouTube（外掛字幕可搭配 `日本北陸冬之旅_5日全紀錄_正式版_v2.srt`）。
2. **提交 Git Commit 留存里程碑**：檢視 `git status`，將 `.agents/skills/travel-vlog-pipeline/`、`src/`（含九州 V1–V3 與北陸 V1–V2 分鏡）、`architecture.md` 與更新後的交接文件提交為正式版本紀錄（`work/` 已由 `.gitignore` 排除）。
3. **（選用）清理 `work/` 大型中繼檔**：兩大專案（九州 + 北陸）之 `work/` 暫存中繼檔佔用較大磁碟空間；若確認無需局部重跑，可清空 `work/`（保留 `src/` 分鏡 JSON 與 `.agents/skills/` 即可隨時重建）。
4. **（選用）製作下一趟旅遊影片或環境維護**：
   - 剪輯新旅遊資料夾時直接套用 `.agents/skills/travel-vlog-pipeline/SKILL.md`（若要燒錄硬字幕在分鏡加上 `burn_subtitles` 即可）。
   - 視需要執行 `winget upgrade Gyan.FFmpeg` 升級至 8.1.2+（修復 `CVE-2026-8461`）；若未來需語音／歌詞自動辨識再安裝 `faster-whisper`。

## Key Decisions
- **混合幀率對齊與物理慢動作（北陸專案）**：Day 1–4 為 `29.97 fps`（佔 81%）、Day 5 為 `50.0 fps`，主軸統一採 **30 fps CFR** 確保主體無頓挫，同時讓 Day 5 以 `slowmo_factor: 0.6`（`50 × 0.6 = 30 fps`）達成 1:1 原生物理慢動作零殘影；全 50fps 專案（如九州）則維持 25 fps + `0.5×`。
- **硬字幕燒錄鏈順序與 ASS 座標規範**：遵循 `ffmpeg-skill` 標準管線順序 `join → caption → audio → loudness → export`（在 1080p 主檔燒錄、確保 `loudness` 為最終音訊步驟）；`caption.py` 採用 `PlayResY=288` 座標系，務必設 `font_size: 16`、`margin: 16`、`outline: 1.5`、`shadow: 1`、`emoji: none`，避免字體過大與 libass 掉 emoji 警告。
- **景點標示據實原則**：一律以視覺聯絡圖實拍景物為準（如北陸背景音樂雖名《旅遊合掌村.mp3》，但實拍無合掌屋，故字幕與角標均據實標註松本城、惠那峽、新穗高、兼六園、熱田神宮、名花之里、宇治平等院、臨空城，絕不虛構地名）。
- **兩階段樣版→正式版迭代＋非破壞性原則**：先出 `CRF 24 --fast` 審片抓出構圖與排版缺陷，再出 `CRF 18 medium` 正式版；所有運算在 `work/` 執行，僅最後複製成品至 `E:\adobe\poto\`，絕不觸動原始素材資料夾。

## Technical Architecture
- **專案 Skill**：`.agents/skills/travel-vlog-pipeline/`（v1.1，Antigravity Workspace Skill 自動載入）
- **底層影音工具鏈**：全域 `C:\Users\Administrator\.gemini\config\skills\ffmpeg-skill`（v4.7.1，FFmpeg 8.1.1，嚴禁直接呼叫 raw `ffmpeg`/`ffprobe`）
- **執行環境**：Windows + PowerShell + Python 3.12.10 + Pillow 12.2.0（繁中字型：`C:\Windows\Fonts\msjhbd.ttc` / `Microsoft JhengHei`）
- **自動化 6 階段管線**：
  ```text
  scan_sheets.py (聯絡圖選片)
    ──► audit_shake.py (光流抖動量化防暈眩)
    ──► storyboard.json (Cold Open / 標題 / 分鏡 / slowmo_factor / 調色 / 地標 / 底部字幕)
    ──► build_vlog_master.py (切段→裁切→慢動作→vidstab→右上角標→日合併調色→換幕0.5s淡入淡出→SRT與caption硬字幕燒錄→混音→兩段式-14 LUFS→YouTube匯出→Look審片→check.py QC)
  ```

## Important Files
- **最新交付成品（外部目錄 `E:\adobe\poto\`）**：
  - `E:\adobe\poto\日本北陸冬之旅_5日全紀錄_正式版_v2.mp4`（北陸 V2 高畫質正式版，434.8 MB，94/100）
  - `E:\adobe\poto\日本北陸冬之旅_5日全紀錄_正式版_v2_preview.png`、`..._v2.srt`
  - `E:\adobe\poto\日本北陸冬之旅_5日全紀錄_樣版_v1.mp4`（北陸 V1 快速審片樣版，188.3 MB）
  - `E:\adobe\poto\九州之旅_6日全紀錄_正式版_v3.mp4`（九州 V3 高畫質正式版，312.84 MB，92/100）
  - `E:\adobe\poto\九州之旅_6日全紀錄_正式版_v3_preview.png`、`..._v3.srt`
- **專案層級 Skill（v1.1）**：
  - `.agents/skills/travel-vlog-pipeline/SKILL.md`
  - `.agents/skills/travel-vlog-pipeline/scripts/scan_sheets.py`
  - `.agents/skills/travel-vlog-pipeline/scripts/audit_shake.py`
  - `.agents/skills/travel-vlog-pipeline/scripts/build_vlog_master.py`
  - `.agents/skills/travel-vlog-pipeline/examples/storyboard.example.json`
  - `.agents/skills/travel-vlog-pipeline/references/qc_and_rubric.md`
- **專案分鏡設定檔**：
  - `src/storyboard_hokuriku_v2.json`、`src/storyboard_hokuriku_v1.json`（北陸 V2 正式版 / V1 樣版）
  - `src/storyboard_trip6d_v3.json`、`src/build_trip_vlog_v3.py`（九州 V3 正式版）
- **專案管理文件**：`HANDOVER.md`、`progress.md`、`changelog.md`、`next_steps.md`、`architecture.md`

## Known Issues
- **同日不可重複 `index` 鍵值**：`build_vlog_master.py` 與 `audit_shake.py` 以 `d{day}_{index:03d}` 命名中繼檔，若同一天分鏡放進兩段相同 `index` 會產生檔名碰撞（實務上每支素材單日僅選 1 段最精華窗口即可避免）。
- **`caption.py` ASS 單位陷阱**：`--font-size` 與 `--margin` 均為 `PlayResY=288` 單位（非 1080p 像素），不可誤設 `44`/`52`，建議固定使用 `16`/`16`（已更新為 `build_vlog_master.py` 預設值）。
- **無本機語音辨識引擎**：本機尚未安裝 `faster-whisper`／`parakeet`，若未來需自動聽寫歌曲歌詞或人聲旁白，需先請使用者提供文字稿或授權安裝 `faster-whisper`。
- **沙盒外部寫入與磁碟空間**：`E:\adobe\poto\` 需於最後複製步驟單獨使用 `BypassSandbox: true`；`work/` 保留了九州與北陸多輪中繼檔（已 gitignored），確認無需重跑後建議清理釋放空間。
- **FFmpeg 安全建議**：本機 `ffmpeg 8.1.1` 低於修復 MagicYUV `CVE-2026-8461` 的 `8.1.2`，建議視需要執行 `winget upgrade Gyan.FFmpeg`。

## Continuation Prompt
```text
早安，這是長期專案「038-剪輯影片」。請先閱讀 HANDOVER.md 與 progress.md 了解最新全貌，再查看 next_steps.md 告訴我今天的第一件任務。本專案已完成《九州之旅》V3（92/100分）與《日本北陸冬之旅》V2（94/100分，含底部電影級繁中硬字幕燒錄與 0.6× 原生物理慢動作）兩部高畫質正式版，並將整套標準流程維護於專案 Skill「.agents/skills/travel-vlog-pipeline/SKILL.md」（v1.1，依賴全域 ffmpeg-skill）。後續無論是要提交 Git、清理中繼檔、微調既有影片，或剪輯新的旅遊素材資料夾，請優先載入並遵循該專案 Skill。
```
