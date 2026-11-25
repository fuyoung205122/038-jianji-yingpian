# 下一步行動清單 (Next Steps)

> 專案名稱：038-剪輯影片  
> 最後更新：2026-11-25

## 下次開工優先任務
1. **確認最新成片並準備發布**：檢視 [2020生活紀事_四季精選_正式版.mp4](file:///E:/adobe/poto/2020生活紀事_四季精選_正式版.mp4)（3:34.4，93/100 分，單層 52 句繁中硬字幕＋右上月份地標）與 [九州之旅_6日全紀錄_正式版_v3_硬字幕.mp4](file:///E:/adobe/poto/九州之旅_6日全紀錄_正式版_v3_硬字幕.mp4)。若《2020 生活紀事》想微調台詞或更換已下載之備選配樂（`Windswept.mp3` / `Life_of_Riley.mp3`），修改 [storyboard_life2020_v1.json](file:///e:/2026andigravity2/038-剪輯影片/src/storyboard_life2020_v1.json) 搭配 `--resume` 即可快速重產。
2. **套用 `travel-vlog-pipeline` 製作下一支影片**：如需剪輯 `D:\素材\2021` 或其他旅遊／生活素材，直接載入專案 Skill `.agents/skills/travel-vlog-pipeline`（多層年月結構可搭配 `src/scan_2020_sheets.py`）執行 6 階段標準管線。
3. **（選用）清理大型暫存中繼檔**：若確認《九州之旅》、《日本北陸》與《2020 生活紀事》皆不再重跑中繼檔，可清理 `work/`（保留 `src/` 分鏡與腳本即可隨時重建）以釋放磁碟空間。
4. **（選用）環境與安全性維護**：視需要執行 `winget upgrade Gyan.FFmpeg` 升級至 8.1.2+（修復 `CVE-2026-8461`）；若未來需語音辨識自動上字幕再安裝 `faster-whisper`。
