# 變更紀錄 (Changelog)

## [2026-11-28]
- **尾牙邀請函 V1 經典黑金正式版（15.0s）**：
  - 新增 `src/yearend_graphics.py` 與 `src/build_yearend_invite.py`，導入 OpenCV 手術式移除範例片低解析燒錄舊字、2× 超取樣 Pillow/NumPy 拉絲燙金字卡與和風青海波邊框、星塵彩帶 `screen` 混合粒子層
  - 大合照採 `gblur=sigma=35` 暗底＋完整寬度雙層金框 `scale=8000:-1` 零抖動 `zoompan`（1.00x → 1.08x，0 像素裁切）；音訊重組 15s 純器樂喜慶配樂＋9.18s 碰杯歡呼 `-4 dB` Ducking＋兩段式 `loudness.py`（`-14.20 LUFS / -1.39 dBTP`），輸出 `yearend_invite_15s.mp4`（5.99 MB, CRF 20, `bt709/bt709/bt709`, `check.py` 12/12 PASS）與 `qa_preview.jpg`
- **尾牙邀請函 V2 暖赤金爵士微電影四圖版（18s → 24.0s 升級）**：
  - 新增 `src/yearend_v2_graphics.py` 與 `src/build_yearend_v2.py`；生成 3 張原創 9:16 電影級和風酒會／金箔刺身／四人香檳碰杯場景圖，並融合 4 張管理本部真實合照（逐張執行暗部提亮 `dark_warm`、去白霧黑階校正 `dehaze`、高光保護「加碼看誠意」大螢幕 `highlight_safe`，自適應 4:3 與 16:9 象牙拍立得畫廊卡且移除不合時宜年度字樣）
  - 選用 CC BY 4.0 五星酒廊爵士 *Backbay Lounge* 連續 24 秒原曲＋17.55s 碰杯歡呼 Ducking（`-14.15 LUFS / -1.32 dBTP`），輸出 `yearend_invite_v2.mp4`（8.30 MB, 95/100 分, `check.py` 12/12 PASS）與 8 格 `qa_preview_v2.jpg`
- **尾牙邀請函 V3 日系暖白雜誌快閃四圖版（15s → 21.0s 升級）**：
  - 新增 `src/yearend_v3_graphics.py` 與 `src/build_yearend_v3.py`；打造淺暖白和紙肌理 × 墨黑襯線 × 朱紅「宴」字印章視覺識別，結合前 3 秒實拍美食快閃 3 連拍、第 2 幕 4 張編號特刊跨頁（`01/04`～`04/04`，視覺自檢階段主動裁除底圖頂部黑天花板修復冷灰帶）、連續 21 秒輕快歡樂 *Life of Riley*（CC BY 4.0）＋14.05s 碰杯歡呼 Ducking（`-14.26 LUFS / -1.36 dBTP`），輸出 `yearend_invite_v3.mp4`（7.71 MB, 96/100 分, `check.py` 12/12 PASS）與 8 格 `qa_preview_v3.jpg`
- **通用剪輯品管 Skill 與提示詞模板**：
  - 新增 `.agents/skills/video-production-qc/SKILL.md`（沉澱 5 階段守門流程、多模態看圖聽音驗證、逆向工程 5 問與 100 分制 `<90` 自動修訂規則）
  - 新增 `docs/video_prompt_template.md`（20 行精簡發案模板：直接請 Agent 出片版／自己動手剪輯顧問版）
- **專案交接與雲端備份**：統整更新 `progress.md`、`changelog.md`、`next_steps.md` 與 `HANDOVER.md`；提交 Skill、模板與交接文件（`8bf8e9e`）並綁定推送至 `https://github.com/fuyoung205122/038-jianji-yingpian`（`master -> origin/master`）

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
