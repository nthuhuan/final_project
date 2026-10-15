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
| M | 全圖與跟隨鏡頭切換 |
| R | 回到新齋並重置任務 |
| Esc | 離開 |

白邊橘點為玩家，黃色圓圈為目的地，右上角箭頭指向目的地。進入目的地圈附近即完成任務，完成狀態維持到重置或關閉遊戲。全圖模式也能移動。

跟隨視角以 2 倍顯示地圖，角色圖示維持原本像素大小；碰撞半徑會配合顯示比例調整。只放大可見範圍，不配置整張放大地圖。按住方向碰到建築或水域時會沿著可通行的邊緣滑動，遇到沒有出口的角落仍會停下。遊玩期間停用文字輸入模式，避免 Shift 觸發中文輸入法組字並攔截遊戲按鍵。

## 地圖與程式結構

- `map_manager.py` 讀取 SVG 的 terrain、road、water、buildings 圖層，解析直線、曲線、圓形與多個子路徑，以不透明純色繪製。忽略 resources 圖層中的大型描圖 PNG，不把它當遊戲背景。
- 原始 16000 × 16000 SVG 以 0.25 倍轉為 4000 × 4000 遊戲座標。曲線取樣為多邊形，子路徑採奇偶填充，以保留中庭孔洞。此為目前地圖的專用載入器，尚非通用 SVG 渲染器；尚未支援的圖形與 transform 會明確報錯。
- 建築、水域、校地外界阻擋角色；草地與道路均可走。移動使用時間差與小步碰撞，斜走不會比較快；被阻擋時尋找最接近原方向的可行走角度，並記住繞行側以減少左右抖動。
- 地標直接使用 SVG 中的中文名稱。SVG 沒有門口資料，所以新齋出生點與第四綜合大樓任務點依輪廓自動挑選外側可站立位置，**不是實際入口位置**，日後可改為手動入口資料。
- `player.py` 管理移動；`quest.py` 管理抵達任務；`game.py` 管理視窗、鏡頭與介面。尚無存檔與 NPC。

## 驗證

```powershell
.venv\Scripts\python -m unittest discover -s tests -v
.venv\Scripts\python main.py --smoke-test --screenshot artifacts\prototype.png
```

測試包含真實 SVG 解析、出生點／任務點可站立、碰撞與移動速度、任務觸發／重置，以及實際地圖上兩點之間的可行走路徑。離屏測試會繪出完整遊戲畫面後結束，方便沒有桌面視窗的環境驗證。中文介面優先採系統微軟正黑體；其他系統請安裝 Noto Sans CJK 字型。
