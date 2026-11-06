# 清大冒險島：校園探索原型

Python 3.10+ / Pygame 的 2D 校園探索遊戲。第一個任務從新齋出發，抵達第四綜合大樓外的黃色任務圓圈，自動完成任務。

## 安裝與執行

```powershell
git lfs install
git lfs pull
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python main.py
```

`nthu_map/map.svg` 透過 Git LFS 儲存，必須先取得真正的 SVG，不能只有 LFS 指標檔。遊戲從任意工作目錄啟動都能找到地圖。首次解析約需數秒，會顯示載入畫面。

## 操作

| 按鍵 | 功能 |
| --- | --- |
| WASD / 方向鍵 | 移動 |
| Shift | 加速 |
| M | 平滑拉遠至全圖／拉近跟隨角色 |
| R | 回到新齋並重置任務 |
| Esc | 離開 |

紫色連帽衣學生為玩家，會朝上下左右轉向並在移動時交替踏步。黃色圓圈為目的地，右上角箭頭指向目的地。進入目的地圈附近即完成任務，完成狀態維持到重置或關閉遊戲。全圖模式也能移動，角色會以紫色標記顯示。

跟隨視角以 3 倍顯示地圖和角色，使用最鄰近縮放保留像素邊緣。只放大可見範圍，不配置整張放大地圖。按住方向碰到障礙時，將移動向量投影到牆面切線，只保留沿牆的速度分量。例如與牆面夾角為 45° 時滑動速度約為原速的 70.7%。移動方向與指向障礙物的牆面法線夾角不超過 3° 時，停止滑動，避免正面撞牆時無故上下／左右移動。門檻可由 `Player.HEAD_ON_DEAD_ZONE` 調整。遊玩期間停用文字輸入模式，避免 Shift 觸發中文輸入法組字並攔截遊戲按鍵。

一般移動速度為每秒 87.75 遊戲座標（上一版的 0.65 倍），Shift 加速倍率維持 1.65。M 使用連續縮放與鏡頭位移，約一秒內平順抵達全圖或角色附近；途中再按 M 會沿目前狀態平滑反向，不會瞬間跳到另一張圖。

## 地圖與程式結構

- `map_manager.py` 讀取 SVG 的地形、道路、水域、建築，以及可見的山壁、草皮、樹木、停車位、規劃區、小徑與階梯、腳踏車停靠點。描圖底圖、隱藏站點及圖例保留在 SVG 裡。
- 原始 16000 × 16000 SVG 以 0.25 倍轉為 4000 × 4000 遊戲座標。載入器支援目前地圖使用的路徑、圓、橢圓和矩形，包含停車格的旋轉。曲線取樣為多邊形，子路徑採奇偶填充，以保留中庭孔洞。
- `campus_art.py` 在 SVG 山壁範圍內繪製疏密、高度不同的林木，並以木板表示水上步道。建築與樹木按地面位置遮擋角色，呈現俯視 3/4 的效果。像素風格參考 [Google Doodle 冠軍島運動會](https://doodles.google/doodle/doodle-champion-island-games-begin/)。
- `building_art.py` 沿 SVG 邊線畫牆面、窗列、陽台與屋頂，`building_styles.py` 按地標名稱設定外牆、樓層與屋頂。90 個有名稱的輪廓對照 2026 官方導覽圖及可取得的照片，缺少清楚外觀的建物依導覽圖概略繪製，11 個未命名輪廓使用共用樣式。參考 [清大校園地標照片索引](https://campusmap.cc.nthu.edu.tw/xml/Markersite.xml)、[新齋外觀](https://sthousing.site.nthu.edu.tw/p/404-1254-13727.php?Lang=zh-tw)、[綠建築圖集](https://construc.site.nthu.edu.tw/p/412-1167-17768.php?Lang=zh-tw)及[旺宏館介紹](https://attractions.site.nthu.edu.tw/p/406-1515-187049%2Cr8697.php?Lang=zh-tw)。
- 建築、山壁、樹木和校地外界阻擋角色。校地內的草地與道路可通行，水域內只有畫出的道路與步道可走。移動採用時間差與小步碰撞，遇到障礙優先使用 SVG 輪廓線段的法線，再依碰撞圖處理小徑邊界及像素取整。
- 地標直接使用 SVG 中的中文名稱。SVG 沒有門口資料，所以新齋出生點與第四綜合大樓任務點依輪廓自動挑選外側可站立位置，**不是實際入口位置**，日後可改為手動入口資料。
- `player.py` 管理移動；`player_art.py` 繪製四方向與步行影格；`quest.py` 管理抵達任務；`camera.py` 管理鏡頭與縮放動畫；`game.py` 管理視窗與介面。尚無存檔與 NPC。

## 驗證

```powershell
.venv\Scripts\python -m unittest discover -s tests -v
.venv\Scripts\python main.py --smoke-test --screenshot artifacts\prototype.png
```

測試包含真實 SVG 解析、出生點與任務點、成功湖步道的水陸銜接、山壁與樹木的碰撞，以及透過實際角色移動走完任務路線。離屏測試會繪出完整遊戲畫面後結束，方便沒有桌面視窗的環境驗證。中文介面優先採系統微軟正黑體。其他系統可安裝 Noto Sans CJK 字型。
