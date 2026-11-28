# 下一步行動清單 (Next Steps)

> 專案名稱：038-剪輯影片  
> 最後更新：2026-11-28

## 下次開工優先任務
1. **挑選最終尾牙邀請函成片並發送 LINE 群組**：
   - **V3 日系暖白雜誌快閃四圖版（96/100 分，推薦最吸睛）**：[yearend_invite_v3.mp4](file:///e:/2026andigravity2/038-剪輯影片/yearend_invite_v3.mp4)（21.0s / 7.71 MB / *Life of Riley* / 預覽圖 [qa_preview_v3.jpg](file:///e:/2026andigravity2/038-剪輯影片/qa_preview_v3.jpg)）
   - **V2 暖赤金爵士微電影四圖版（95/100 分，推薦最溫馨有質感）**：[yearend_invite_v2.mp4](file:///e:/2026andigravity2/038-剪輯影片/yearend_invite_v2.mp4)（24.0s / 8.30 MB / *Backbay Lounge* / 預覽圖 [qa_preview_v2.jpg](file:///e:/2026andigravity2/038-剪輯影片/qa_preview_v2.jpg)）
   - **V1 經典黑金正式版（15.0s 精簡單圖版）**：[yearend_invite_15s.mp4](file:///e:/2026andigravity2/038-剪輯影片/yearend_invite_15s.mp4)（15.0s / 5.99 MB / 預覽圖 [qa_preview.jpg](file:///e:/2026andigravity2/038-剪輯影片/qa_preview.jpg)）
   - 若需修改日期、照片順序或字幕文案，直接調整對應 `src/yearend_v2_*.py` 或 `src/yearend_v3_*.py` 即可於 1 分鐘內重產並自動過品管。
2. **（選用）補充提交 `src/` 腳本與大檔清理**：
   - Skill（`.agents/skills/video-production-qc/`）、模板（`docs/video_prompt_template.md`）與交接文件已完成 Git 提交並推送至 `https://github.com/fuyoung205122/038-jianji-yingpian`（`master`）。
   - 若要將今日新增的 `src/yearend*.py`、`src/build_yearend*.py` 也納入雲端版控，可直接 commit + push；根目錄產出之 `*.mp4`／`qa_preview*.jpg` 建議移至指定成品夾或加入 `.gitignore`。
3. **開啟下一支影片製作（通用模板已就緒）**：
   - 9:16 短影音／活動宣傳／邀請函：直接套用 [docs/video_prompt_template.md](file:///e:/2026andigravity2/038-剪輯影片/docs/video_prompt_template.md) 搭配 `.agents/skills/video-production-qc/SKILL.md`。
   - 16:9 旅遊／生活長片（如 `D:\素材\2021`）：套用 `.agents/skills/travel-vlog-pipeline/SKILL.md`。
4. **（選用）磁碟空間與工具維護**：
   - 確認《九州之旅》、《2020 生活紀事》與《尾牙邀請函》皆不再重跑中繼檔後，可清理 `work/` 目錄；視需要執行 `winget upgrade Gyan.FFmpeg` 升級至 8.1.2+（修復 `CVE-2026-8461`）。
