---
name: travel-vlog-pipeline
description: >-
  End-to-end professional YouTube travel Vlog production pipeline for multi-day
  or large footage folders (dozens to hundreds of clips) using local ffmpeg-skill.
  Use when the user asks to turn raw travel videos and a music track into a
  music-synced YouTube 1080p Vlog with visual contact-sheet curation,
  optical-flow shake auditing, Cold Open hook, 0.5x native slow-motion,
  color matching, minimalist location corner tags, SRT export, -14 LUFS
  loudness normalization, automated YouTube QC, and 100-point rubric review.
---

# Travel Vlog Master Pipeline (`travel-vlog-pipeline`)

將大量旅遊原始影片（單日或多日數百支素材）與一首背景音樂，透過本機 `ffmpeg-skill` 非破壞性工具鏈，剪輯為符合 YouTube 1080p 交付標準的專業旅遊 Vlog（樣版快速迭代 → 90+ 分正式高畫質版）。

> **前置依賴**：需已安裝全域 `ffmpeg-skill`（預設位置 `C:\Users\Administrator\.gemini\config\skills\ffmpeg-skill\scripts`）、Python 3.10+、FFmpeg 6.1+ 與 Pillow (`PIL`)。**所有影音處理嚴禁直接呼叫 raw `ffmpeg`/`ffprobe`，一律透過 `ffmpeg-skill` 腳本執行。**

---

## 核心工作流（6 階段）

### 階段 1：素材體檢與聯絡圖視覺選片（絕不盲剪）
1. 掃描目標素材目錄（自動排除相機 `.lrv` 代理檔），並量測背景音樂長度與節拍能量（`scenes.py <music> --beats --json-brief`）。
2. 執行聯絡圖產生腳本 [scan_sheets.py](./scripts/scan_sheets.py)：
   ```bash
   python .agents/skills/travel-vlog-pipeline/scripts/scan_sheets.py \
     --source "<素材根目錄>" \
     --work "<工作目錄>"
   ```
3. **必須親眼檢視** 產出的每一張聯絡圖（`sheets/*.png`），剔除黑屏、牆角、地面、手指／自拍桿遮擋與重複片段，依旅遊天數或時間斷層（>30 分鐘）分幕，每幕挑選 **Hero（大景）／Context（環境）／Detail（特寫）** 鏡頭（目標片比約 10:1～15:1）。

### 階段 2：光流抖動量化體檢（防暈眩守門）
1. 靜態縮圖看不出走路手震！在建立粗剪或篩選候選片段時，執行 [audit_shake.py](./scripts/audit_shake.py) 使用 `scenes.py --shots` 量化每支候選鏡頭的光流數值 `flow_max`：
   ```bash
   python .agents/skills/travel-vlog-pipeline/scripts/audit_shake.py \
     --manifest "<work>/trip_manifest.json" \
     --storyboard "<storyboard.json>" \
     --work "<work>"
   ```
2. **穩定度門檻**：
   - `flow_max < 0.65`：平穩合格，直接保留（開場前 3 鏡與片尾最後 2 鏡強制要求 `< 0.45`）。
   - `0.65 <= flow_max < 0.85`：若為不可取代的 Hero 鏡頭，於分鏡中標記 `"stabilize": true`（兩段式 vidstab 穩像）。
   - `flow_max >= 0.85`：堅決淘汰，改以同天實測平穩的備選鏡頭替換。

### 階段 3：編排分鏡 JSON（精準對齊音樂長度）
參考範本 [storyboard.example.json](./examples/storyboard.example.json) 建立專案分鏡，務必遵守以下規則：
- **長度公式**：
  $$\text{總長} = \text{Cold Open} + \text{標題卡(3s)} + \sum(\text{各幕淨長}) - (\text{轉場數} \times 0.5\text{s}) \approx \text{音樂長度}$$
