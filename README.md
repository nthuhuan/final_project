# 清大冒險島：像素校園探索

Python 3.10+ / Pygame 的 2D 校園探索遊戲。地圖採俯視 3/4 視角，使用固定像素網格、有限色階與成簇材質描繪清大校園。提供三個可自由切換的任務：「校園初探」從新齋出發，抵達第四綜合大樓外的黃色任務圓圈即完成；「ATM 領錢」前往郵局 ATM，靠近互動位置後按空白鍵領錢完成；「買筆記本」到風雲樓一樓水木書苑拿取筆記本，再到櫃檯結帳完成。

## 安裝與執行

```powershell
git lfs install
git lfs pull
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python main.py
```

`nthu_map/map.svg` 透過 Git LFS 儲存，必須取得真正的 SVG，不能只有 LFS 指標檔。遊戲從任意工作目錄啟動都能找到地圖。首次解析與建立像素素材可能需要數十秒，會顯示載入畫面。

## 操作

| 按鍵 | 功能 |
| --- | --- |
| WASD / 方向鍵 | 移動 |
| 空白鍵（按一下） | 進出建物、使用樓梯／電梯、領錢，或拿取筆記本／結帳 |
| 按住空白鍵＋移動 | 加速 |
| 1 / 2 / 3（含數字鍵盤） | 切換校園初探／ATM 領錢／買筆記本任務 |
| M | 平滑拉遠至全圖／拉近跟隨角色 |
| R | 回到新齋並重置全部任務，切回校園初探 |
| Esc | 關閉電梯選單；其他時候離開遊戲 |

紫色外套的像素人物為玩家，黃色圓圈為目前任務的目的地，右上角箭頭指向目的地。任務各自保留完成狀態，切換不會清除進度；完成狀態維持到重置或關閉遊戲。ATM 任務不會因抵達而自動完成，能互動時會顯示「空白鍵 領錢」，且不能隔牆觸發。目前領錢為任務互動，尚無金額或錢包系統。全圖模式也能移動。

小吃部一樓已接入遊戲。靠近「小吃部1／2／3」綠色互動點後按空白鍵，會進入同名的內部落點；可走到另一個出口離開，回到該出口對應的校園位置。按住空白鍵不會連續來回切換，須放開再按。進出保留任務選擇與完成狀態；室內不觸發校園抵達或 ATM 領錢判定。M 操作目前場景的全圖，離開後保留校園鏡頭狀態；R 一律回到校園新齋並重置全部任務。

風雲樓的兩個校園入口分別接至一樓「風雲樓1」與三樓「風雲樓2」。樓梯可在一、二樓及二、三樓間雙向移動；在「選擇樓層」處按空白鍵開啟電梯選單，以 W／S 或上下方向鍵移動選項，再放開並按空白鍵確認。確認目前樓層只會關閉選單，Esc 可返回；選單開啟時人物暫停移動。換樓層保留任務進度，M 查看目前樓層。

按 3 選擇「買筆記本」後，校園箭頭先指向風雲樓一樓入口；進入一樓後，黃色標記與箭頭指向目前步驟的互動點。靠近「筆記本」按空白鍵拿取，再靠近「櫃檯」放開並按空白鍵結帳；尚未拿取時不能結帳，抵達本身不會完成互動，也不能隔牆或在其他場景的相同座標觸發。切換任務、進出建物及換樓層保留拿取與結帳進度，R 清除全部進度。目前不檢查金錢，也不需要先完成 ATM 任務。可用 `python main.py --quest 3` 直接選擇任務，或加上 `--scene fengyun-1f` 從室內預覽。

空白鍵統一處理遊戲動作：每次新按下時先處理所在出入口，沒有出入口時才處理目前任務可達的領錢、拿取或結帳；提示使用相同優先順序，一次只觸發一個互動。按住空白鍵移動可加速，但從遠處一路按住跑進互動範圍不會延遲觸發動作，須放開後再按。放開、失焦及重置均保留防止同幀重複互動的保護。介面操作仍使用 M、R、1／2／3 與 Esc。

一般移動速度由 `map-settings.json` 的 `move_speed` 控制，目前設定為每秒 45 遊戲座標，約為原本 87.75 的一半；空白鍵加速倍率為 1.65。斜走不會比較快；碰到障礙物時只保留沿牆方向的速度，正面撞牆時停止。遊戲會停用文字輸入模式，避免輸入法組字攔截遊戲按鍵。

