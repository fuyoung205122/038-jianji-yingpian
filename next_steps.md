# 下一步行動清單 (Next Steps)

> 專案名稱：038-剪輯影片  
> 最後更新：2026-11-25

## 下次開工優先任務
1. **檢視《日本北陸冬之旅》V2 正式版並確認上傳**：實際播放 [日本北陸冬之旅_5日全紀錄_正式版_v2.mp4](file:///E:/adobe/poto/日本北陸冬之旅_5日全紀錄_正式版_v2.mp4)（可搭配 [日本北陸冬之旅_5日全紀錄_正式版_v2.srt](file:///E:/adobe/poto/日本北陸冬之旅_5日全紀錄_正式版_v2.srt) 上傳 YouTube）；若有微調需求（字幕文字或個別鏡頭秒數），直接修改 [storyboard_hokuriku_v2.json](file:///e:/2026andigravity2/038-剪輯影片/src/storyboard_hokuriku_v2.json) 重跑即可。
2. **提交 Git 版本紀錄**：檢視 `git status`，將本次累積的 `.agents/skills/travel-vlog-pipeline/`（v1.1）、`src/`（九州 V1–V3 與北陸 V1–V2 分鏡腳本）、`architecture.md` 與所有交接文件提交為正式 Commit（大型 `work/` 中繼檔已由 `.gitignore` 排除）。
3. **（選用）清理 `work/` 大型中繼檔釋放硬碟空間**：若確認《九州之旅》V3 與《日本北陸冬之旅》V2 皆無須局部重跑，可清空 `work/` 目錄（保留 `src/` 與 `.agents/skills/` 即可隨時重建）。
4. **（選用）套用 `travel-vlog-pipeline`（v1.1）製作下一支旅遊影片**：處理新旅遊素材資料夾時，直接載入 `.agents/skills/travel-vlog-pipeline/SKILL.md`，支援快速樣版→CRF 18 正式版、底部硬字幕燒錄、右上角標與混合幀率物理慢動作。
5. **（選用）環境與安全性維護**：視需要執行 `winget upgrade Gyan.FFmpeg` 升級至 8.1.2+（修復 `CVE-2026-8461`）；若未來需語音／歌詞自動辨識再安裝 `faster-whisper`。