- **P0 穿幫修復**：局部角落有手機／雜物入鏡的絕美鏡頭，先用 `look.py --tiles 4x3` 確認安全範圍，再於該鏡頭加入 `"crop": {"x", "y", "width", "height"}`（需為偶數且維持 16:9）。
- **P1 黃金開場鉤子（Cold Open）**：開頭放 3 支 1.2 秒最震撼大景（`cold_open`）硬切快閃，再以 `0.5s fade` 接 3 秒繁中標題卡。
- **P2 質感強化**：
  - 50 fps 原片輸出 25 fps（完美 2:1 整除）時設 `"slowmo": true`（預設 `"slowmo_factor": 0.5`）；若為混合幀率（如 Day 1–4 為 29.97 fps、Day 5 為 50 fps）統一輸出 30 fps，對 50 fps 段落設 `"slowmo": true, "slowmo_factor": 0.6`（`50 × 0.6 = 30 fps` 完美 1:1 物理慢動作無殘影）。
  - 陰天／雪天偏灰的段落設 `"color_grade": {"exposure": 0.05, "contrast": 1.06, "saturation": 1.08}` 做自然一級色彩配對（夜景段落避免拉亮以保純黑對比）。
- **P3 資訊、地標角標與硬字幕燒錄**：
  - 於各主要景點首鏡加 `"location": "地區 · 景點名"`（右上角極簡半透明角標）與 `"subtitle": "旅程解說字幕"`（同步寫入 `.srt`）。
  - 若使用者要求**將字幕燒錄進影片畫面**，於分鏡頂層加入 `"burn_subtitles": {"enabled": true, "font": "Microsoft JhengHei", "fonts_dir": "C:\\Windows\\Fonts", "font_size": 16, "margin": 16, "outline": 1.5, "shadow": 1, "animate": "fade"}`（⚠️ `caption.py` 採用 ASS `PlayResY=288` 座標系，務必使用 `16 / 16 / 1.5` 單行電影比例且字幕內不含 emoji，並嚴格於 `join → caption → audio → loudness → export` 順序執行）。
- **兩階段畫質策略**：初版樣版設 `"export_crf": 24, "export_fast": true` 快速審片；正式版改 `"export_crf": 18, "export_fast": false`（標準 `medium` preset）。

### 階段 4：執行自動化建置管線
執行 [build_vlog_master.py](./scripts/build_vlog_master.py)（全中繼與輸出先寫於工作區內完成驗證）：
```bash
python .agents/skills/travel-vlog-pipeline/scripts/build_vlog_master.py \
  --manifest "<work>/trip_manifest.json" \
  --storyboard "<storyboard.json>" \
  --work "<work>/build"
```
管線將依序完成：`Cold Open` → `標題卡` → `55± 鏡頭擷取/裁切/慢動作/穩像/地標角標` → `每日硬切合併 + 陰天調色` → `換幕 0.5s 淡入淡出總合併` → `原音 -20 dB + 音樂 -2 dB 混音與淡出` → `兩段式 EBU R128 -14 LUFS 標準化` → `YouTube 輸出` → `SRT 產出` → `check.py --platform youtube --content` → `look.py 總覽圖與重點單幀`。

### 階段 5：品質驗證與視覺審片（不可省略）
1. 檢查 `build_report.json` 中 `check.ok == true`、`check.failed == 0`（確認 `-14 ± 1 LUFS`、`True Peak ≤ -1 dBTP`、`0% black`、`0 flashes`、`0 dropouts`、`yuv420p bt709`）。
2. **必須親眼檢視** 12 格預覽聯絡圖（`*_preview.png`）與重點單幀（開場 0.6s、標題卡、P0 裁切鏡頭、右上地標鏡頭），確認無缺字（豆腐字）、無穿幫、無黑邊。
3. 確認全部驗證通過後，才將最終 `.mp4`、`_preview.png` 與 `.srt` 複製交付至使用者指定目錄（**絕不寫入或覆寫原始素材目錄**）。

### 階段 6：100 分制專業評分與逆向稽核
交付報告須依照 [qc_and_rubric.md](./references/qc_and_rubric.md) 進行誠實的 100 分制評分與逆向工程稽核（低於 90 分須列出 P0～P3 具體改善優先順序），並附上 `ffmpeg-skill` 標準摘要欄位（`Done` / `Steps` / `Check` / `Look` / `Notes`）。