山壁與外圍森林的自動植栽密度由同一份 `map-settings.json` 的 `forest_coverage` 控制，未設定時預設為 `0.65`。可設 `0～1`：`0` 不生成自動植栽、露出林下地表，`1` 使用最密的交錯排列，數值越大越茂密。植栽在每個小區域內均衡保留，減少過度擁擠與連續空洞；區域內的分配方向、植栽位置和樹種仍有固定變化。這個比例表示保留多少植栽位置，不是樹冠覆蓋畫面的精確百分比；調低時保留的植栽不會改變位置或樣式。修改後重新啟動遊戲即可套用。

## 地圖美術

原始 16000 × 16000 SVG 以 0.25 倍轉為 4000 × 4000 遊戲座標。美術以每遊戲座標 2 像素繪製，使用最近鄰縮放；跟隨倍率 6 倍時，每個美術像素約為 3 個螢幕像素。建築屋頂、立面、窗帶及陽台依原輪廓與各棟外觀設定繪製，不改變地圖的位置與道路走向。屋頂邊框沿外牆與內院形狀排列，各翼分別安排紋理；天窗、植栽與設備連同陰影須完整容納於屋頂內，避免圖案在邊緣被切斷，旺宏館圓形部分亦配合實際曲線區域配置。

| 圖層／物件 | 像素表現 |
| --- | --- |
| terrain 未另標示的地面 | 小尺寸灰米色像素地磚以約 14 度的輕微斜向交錯鋪設，以有限色階、短段亮邊、缺角與成簇磨耗表現石材，保留低對比細磚縫 |
| 樹木、櫻花樹、梅樹 | 闊葉樹以大葉團、冷暖綠色變體及少量暖色新芽區分相鄰樹冠；櫻花樹為粉色花冠，梅樹為疏朗枝幹與白色梅花 |
| 草皮 | 成簇草葉與零星裸土，不額外生成樹木 |
| road | 深灰柏油、碎石與磨耗細節 |
| 小徑 | 灰色柏油與零星土色紋理，不加黃色外框；與道路接合處漸變為道路材質。棧道、棧橋的木板依步道方向橫跨鋪設，彎折處跟著轉向，板縫沿路程連續排列 |
| 階梯 | 沿路段方向排列的灰色石材踏階 |
| 山壁 | 自動混植闊葉樹、竹叢、針葉樹、灌木與蕨類，依 `forest_coverage` 均衡保留植栽；竹叢採冷翠色葉團、可見竹竿與竹節，錯開相鄰高葉叢，林下穿插低矮灌木與蕨類；地表為低對比褐色腐植土、地被、乾葉與碎石 |
| 地圖外圍 | 一般視角在 SVG 矩形畫布內、terrain 以外填入森林；按 M 時只顯示 terrain 輪廓內的內容，外圍森林與圖紙背景隱藏 |
| 圍欄障壁 | 沿原始曲線排列的木柱與橫木 |
| 停車位 | 依原位置與方向畫白線矩形，保留內部地面 |
| water | 分層藍色水面、像素波紋與岸邊陰影 |
| 特別渲染 | 操場、四座並排籃球場（八座籃框）、棒球場、網球場、排球場、梅貽琦校長墓園與成功湖畔直排輪場 |
| ATM | 依原始位置與旋轉角度繪製郵局綠色機台、螢幕、按鍵及出鈔口；隨地面深度處理遮擋 |
| 打造未來的清華 | 全部物件繪製後清為不透明純白；樹冠、屋簷、陰影與地圖標記也不能蓋入 |

樹根與建築立面使用地面深度判斷前後關係。角色走到物件後方時，樹冠、屋頂與立面保持原本的不透明度，正常遮住角色。人物的腳底對齊移動位置，動畫不改變碰撞大小。

地表使用分區快取，物件依可見範圍篩選。全圖縮圖在載入時預先建立，只保留 terrain 範圍，按 M 時直接使用快取；一般視角的外圍森林仍保留。不配置整張 8000 × 8000 高解析度地圖，也不在畫布外生成森林。圖塊和樹木變體由固定識別資料產生，鏡頭移動、區塊重建或重新啟動不會隨機換樣式。

