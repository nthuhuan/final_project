# 地圖素材索引

校園地圖放在 `campus/`，室內地圖依建築放在 `buildings/`。SVG 保留原檔名；每張室內圖與同名 `.validation.json` 放在一起，建築說明統一為各資料夾的 `README.md`。

## 地圖位置與遊戲接入狀態

| 地圖 | 資料夾 | 圖面 | 已接入遊戲 |
| --- | --- | --- | --- |
| 校園 | [campus/](campus/) | `map.svg`、補充資料 `campus-overlay-data.json` | 校園主場景；圖層分區、命名規則與補繪紀錄見 [footpath-notes.md](campus/footpath-notes.md) |
| 行政大樓 | [buildings/administration/](buildings/administration/README.md) | 1F 主棟、演藝廳棟、出納與銀行棟，以及 2F、3F | 主棟六個互動點已標記，尚未接入 |
| 駐警隊 | [buildings/campus-security/](buildings/campus-security/README.md) | 1F 辦公室 | 入口已接入；發卡中心預留 |
| 劉炯朗館（資訊電機館） | [buildings/ee/](buildings/ee/README.md) | 1–8F、125 教室 | 1F 與 125 教室；2–8F 待標記與接線 |
| 風雲樓 | [buildings/fengyun/](buildings/fengyun/README.md) | 1–3F | 全部 |
| 小吃部 | [buildings/foodcourt/](buildings/foodcourt/README.md) | 1F | 全部 |
| 第二綜合大樓 | [buildings/general-2/](buildings/general-2/README.md) | 1–2F | 全部 |
| 學習資源中心 | [buildings/learning-center/](buildings/learning-center/README.md) | 1F 外層大廳 | 全部 |
| 禮齋 | [buildings/li-dorm/](buildings/li-dorm/README.md) | 1–3F、103寢室 | 1F 與103寢室；2–3F 待標記與接線 |
| 圖書館 | [buildings/library/](buildings/library/README.md) | 1–6F | 全部 |

## 編輯與驗證

- 以 Inkscape 直接編輯既有 SVG，保留手動加入的互動點、圖層與物件名稱。
- `.validation.json` 是通行與碰撞檢查的輸入資料，應與 SVG 一起維護、提交。
- 製圖來源仍在專案根目錄的 `tools/`；產生器預設輸出至對應建築資料夾，遇到既有檔案會停止。重建比對請指定 `--output-dir`（小吃部使用 `--output`）另存；`--force` 會覆蓋手動修改。
- 預覽圖、檢查報告與重建比對圖統一放在專案的 `artifacts/`，該目錄已由 Git 忽略。
- SVG 由 Git LFS 管理，完成 clone 後需執行 `git lfs pull` 取得實際圖面。

以下命令皆從專案根目錄執行，使用已安裝專案依賴的 Python：

```powershell
python tools/review_indoor.py --svg nthu_map/buildings/ee/ee-125.svg --cases nthu_map/buildings/ee/ee-125.validation.json --output-dir artifacts/ee-125/review
python tools/build_ee.py --floor 1 --output-dir artifacts/ee/rebuilt
python main.py --smoke-test --scene ee-125
```

學習資源中心與圖書館共用 `tools/build_library.py`。未指定 `--output-dir` 時，依場景輸出至兩個建築資料夾；指定時，所有選定場景輸出至指定的單一目錄。

程式中的地圖位置集中定義於 `nthu_quest/map_assets.py`。場景 ID（例如 `ee-1f`）保持不變，地圖路徑以專案位置解析，支援從其他工作目錄啟動遊戲。
