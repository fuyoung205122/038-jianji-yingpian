# Project Handover

## Project Summary
`038-剪輯影片` 是以本機全域 `ffmpeg-skill`（v4.7.1）、FFmpeg 8.1.1 與 Python 3（Pillow / NumPy / OpenCV）為核心的專業自動化影片製作與品管專案。目前涵蓋兩大產線：
1. **16:9 YouTube 旅遊／生活 Vlog 產線**（Skill：`travel-vlog-pipeline`）：已完成《九州之旅》V3（92/100）、《日本北陸冬之旅》V2 與《2020 生活紀事・四季家庭精選》（93/100）。
2. **9:16 LINE / Reels 商業短影音產線**（Skill：`video-production-qc`）：已完成 **《管理本部 2027 尾牙邀請函》三種截然不同風格之正式成片**（V1 經典黑金 15s、V2 暖赤金爵士四圖微電影 24s、V3 日系暖白雜誌快閃四圖 21s），皆通過 `check.py` 0 FAIL、`-14 ± 1 LUFS / <= -1.20 dBTP`、`< 9 MB` LINE 友善門檻與多模態視聽抽檢。

## Completed Work
1. **旅遊／生活 Vlog 正式交付（2026-11-25）**：
   - 《九州之旅 6 日全紀錄》V3 正式版（92/100 分，軟字幕與單層硬字幕雙版本）。
   - 《日本北陸冬之旅》V2 正式版。
   - 《2020 生活紀事・四季家庭精選》（93/100 分，491 支素材篩選 58 支、52 句單層硬字幕、`-14.04 LUFS / -1.77 dBTP`）。
   - 封裝並升級 `travel-vlog-pipeline` Skill（支援 `--resume` 與單鏡頭章節相容）。
2. **2027 管理本部尾牙邀請函三版本（2026-11-28）**：
   - **V1 經典黑金正式版**（`yearend_invite_15s.mp4`，15.00s / 5.99 MB / `-14.20 LUFS / -1.39 dBTP`）：OpenCV 去除原範例片燒錄舊字、2× 超取樣拉絲燙金字卡＋和風青海波邊框、大合照 `gblur=sigma=35`＋`scale=8000:-1` 零抖動緩推（0px 裁切）、光流慢動作乾杯＋星塵彩帶粒子。
   - **V2 暖赤金爵士微電影四圖版**（`yearend_invite_v2.mp4`，24.00s / 8.30 MB / `-14.15 LUFS / -1.32 dBTP` / **95/100 分**）：3 張原創 9:16 奢華日料／酒會圖＋4 張真實大合照（逐張暗部提亮、去白霧黑階校正、高光保護「加碼看誠意」大螢幕，移除尷尬年度字樣）、4:3 與 16:9 象牙拍立得畫廊、朱紅「宴」印章赤金邀請卡、連續 24s *Backbay Lounge* 五星爵士＋17.55s 碰杯 Ducking、8 格 `qa_preview_v2.jpg`。
   - **V3 日系暖白雜誌快閃四圖版**（`yearend_invite_v3.mp4`，21.00s / 7.71 MB / `-14.26 LUFS / -1.36 dBTP` / **96/100 分**）：淺暖白和紙肌理 × 墨黑襯線 × 朱紅「宴」印章、前 3 秒實拍美食快閃 3 連拍、第 2 幕編號跨頁四連發（`01/04`～`04/04`，主動裁去底圖頂部黑天花板消除冷灰帶）、連續 21s *Life of Riley* 明亮輕快配樂＋14.05s 碰杯 Ducking、8 格 `qa_preview_v3.jpg`。
3. **通用剪輯品管 Skill 與精簡模板（2026-11-28）**：
   - 建立 `.agents/skills/video-production-qc/SKILL.md`（5 階段守門、多模態看圖聽音、逆向工程 5 問、100 分制 `<90` 自動修訂）與 `docs/video_prompt_template.md`。

## Current Progress
- 尾牙邀請函 V1 / V2（四圖升級版）/ V3（四圖升級版）全數完成並通過多模態視聽檢驗：**100% 完成（✅ 已驗證）**。
- 通用剪輯品管 Skill `video-production-qc` 與精簡發案模板：**100% 完成（✅ 已驗證）**。
- Git 與雲端同步狀態：已完成 Skill、模板與交接文件提交（`8bf8e9e`），並綁定推送至 GitHub 遠端 `https://github.com/fuyoung205122/038-jianji-yingpian`（`master -> origin/master`）；`src/` 腳本與根目錄 `.mp4`／`qa_preview*.jpg` 保留於本機工作區。

## Next Steps
1. **最終版本定案發送**：試播並對照 `qa_preview_v2.jpg` 與 `qa_preview_v3.jpg`，挑選 V3（21s 暖白快閃吸睛）或 V2（24s 暖赤金爵士微電影）發送至管理本部 LINE 群組。
2. **（選用）補充提交 `src/` 腳本與大檔整理**：視需要將今日新增之 `src/yearend*.py`、`src/build_yearend*.py` 提交並推送至 `origin/master`；根目錄 `.mp4`／`qa_preview*.jpg` 建議移至指定成品夾或加入 `.gitignore`。
3. **後續新案製作**：依片型載入 `video-production-qc`（9:16 短影音／邀請函／宣傳片）或 `travel-vlog-pipeline`（16:9 旅遊生活長片）。
4. **（選用）空間清理與 FFmpeg 升級**：確認不再重跑中繼檔後清理 `work/`；視需要升級 FFmpeg 至 8.1.2+。