### 調整縮放與移動速度

修改專案根目錄的 `map-settings.json`，再重新啟動遊戲：

```json
{
  "follow_zoom": 5.0,
  "move_speed": 45.0
}
```

`follow_zoom` 越大，地圖越放大；`move_speed` 是每秒移動的遊戲座標，越小走得越慢，修改後重新啟動遊戲即可套用。兩者均須為大於 0 的有限數字。舊設定若沒有 `move_speed`，沿用原速 `87.75`；沒有 `follow_zoom` 時使用 `6.0`。格式錯誤會在啟動時顯示設定錯誤，設定檔位置不受啟動工作目錄影響。M 的全圖視角自動配合視窗尺寸，縮放約一秒完成，途中再按 M 可平滑反向。

## 地圖編輯與碰撞

`map_manager.py` 載入 **打造未來的清華、階梯、小徑、樹木、櫻花樹、梅樹、停車位、特別渲染、buildings、road、草皮、water、山壁、terrain、圍欄障壁、ATM** 十六種校園美術圖層，另讀取「互動點」圖層作為進出範圍，不改變原本通行規則。ATM 物件以 Inkscape 名稱識別，目前的「郵局」物件作為領錢任務地標，保留 SVG 的位置與變換。一般樹 396 棵、櫻花樹 60 棵、梅樹 43 棵沿用目前 SVG 的位置與分類；樹種由圖層名稱識別，不以編輯用填色推測。resources 的大型描圖 PNG、站點及未配對的其他建物互動點不加入遊戲互動。

`foodcourt-1f.svg` 是小吃部一樓的主來源，包含使用者手工加入的三個內部互動點。`portals.py` 依兩張 SVG 的 Inkscape 名稱唯一配對，不依 SVG ID 相同與否猜測。`interior.py` 沿用目前碰撞規則，將地板填色扣除牆面、桌椅、櫃檯與回收桶，並以兩倍美術解析度呈現室內。`scenes.py` 管理安全落點、相機及單次按鍵切換。室內圖修改後勿以製圖腳本覆寫手工互動點；細節見 `nthu_map/foodcourt-1f-notes.md`。

風雲樓一至三樓的可編輯地圖為 `nthu_map/fengyun-1f.svg`、`fengyun-2f.svg`、`fengyun-3f.svg`，依使用者標註保留可走範圍、水木書苑、廚房、櫃檯、桌椅及回收區，已使用手工新增的互動點接入遊戲。攤位店名仍留空；請直接修改 SVG，不要以初稿腳本覆寫已標好的互動點。連接對照、編輯與離屏預覽方式見 [風雲樓製圖說明](nthu_map/fengyun-notes.md)。

學習資源中心與圖書館已使用手工互動點接入遊戲：校園的「學習資源中心1／2」各自進出一樓外層大廳，再由「圖書館」進入館內一樓。圖書館六層可經電梯選單或相鄰樓梯往返，五、六樓的兩組樓梯依名稱尾碼 1／2 分別配對。圖書館電梯只列 1～6 樓，與風雲樓的選單分開；長按空白鍵不會連續切換。SVG 與互動點位置由使用者維護，請勿以製圖腳本覆寫；對照表見 [圖書館製圖與連接說明](nthu_map/library-notes.md)。

禮齋一樓已使用手工互動點接入遊戲：校園的「禮齋1／2」分別連至一樓南、北出入口，可按空白鍵雙向進出；「二區服務中心」是面向中央走廊的櫃檯服務點，靠近後按空白鍵查看。二、三樓待標記互動點後再接入。請直接維護 SVG，勿用製圖腳本覆寫；詳見 [禮齋製圖與連接說明](nthu_map/li-dorm-notes.md)。

第二綜合大樓一、二樓已接入遊戲：三個校園入口連至一樓同名點，三組樓梯依尾碼配對，三組電梯各自抵達另一層的同名電梯。二樓左右兩區保持不相通，電梯選單只列本棟一、二樓。二樓「第二綜合大樓206」及圖書館一樓「影印機」只保留點位，暫不啟用互動；詳見 [第二綜合大樓製圖與連接說明](nthu_map/general-2-notes.md)。

### 小徑與木棧道如何區分

