# 新增道路與階梯

2026-10-16 以 Google 地圖搜尋國立清華大學，目視比對標準地圖、衛星影像與原有 SVG，補繪下列路段。

所有新增圖形都位於 `map.svg` 的獨立 Inkscape 圖層「新增道路與階梯」（ID：`campus-footpaths-20261016`），排列在 water 上方、buildings 下方。原有 resources、terrain、road、water、buildings 圖層均保留原樣。階梯的道路與踏階線也都在新增圖層內。

| 路段 | SVG ID |
| --- | --- |
| 成功湖環湖步道 | `footpath-chenggong-loop` |
| 奇椿亭半島步道與棧橋 | `footpath-chiting-spur` |
| 成功湖北側往校內道路連接 | `footpath-lake-north-link` |
| 成功湖至科儀中心旁階梯 | `steps-lake-instrument-center` |
| 成功湖西北側入口步道 | `footpath-lake-west-link` |
| 成功湖往水木生活中心步道 | `footpath-lake-shuimu-link` |
| 成功湖西岸觀景短棧道 | `footpath-lake-west-pier` |
| 宿舍區北側短階梯 | `steps-dorm-north` |

參考頁面：[清華大學搜尋結果](https://www.google.com/maps/search/?api=1&query=%E6%B8%85%E8%8F%AF%E5%A4%A7%E5%AD%B8)、[成功湖周邊](https://www.google.com/maps/@24.7942798,120.99589,18z)、[宿舍區](https://www.google.com/maps/@24.7917317,120.99589,18z)。另檢視荷塘與高能光電實驗室方向；無法可靠對齊既有輪廓的路段未納入。

本圖依湖岸與建築輪廓目視對位，位置、寬度與踏階數量為繪圖示意。環湖步道配合原有湖岸調整，未重畫水域。可在 Inkscape 圖層面板單獨隱藏、鎖定或編輯；各路段均有中文物件名稱。

本次僅修改地圖素材。遊戲載入器目前只讀取 terrain、road、water、buildings 四種圖層，尚未接入這個新增圖層。
