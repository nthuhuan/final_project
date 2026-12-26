# 角色圖檔

可直接替換這裡的 PNG。地圖上的角色以每格底邊中央對準腳下位置，請保留透明背景和原本的分格大小。遊戲會快取圖片，改圖後請重新啟動遊戲。

| 檔案 | 每格尺寸 | 排列方式 |
| --- | --- | --- |
| [player.png](player.png) | 16 × 24 | 每排四格步行動畫，由上到下依序為朝下、朝右、朝上、朝右下、朝右上。朝左、左下、左上由遊戲翻轉。 |
| [sidestep.png](sidestep.png) | 20 × 24 | 五排方向與步行相同。由左到右為起步、滑步和落地，另一側由遊戲翻轉。 |
| [slide.png](slide.png) | 24 × 24 | 二一坡滑落姿勢。 |
| [classroom.png](classroom.png) | 16 × 24 | 兩排各四格。從左到右、從上到下依序為六位同學、教授、坐下的主角。教授在遊戲中會翻轉面向同學。 |
| [dog.png](dog.png)、[dog_spotted.png](dog_spotted.png) | 21 × 14 | 黃褐色綠項圈與黑白斑點粉紅項圈。每排四格，依序為走路、搖尾眨眼、低頭聞地。朝左由遊戲翻轉。 |
| [portraits.png](portraits.png) | 512 × 512 | 第一排為主角、教授、書店店員。第二排為宿舍服務人員、綜二承辦人、發卡中心人員。 |

地圖角色的讀圖與動畫由 [player_art.py](../../nthu_quest/player_art.py) 處理，小狗由 [campus_dog.py](../../nthu_quest/campus_dog.py) 控制。對話框和個資頁使用 [portraits.py](../../nthu_quest/portraits.py) 取得頭像。