目前沒有獨立的「木棧道」圖層。程式先確認物件位於「小徑」圖層，再讀取 SVG 的 Inkscape 物件名稱（`inkscape:label`，缺少時使用物件 ID）：名稱包含「棧」或「橋」，就將**整個物件**渲染為沿路線轉向的木板。目前符合此規則的物件為：

| 物件 ID | SVG 物件名稱 |
| --- | --- |
| `footpath-chiting-spur` | 奇椿亭半島步道與棧橋 |
| `footpath-lake-west-pier` | 成功湖西岸觀景短棧道 |

這是依既有名稱推定材質，沒有逐段查證實際鋪面。「橋」不一定是木製；若同一物件名稱同時描述步道與棧橋，目前也不會拆開各段材質。因此分類可能與實際情況不同，不能視為已確認的木棧道位置。

其他小徑使用灰色柏油、土色與少量木板碎片的共用材質。這些木板碎片是重複圖塊中的裝飾，仍為固定橫向，不代表該位置被判定為完整木棧道，也不代表現場實際材質。

### SVG 解析與通行規則

解析器保留直線、曲線、圓弧、圓形、橢圓、旋轉／圓角矩形、巢狀群組與 transform；小徑和階梯依實際線寬展開，不把開放折線的內側誤填。多個子路徑依 nonzero／evenodd 填充規則保留孔洞。此為目前地圖的專用解析器，尚非通用 SVG 渲染器；未支援的元素與一般虛線會明確報錯。

遊戲中的立體深度與美術材質由 `campus_renderer.py` 管理；`CampusMap.surface` 仍保留按 SVG 文件順序繪製的原始平面圖，供解析驗證使用。調整 SVG 圖層次序不會改變碰撞優先級：

- **只能在 terrain 校地內移動**：多個區域取聯集，依填充規則保留孔洞；玩家的整個碰撞範圍須在校地內，道路延伸到校地外也不能通行。缺少有效 terrain 時會明確報錯。
- **施工區及圍欄優先阻擋**：施工區範圍完全不可走；圍欄只阻擋原本的線條，與道路重疊也仍阻擋。開放圍欄不補上端點連線，可繞過端點；封閉圍欄內部不會整片填成障礙。
- **校地內的道路可跨越障礙圖層**：施工區與圍欄之外，階梯、小徑、road 即使與山壁、水域、建物、三種樹木、ATM 重疊也可走；其他山壁、水域、建物、正式樹木與 ATM 依原 SVG 輪廓阻擋。
- **裝飾不新增碰撞**：校地外森林只有視覺作用；草皮不額外生成樹木，前後遮擋不會改變實際障礙。

移動使用時間差與小步碰撞，並檢查沿途位置、圍欄交叉及 terrain 缺口。碰撞優先使用 SVG 輪廓線段的法線，避免把斜邊的像素階梯當成牆面方向；線段按 64 × 64 空間格索引。沿斜牆移動會保留連續接觸，避免每幀向牆靠近再被推開；轉角只採用擋住目前方向的牆面，遠離牆面、繞過端點或進入道路時解除接觸。無可用線段時才探測碰撞圖；沒有可行走空間時停止，角色的完整半徑與沿途檢查仍然保留。

新齋出生點與第四綜合大樓任務點依輪廓自動挑選外側可站立位置，**不是實際入口位置**。ATM 使用靠近原輪廓、可站立的互動位置，配合附近較窄的通道。`player.py` 管理移動，`player_art.py` 管理人物動畫，`quest.py` 管理任務，`camera.py` 管理鏡頭，`game.py` 管理視窗與介面，`atm_art.py` 管理 ATM 素材。尚無存檔與 NPC。

## 實景參考

美術參考使用新竹國立清華大學資料，保留各地標可辨識的形狀與設施，並以原創像素繪圖呈現；照片不代表 2026 年每個場地的即時狀態，也不另外將現實整修封閉加入遊戲。