## Key Decisions
- **0 像素裁切浮動畫卡策略**：大合照最右側比 YA 同仁距邊緣僅 14px（1.4%），改採完整原圖置於 930–960px 畫框內再以 `scale=8000:-1` 超取樣 `zoompan` 整體緩推至 `1.06x–1.08x`，兼具零抖動推進感與 100% 全員完整保留。
- **2× 超取樣 RGBA 透明字卡 + `alphamerge`**：放棄簡陋 `drawtext` 與依賴 Fontconfig，改用 Python + Pillow + NumPy 以 `NotoSerifTC-VF.ttf`／`NotoSansTC-VF.ttf`（2× 解析度）精繪金屬拉絲燙金字卡、朱紅「宴」印章與膠囊字幕；搭配 `scale=8000` + `zoompan` + `alphamerge` 完美保留透明邊緣。
- **True Peak 預留 AAC 餘裕**：WAV 兩段式 `loudness.py` 目標設為 `-14 LUFS / -1.5 dBTP`，使 AAC 192k 壓縮後的最終 MP4 True Peak 穩定落在 `-1.20 ~ -1.39 dBTP`（嚴格 `<= -1.0 dBTP`）。
- **Windows 中文路徑避坑**：`cv2.imwrite` 不支援含中文之 `038-剪輯影片` 路徑，一律改用 `PIL.Image.save()` 並於 FFmpeg 子程序以 `cwd=WORKSPACE` 傳入純 ASCII 相對路徑；並以 `-vf setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv` 補齊完整 H.264 VUI 色彩標記。
- **單層字幕與實聽自檢**：已燒錄硬字幕絕不重複內封軟字幕；每次交卷前必同時檢視高解析抽檢聯絡圖與實聽 MP3 音軌預覽。

## Technical Architecture
- **Workspace Skills**：
  - `.agents/skills/video-production-qc/SKILL.md`（通用短影音與跨片型品管守門）
  - `.agents/skills/travel-vlog-pipeline/SKILL.md`（多日旅遊／生活 Vlog 自動化管線）
- **底層影音工具鏈**：全域 `C:\Users\Administrator\.gemini\config\skills\ffmpeg-skill`（v4.7.1：`probe.py`, `loudness.py`, `check.py`, `look.py`, `scenes.py`）＋本機 FFmpeg 8.1.1
- **執行環境**：Windows + PowerShell + Python 3.12.10 + Pillow 12.2.0 + NumPy + OpenCV；字型使用 `C:\Windows\Fonts\NotoSerifTC-VF.ttf` 與 `NotoSansTC-VF.ttf`

## Important Files
- **尾牙邀請函三版本成片與抽檢圖（工作區根目錄）**：
  - `yearend_invite_v3.mp4` + `qa_preview_v3.jpg`（21.0s / 7.71 MB / 96/100 分，日系暖白雜誌快閃四圖版）
  - `yearend_invite_v2.mp4` + `qa_preview_v2.jpg`（24.0s / 8.30 MB / 95/100 分，暖赤金爵士微電影四圖版）
  - `yearend_invite_15s.mp4` + `qa_preview.jpg`（15.0s / 5.99 MB，經典黑金單圖正式版）
- **尾牙邀請函可重現程式碼**：
  - `src/yearend_graphics.py`、`src/build_yearend_invite.py`（V1）
  - `src/yearend_v2_graphics.py`、`src/build_yearend_v2.py`（V2 四圖版）
  - `src/yearend_v3_graphics.py`、`src/build_yearend_v3.py`（V3 四圖版）
- **旅遊／生活 Vlog 成片（`E:\adobe\poto\`）**：`2020生活紀事_四季精選_正式版.mp4`、`九州之旅_6日全紀錄_正式版_v3_硬字幕.mp4`、`九州之旅_6日全紀錄_正式版_v3_含字幕.mp4`
- **規範、模板與交接文件**：`.agents/skills/video-production-qc/SKILL.md`、`.agents/skills/travel-vlog-pipeline/SKILL.md`、`docs/video_prompt_template.md`、`progress.md`、`changelog.md`、`next_steps.md`、`HANDOVER.md`

## Known Issues
- **原始素材存放位置**：尾牙三版引用之使用者上傳原圖與 3 張原創 9:16 場景圖目前位於對話目錄 `C:\Users\Administrator\.gemini\antigravity\brain\2541f32a-9fe9-4faa-b3ae-8c0e732b26b9\`；若需長期保存重跑能力，建議日後可複製備份至專案 `work/` 內。
- **Git 工作區尚未提交**：今日新增之腳本、Skill、文件與根目錄產出檔案處於 untracked 狀態。
- **FFmpeg 安全版本提示**：本機 `ffmpeg 8.1.1` 低於修復 MagicYUV `CVE-2026-8461` 之 `8.1.2`。
- **`work/` 磁碟佔用**：`work/` 保留多支專案中繼檔（已 gitignored），確認無須重跑後可定期清理。

## Continuation Prompt
```text
早安，這是長期專案「038-剪輯影片」。請先閱讀 HANDOVER.md 與 progress.md 了解最新進度，再查看 next_steps.md 告訴我今天的第一件任務。本專案已完成《九州之旅》V3、《日本北陸冬之旅》V2、《2020 生活紀事》（93/100），以及《2027 管理本部尾牙邀請函》三種 9:16 商業版本（V1 經典黑金 15s、V2 暖赤金爵士四圖版 24s 95/100、V3 日系暖白雜誌快閃四圖版 21s 96/100），並維護兩套專案 Skill：「.agents/skills/video-production-qc/SKILL.md」（通用短影音與 100 分制品管）與「.agents/skills/travel-vlog-pipeline/SKILL.md」（旅遊 Vlog 管線）。
```
