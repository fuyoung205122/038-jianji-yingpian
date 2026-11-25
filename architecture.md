# 系統架構文件 (Architecture)

> 專案名稱：038-剪輯影片  
> 建立日期：2026-11-25  
> 最後更新：2026-11-25  
> 狀態：已定案（方案 B：五幕敘事精選樣版）

## 1. 專案目標
將 `E:\adobe\poto\日本九州\1012` 中的 128 支原始影片（2752×1530, 50 fps, 總長 65 分 13 秒）與背景音樂 `麥田快門.mp3`（2 分 56 秒），剪輯為一支符合 YouTube 1080p 規格的旅遊 Vlog 樣版：
- **輸出規格**：1920×1080（16:9 滿版裁切，消除原片 1.80:1 微差）、25 fps（與原片 50 fps 2:1 整除無頓挫）、H.264 SDR (`yuv420p`, BT.709 TV Range)、AAC 48 kHz 立體聲。
- **敘事與節奏**：採「方案 B — 五幕敘事精選」架構，先透過聯絡圖視覺篩選 35～48 支高光鏡頭，依時間軸分為五幕（清晨、上午、午間、午後、傍晚/晚間），對應《麥田快門》能量曲線（42.5～70.5 s 高潮段）編排呼吸節奏；同幕硬切、換幕採用 0.5 秒淡入淡出轉場。
- **開頭標題卡**：3 秒 1920×1080 繁體中文「九州之旅」。
- **音訊與響度**：背景音樂《麥田快門.mp3》為主軸（視實測環境音品質決定是否混入微弱氛圍音），最終標準化至 **-14 LUFS**（True Peak ≤ -1 dBTP）。
- **交付輸出與驗證**：輸出至 `E:\adobe\poto\九州之旅_1012_樣版.mp4`，並執行 `check.py --platform youtube` 規格檢查與 `look.py` 預覽聯絡圖視覺審片。

## 2. 技術選型
- **核心影音工具鏈**：全域 `ffmpeg-skill`（v4.7.1，底層 Python 3.12 + FFmpeg 8.1.1），全程採用非破壞性處理，絕不覆寫原始素材。
- **專案編排腳本**：Python 3（位於 `src/`），用於管理素材分群、聯絡圖彙整、五幕分鏡清單（JSON）與呼叫 `ffmpeg-skill` 管線，確保後續從「樣版（`--fast`）」升級為「高畫質正式版」時可一鍵重跑。
- **版本控制**：Git（大型中繼影音與暫存檔由 `.gitignore` 排除，存於本機暫存工作目錄）。

## 3. 處理管線架構
```text
[128 支原始素材] ──► (1) 五幕時間分群 + look.py 聯絡圖視覺選片 (35~48 支)
                          │
                          ▼
[開頭 3 秒標題卡] ──► (2) background.py + overlay.py (NotoSansTC 繁中字型)
                          │
                          ▼
[五幕精華片段]   ──► (3) cut.py / fit.py 擷取指定長度與 1920x1080@25fps 統一規格
                          │
                          ▼
[串接與轉場]     ──► (4) join.py (幕內硬切 / 幕間與片頭 0.5s fade 轉場)
                          │
                          ▼
[混音與響度]     ──► (5) audio.py (加入麥田快門.mp3 + 淡出) ──► loudness.py (-14 LUFS)
                          │
                          ▼
[輸出與 QC]      ──► (6) export.py (--preset youtube --fast) ──► check.py + look.py 審片
```

## 4. 目錄架構
```text
038-剪輯影片/
├── .agents/skills/travel-vlog-pipeline/  # 專案層級 Skill（旅遊 Vlog 90+ 分自動化剪輯流程）
├── src/                    # 專案自動化編排腳本與分鏡設定
├── docs/                   # 影視後期方法論與剪輯規格文件
├── tests/                  # 驗證腳本
├── work/                   # (gitignored) 中繼檔與聯絡圖暫存目錄
├── .gitignore              # Git 忽略清單
├── architecture.md         # 本文件：系統架構與技術選型
├── implementation_plan.md  # 開發階段劃分與風險評估
├── progress.md             # 專案進度追蹤
├── changelog.md            # 版本與變更紀錄
└── next_steps.md           # 下一步行動清單
```

## 5. 風險控制
- **原檔保護**：所有腳本嚴禁寫入 `E:\adobe\poto\日本九州\1012` 目錄，中繼檔放置於專案 `work/` 目錄，成品輸出至 `E:\adobe\poto\`。
- **Full Range 色彩轉換**：透過 `export.py --preset youtube` 轉為標準 `yuv420p` BT.709，並以 `check.py` 驗證色彩與響度。
- **CJK 字型防亂碼**：顯式指定 `C:\Windows\Fonts\NotoSansTC-VF.ttf` 或 `msjhbd.ttc`，並以 `look.py` 實際查看標題卡影格。
