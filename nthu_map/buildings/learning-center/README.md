# 學習資源中心

`learning-center-1f.svg` 是學習資源中心一樓的外層大廳，與圖書館館內一樓分圖維護。校園「學習資源中心1／2」各自連至大廳的同名互動點，再由「圖書館」進入館內一樓。

圖面來源為 `tools/learning_center.py`，由 `tools/build_library.py --scene learning-center-1f` 產生（輸出時統一旋轉 180°，使大門與西側入口對齊校園方位）。預設輸出至本資料夾，已有 SVG 或驗證資料時會停止。既有 SVG 含手工互動點，請直接編輯；重建比對可從專案根目錄執行：

```powershell
python tools/build_library.py --scene learning-center-1f --output-dir artifacts/learning-center/rebuilt
python tools/review_indoor.py --svg nthu_map/buildings/learning-center/learning-center-1f.svg --cases nthu_map/buildings/learning-center/learning-center-1f.validation.json --output-dir artifacts/learning-center/review
```

完整製圖紀錄、出入口配對與圖書館各樓層連接方式見 [圖書館說明](../library/README.md)。