- 運動場地：[田徑場相簿](https://nthupeo.site.nthu.edu.tw/p/404-1265-156528.php)、[籃球場](https://peo.nthu.edu.tw/facility/facility16.php)、[排球場](https://peo.nthu.edu.tw/facility/facility17.php)、[網球場](https://peo.nthu.edu.tw/facility/facility14.php)、[棒球場](https://peo.nthu.edu.tw/facility/facility15.php)。
- 梅貽琦校長墓園：[官方梅園導覽](https://attractions.site.nthu.edu.tw/p/406-1515-186932,r11.php?Lang=zh-tw)、[國家文化資產網](https://nchdb.boch.gov.tw/city/HCCG/assets/overview/commemorativeBuilding/20211207000002/)。方正石材平台、紀念牆、階梯、兩列龍柏與梅樹群為主要辨識特徵。
- 成功湖畔溜冰場：[官方場地用途表](https://dsa.site.nthu.edu.tw/p/404-1266-222955.php?Lang=en)確認為 Roller Skating Arena；青綠色硬地參考[工學院成功湖畔文章](https://coenthu.pixnet.net/blog/posts/10023297956)中的 2010 年梅竹賽照片，並非冰刀場。
- 建築外觀：[校園建物索引](https://campusmap.cc.nthu.edu.tw/xml/Markersite.xml)、[新齋資料](https://sthousing.site.nthu.edu.tw/p/404-1254-13727.php?Lang=zh-tw)、[綠建築圖集](https://construc.site.nthu.edu.tw/p/412-1167-17768.php?Lang=zh-tw)、[旺宏館導覽](https://attractions.site.nthu.edu.tw/p/406-1515-187049,r8697.php?Lang=zh-tw)。樓層高度與細節依遊戲閱讀尺度簡化。

## 驗證與預覽

```powershell
.venv\Scripts\python -m unittest discover -s tests -v
.venv\Scripts\python main.py --smoke-test --screenshot artifacts\campus-start.png
.venv\Scripts\python main.py --smoke-test --overview --screenshot artifacts\campus-overview.png
.venv\Scripts\python main.py --smoke-test --quest 2 --at 1974 2564 --screenshot artifacts\atm-quest.png
.venv\Scripts\python main.py --smoke-test --scene foodcourt --overview --screenshot artifacts\foodcourt-1f\game-overview.png
.venv\Scripts\python main.py --smoke-test --scene fengyun-1f --overview --screenshot artifacts\fengyun-portals\1f-game.png
.venv\Scripts\python main.py --smoke-test --scene fengyun-2f --overview --screenshot artifacts\fengyun-portals\2f-game.png
.venv\Scripts\python main.py --smoke-test --scene fengyun-3f --overview --screenshot artifacts\fengyun-portals\3f-game.png
.venv\Scripts\python main.py --smoke-test --scene learning-center-1f --overview --screenshot artifacts\library-portals\learning-center-game.png
.venv\Scripts\python main.py --smoke-test --scene library-6f --overview --screenshot artifacts\library-portals\6f-game.png
.venv\Scripts\python main.py --smoke-test --scene li-dorm-1f --overview --screenshot artifacts\li-dorm\portals\1f-game.png
.venv\Scripts\python main.py --smoke-test --scene general-2-1f --overview --screenshot artifacts\general-2-portals\1f-game.png
.venv\Scripts\python main.py --smoke-test --scene general-2-2f --overview --screenshot artifacts\general-2-portals\2f-game.png
```

`--smoke-test` 使用離屏模式繪製一幀後結束，不開啟桌面視窗。`--at X Y` 指定目前場景的遊戲座標，搭配 `--screenshot` 儲存 PNG；`--overview` 從目前場景全圖開始，`--quest 2` 選取 ATM 領錢任務。`--scene foodcourt` 從小吃部1的內部安全落點開始，`--scene fengyun-1f`／`fengyun-2f`／`fengyun-3f` 預覽風雲樓，`learning-center-1f` 預覽學習資源中心，`library-1f`～`library-6f` 預覽圖書館各樓，`li-dorm-1f` 預覽禮齋一樓，`general-2-1f`／`general-2-2f` 預覽第二綜合大樓一、二樓，省略時從校園新齋開始。

驗證涵蓋真實 SVG 圖層、三種樹木、道路／障礙重疊、施工與圍欄優先級、校地範圍、巢狀變換與孔洞、出生點與任務點、碰撞滑動、移動速度、任務觸發與鏡頭。渲染另檢查固定素材、不透明的前後遮擋、外圍森林與施工純白；近景、全圖及各地標預覽仍需逐張目視檢查。中文介面優先採系統微軟正黑體，其他系統請安裝 Noto Sans CJK 字型。
