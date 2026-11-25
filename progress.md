# 專案進度追蹤 (Progress)

> 專案名稱：038-剪輯影片  
> 最後更新：2026-11-25

## 目前狀態
已完成兩大旅遊長片專案的電影級高畫質正式版製作與交付：
1. **《九州之旅》6 日全紀錄 V3 正式版（92 / 100 分）** — 441 支素材（138.55 GB），`1080p25, CRF 18, -14.2 LUFS`。
2. **《日本北陸冬之旅》5 日全紀錄 V2 正式版（94 / 100 分）** — 791 支素材（163.63 GB），`1080p30, CRF 18, -14.02 LUFS`，含 **63 條底部繁中電影級硬字幕燒錄**、23 個右上地標角標、4 支 50→30fps `0.6×` 原生物理慢動作與 P0～P2 全套升級。

同時已將最新實戰流程升級封裝於專案層級 Skill `travel-vlog-pipeline`（v1.1，`.agents/skills/travel-vlog-pipeline/`）。

## 已完成項目
- [x] 初始化 Git 版本控制（Initial Commit `b87beba`）與標準目錄架構
- [x] 安裝全域 `ffmpeg-skill`（v4.7.1）並驗證本機 Python 3.12.10、FFmpeg 8.1.1、Pillow 12.2.0 環境
- [x] 更新 `architecture.md` 定案自動化剪輯管線架構，並將 `work/` 加入 `.gitignore`
- [x] **九州 1012 單日樣版 & 6 日全紀錄 V1/V2 → V3 正式版（92 / 100 分）**：交付 `E:\adobe\poto\九州之旅_6日全紀錄_正式版_v3.mp4`、`_preview.png`、`.srt`
- [x] **建立並升級專案層級 Skill `travel-vlog-pipeline`（v1.0 → v1.1）**：
  - 建立 `SKILL.md`、`references/qc_and_rubric.md`、`examples/storyboard.example.json` 與 `scan_sheets.py`、`audit_shake.py`、`build_vlog_master.py`
  - v1.1 升級：`build_vlog_master.py` 新增 **底部硬字幕燒錄（`caption.py --mode burn`，PlayResY=288 單行電影字號 `16pt / margin 16 / outline 1.5`）** 與自訂 **`slowmo_factor`**（支援 50→30fps `0.6×` 物理慢動作）；修復 `audit_shake.py` 錯誤列印鍵值
- [x] **日本北陸 5 日全紀錄 V1 快速審片樣版（89 / 100 分）**：
  - 掃描 `E:\adobe\poto\日本北陸`（`0205`～`0209`，排除 `LRV`）791 支素材產出 10 張聯絡圖並逐張審閱
  - 執行 126 支候選鏡頭＋20 支核心 Hero 窗口之光流穩定度量化體檢，篩選 70 支平穩鏡頭
  - 視覺審片即時修正 ASS 硬字幕字號與邊距，交付 `E:\adobe\poto\日本北陸冬之旅_5日全紀錄_樣版_v1.mp4`（18 PASS / 0 FAIL）
- [x] **日本北陸 5 日全紀錄 V2 正式版（P0～P2 全套升級，94 / 100 分）**：
  - P0：分段審片替換松本城、一蘭拉麵、宇治平等院 3 支局部遮擋鏡頭並單幀確認純淨無穿幫
  - P1：總長精準對齊 **`240.23 s`**，完整貼合背景音樂《旅遊合掌村.mp3》（`240.00 s`）尾音
  - P2：Day 5（50fps）新增 4 支 `0.6×` 物理慢動作、4 支 `vidstab` 穩像、Day 2/3 雪天一級調色、正式版 `CRF 18` `medium` 壓製（`434.8 MB`）
  - 63 條底部硬字幕（零斷行、零缺字）＋23 個右上地標角標＋`-14.02 LUFS / -2.39 dBTP`＋YouTube QC 18 PASS / 0 FAIL
  - 交付：`E:\adobe\poto\日本北陸冬之旅_5日全紀錄_正式版_v2.mp4`、`_preview.png`、`.srt`

## 待處理項目
- [ ] 使用者檢視《日本北陸冬之旅》V2 正式版與《九州之旅》V3 正式版後準備上傳 YouTube
- [ ] 將 `.agents/skills/travel-vlog-pipeline/`、`src/`（九州＋北陸分鏡）、`architecture.md` 與交接文件提交 Git Commit
- [ ] （選用）清理 `work/` 大型暫存中繼檔以釋放磁碟空間
- [ ] （選用）套用 `travel-vlog-pipeline`（v1.1）製作下一趟旅遊影片
- [ ] （選用）執行 `winget upgrade Gyan.FFmpeg` 升級 FFmpeg 至 8.1.2+（修復 MagicYUV `CVE-2026-8461`）
