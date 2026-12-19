# 清大冒險島：像素校園探索

Python 3.10+ / Pygame 的 2D 校園探索遊戲。地圖採俯視 3/4 視角，使用固定像素網格、有限色階與成簇材質描繪清大校園。從禮齋一樓 103 房左下角 2 床的書桌前出發，同時開放「旁聽第一堂中文課」與「申請英文免修」。主角還沒選上中文課，為了加簽，先到劉炯朗館 125 旁聽第一堂的規則、作業評量與加簽說明；完整下課後才新增「買筆記本」與「中文課加簽」。購物缺少現金時新增共用的「ATM 領錢」。已開始的任務都能直接互動，手機追蹤選擇只影響提示與導航。

## 安裝與執行

```powershell
git lfs install
git lfs pull
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python main.py
```

`nthu_map/campus/map.svg` 透過 Git LFS 儲存，必須取得真正的 SVG，不能只有 LFS 指標檔。遊戲從任意工作目錄啟動都能找到地圖。首次解析與建立像素素材可能需要數十秒，會顯示載入畫面。

地圖依校園與建築分類存放於 `nthu_map/`；各圖位置、接入狀態與編輯方式見 [地圖素材索引](nthu_map/README.md)。

背景音樂使用 `assets/audio/nthu_adventure_v2.ogg`，地圖與場景載入完成後依設定音量循環播放，切換室內外場景時持續播放。按 F8 可靜音或恢復音樂與音效，恢復時會接續目前的播放位置。帶著未結帳的筆記本嘗試離開水木書苑，防盜門會閃紅光並響兩聲。

## 操作

| 按鍵 | 功能 |
| --- | --- |
| WASD / 方向鍵 | 移動 |
| 空白鍵（移動中） | 朝移動方向使出閃身步，即使靠近門口或設施也一樣 |
| 空白鍵（停下後） | 進出建物、使用樓梯／電梯、查看設施或拿取物品。附近沒有可互動對象時左右交替閃身 |
| T | 在畫面右下角開關手機 |
| B | 開關畫面底部的道具欄 |
| A / D（道具欄開啟時） | 左右選擇物品 |
| 空白鍵（道具欄開啟時） | 向附近人員／設備出示或交付選中的物品 |
| WASD / 方向鍵（手機首頁） | 依圖示位置移動，已在每排最左側時再按 A / ← 收起手機 |
| W / S、上下方向鍵（App／選單內） | 選擇選項 |
| A / 左方向鍵（App 內） | 返回手機上一頁 |
| PgUp / PgDn、滑鼠滾輪（手機內） | 捲動長文或對話紀錄 |
| M | 平滑拉遠至全圖／拉近跟隨角色 |
| F8 | 靜音／恢復背景音樂與音效 |
| Esc | 關閉對話框或收起道具欄／電梯選單（不再離開遊戲；請直接關閉視窗離開） |
| N（結尾畫面） | 開始新遊戲 |

角色對話和內心獨白會逐字顯示，字音跟著文字出現，遇到標點稍停。顯示期間按空白鍵或點擊對話框可顯示全文，再按一次才會繼續。一般確認視窗會直接顯示完整內容。

手機收到聊天訊息、教授回信、加簽審核結果、包裹到貨或補卡完成通知時會播放提示音。同時收到多則只響一次，翻閱舊紀錄不會重播。

購買筆記本、繳交補卡費或支付影列印費時，只有實際扣款成功才會響起收銀機聲。從校園進入建築物或走回戶外時會聽到開門聲，室內換樓層不會觸發。

音效素材來自 Kenney 的 [RPG Audio](https://kenney.nl/assets/rpg-audio)（[CC0](https://creativecommons.org/publicdomain/zero/1.0/)）。`cash_register.wav` 將 `metalLatch`、`handleCoins2` 與合成鈴聲混音，`door_open.ogg` 使用 `doorOpen_1.ogg`。

紫色外套的像素人物為玩家，黃色圓圈與右上角箭頭顯示目前追蹤任務的下一個目標。導航會經過已接通的出入口與樓層，並區分綜二二樓不相通的兩翼。任務、物品、位置與手機紀錄會自動儲存於 `savegame.json`，關閉遊戲後重新開啟可接續遊玩；若尚有等待時間（寄件、回信、審核、補發製卡或學生證預計遺失時間），關閉期間會以「1 真實秒 = 1 遊戲分鐘」繼續推進。數字鍵不再切換任務。全圖模式也能移動，手機、道具欄、對話框與電梯選單開啟時暫停角色移動。

按 T 開啟手機，首頁會顯示遊戲時間、現金和電子票證餘額。11 個功能都能直接點選，也能用 WASD 或方向鍵選圖示，或用滾輪依序選擇，再按空白鍵或 Enter 開啟。底部三個圖示依序是休息與等待、操作說明和設定。Email 和通知的紅色數字代表未讀數量。

任務 App 顯示下一步、受阻原因、等待事項與完成紀錄，選擇追蹤不會限制其他已開始任務。瀏覽器中的資訊須選擇「記下辦理資訊」，表單須確認送出，不能只打開頁面就算辦妥。草稿、寄件、回信、資訊與通知均可重看。休息一小時立即推進遊戲內時間，不需等待現實時間；聽課、進出場景與成功辦理部分事項也會推進時間。教師回信與正式加簽審核也會隨遊戲時間推進。

下一步要在手機上辦理時（寄 Email、加簽系統、聯絡家人、填寫免修申請表、學生證掛失、宿舍報修），左上角任務卡會多一行「按 T → App 名稱」；追蹤中的任務在等待時，任務卡會建議可先做的其他任務，或提醒使用手機的休息功能。每場新遊戲會打亂表單與對話的選項順序（同一份存檔內固定），正確答案不再總是第一個；開發預覽與測試維持原本順序。

初始道具有學生證、金融卡與電子票證，手機獨立使用。初始現金 0 元、銀行餘額 1,000 元、電子票證餘額 10 元。提款須在郵局 ATM 出示金融卡，再確認提領 500 元，整場只提款一次；購物確認成功才扣現金。錯誤物品、取消交易、缺少條件與重複操作都不會消耗物品或重複扣款。

小吃部一樓已接入遊戲。靠近「小吃部1／2／3」綠色互動點後按空白鍵，會進入同名的內部落點；可走到另一個出口離開，回到該出口對應的校園位置。按住空白鍵不會連續來回切換，須放開再按。進出保留任務選擇與完成狀態；小吃部內不會觸發中文課或 ATM 領錢判定。M 操作目前場景的全圖，離開後保留校園鏡頭狀態。

風雲樓的兩個校園入口分別接至一樓「風雲樓1」與三樓「風雲樓2」。樓梯可在一、二樓及二、三樓間雙向移動；在「選擇樓層」處按空白鍵開啟電梯選單，以 W／S 或上下方向鍵移動選項，再放開並按空白鍵確認。確認目前樓層只會關閉選單，Esc 可返回；選單開啟時人物暫停移動。換樓層保留任務進度，M 查看目前樓層。

第一堂中文課結束後，主角想到「如果加簽成功，下次上課就要抄筆記」，決定先買一本筆記本。任務開放後，到風雲樓一樓水木書苑，靠近「筆記本」按空白鍵拿取。到櫃檯開啟道具欄，交出筆記本後確認支付 60 元；現金不足會新增 ATM 任務，保留未結帳的筆記本。提款後回櫃檯即可繼續。導航原先追蹤購物時會提示先提款、領完再回購物；若玩家手動改追蹤其他任務，就保留玩家的選擇。成功購買後筆記本留在道具欄。

每次按下空白鍵只處理一件事。已開啟的介面優先，道具欄內只使用選中的物品。移動時按空白鍵會閃身，停下後再按才會檢查出入口與附近設施。所有實體操作都檢查場景、接觸範圍與可達性。按住空白鍵走進互動範圍不會延遲觸發動作，須放開後再按。

設定 OpenAI API Key 後，遊戲會在首次進入通訊或 Email 時自動驗證已儲存的設定。修改 Key 或模型後會立即重新測試。測試只會送出簡短的連線請求，通過後才開放自由對話。測試失敗時可繼續使用快捷回覆，到「設定」可查看原因、更換模型或手動重試。

## 第一堂中文課與加簽

主角尚未選上中文課，先參加第一堂旁聽，了解課程規則與如何加簽。上課地點為劉炯朗館 125 教室；不設倒數，玩家可以先處理英文免修。

1. 從校園三個已接通的劉炯朗館入口進入一樓，再由「劉炯朗館125」進入教室。導航依實際場景與門口引導。
2. 進入教室後逐段聽完：第一堂課說明、上課規則、作業評量與筆記，以及加簽方式。每段須放開後重新按空白鍵確認；只到建物或教室不算完成。Esc 可暫停，離開後返回會接續進度。
3. 最後一段確認後，才算聽完第一堂課。主角決定先買筆記本，為加簽成功後抄筆記作準備；手機同時新增「買筆記本」和「中文課加簽」，不強制切換目前導航。
4. 到 Email 選「撰寫加簽 Email」。未設定 API Key 時，依序選擇信件欄位，預覽後確認寄出。已設定 API Key 時，連線測試通過後可直接輸入主旨與內文。若測試失敗，點選撰寫按鈕可前往設定重試。兩種模式都會保留寄件紀錄。
5. 老師約於寄出後 30 分鐘遊戲時間回覆。資訊不足會要求補充指定欄位，可以修改後重寄；完整而禮貌的信件會得到同意，不會隨機拒絕。
6. 在 Email 閱讀同意回信後，進加簽系統選擇「中文」、填寫理由、預覽並確認送出正式申請。約 60 分鐘遊戲時間後收到審核通知。
7. 打開加簽系統查看結果，按「確認中文課已加入課表」才完成加簽任務。寄出 Email、收到教師同意、正式送件及審核完成都不會自動把任務標為完成。

課程顯示名稱為「中文」，聯絡人顯示為「中文課授課教師」。等待期間可買筆記本、處理免修或使用手機休息功能。重複確認不會重寄、重送正式申請或重複完成任務。

## 英文免修流程

1. 手機瀏覽器閱讀並記下免修說明；通訊中請家人寄成績單正本，回覆完整收件資料。只要求照片或給不完整地址時，可重新選擇。
2. 家人準備寄件 20 分鐘、包裹到貨共 80 分鐘，均為遊戲時間。等待時可先填表、探索或使用手機休息功能。
3. 記下包裹資訊，收到到貨通知後，到禮齋一樓二區服務中心出示學生證，取得 IELTS 6.5 成績單正本。
4. 瀏覽器填寫免修申請表，選擇 IELTS 6.5 並確認送出。記下圖書館影列印資訊，從學習資源中心大廳出示學生證進入館內一樓。
5. 在「影印機」出示成績單正本，再出示電子票證並確認支付 2 元，取得成績單影本與申請單。正本與票證保留。
6. 到第二綜合大樓二樓 R206，開啟道具欄出示任一份申請文件。四份文件（學生證、正本、影本及申請單）都在身上時，承辦人一次檢核全部並正式受理，收下影本與申請單、歸還正本與學生證，取得受理回條；缺件時會列出還缺哪些，已備妥的文件保留。

英文免修以正式受理為完成條件，回條顯示審查中。學生證可在任何任務期間遺失；入館、領包裹及正式交件需先補發學生證，已取得的成績單、影本、申請單與已完成任務都會保留。

## 學生證遺失與補發

一般新遊戲會在開始時隨機安排未來 1～240 分鐘遊戲時間中的遺失時刻，隨遊戲時間推進發生，與目前追蹤任務或所在場景無關。只發生一次，補發後不再遺失。遺失時只移除學生證，手機通知並新增補發任務，不打斷正在閱讀的對話。學生證內餘額為 0 元；原本的獨立電子票證仍有自己的餘額，可繼續支付影列印。

1. 手機瀏覽器查詢「學生證遺失與補發」，記下資訊，再進入校務資訊系統 → 掛失退費。實際系統的「校內其他系統 → 校園電子票證掛失／補發／密碼變更系統 → 個人資料」每層只有一個選項，遊戲只在頁面上顯示這條路徑，不再逐層點選。
2. 填寫遺失原因、核對主角基本資料，選擇不退費及立即送出，預覽後確認掛失。未確認或選擇排程時不算完成掛失。
3. 前往行政大樓一樓任一自動繳費機。選學位生，填入主角的身分證／居留證末 6 碼及民國生日，確認驗證，選學生證遺失補發、1 份，最後確認以現金支付 200 元。
4. 現金不足時使用既有郵局 ATM 任務；提款仍只需一次，500 元足夠支付筆記本 60 元及補卡費 200 元。資料不符、選錯項目／份數、取消或離開機器都不會收費。成功後取得道具「補卡繳費收據」。
5. 等待下一個工作日下午 13:00 製卡完成，週末順延。本版第 1 天為週一；等待使用遊戲時間，手機休息頁另有「等到新學生證製作完成」，可直接推進到可領時間。
6. 到駐警隊發卡中心，按 B 選繳費收據並按空白鍵出示，取得新學生證才完成任務。收據保留，新卡回到道具欄；自行返回原地點續辦，不會自動交件或入館。

因缺學生證受阻時，手機保留原任務的文件與進度；原先正在追蹤該任務時會引導補卡，缺錢再引導 ATM。完成必要事項後恢復原導航；若玩家手動改追蹤其他任務，則尊重玩家的選擇。免修已受理後才遺失學生證，不會撤銷既有成果。

流程參考使用者提供的學生會圖卡與 `行政大樓/操作細節.mp4`；影片中的真實姓名、證號、生日等資料沒有放進遊戲，機台使用主角資料的選項式驗證。

## 宿舍燈具報修與結尾

新遊戲從禮齋一樓 103 房左下角 2 床的書桌前開始。第一次離開房間再返回時，主角開燈發現校方日光燈沒有亮，手機新增報修任務；不強制改變正在追蹤的其他任務，之後進出不重複觸發。

手機瀏覽器查詢「宿舍燈具報修」，記下資訊後進入宿舍修繕系統。流程依 [清大學生宿舍修繕申請頁](https://osa.nthu.edu.tw/dorm/dormsys/repair/front/apply.html) 實際操作整理（2026-11-23），遊戲使用離線選項式表單：

1. 填入主角學號、姓名與 Email，住宿選一二區／禮齋／禮齋／103 室／2 床；住宿頁可用「帶入我的住宿資料」一次填好。完整填妥後，修繕位置可選「同住宿地點」。
2. 選照明 → 日光燈，描述位置及開關開啟後仍未亮；相關照片在原網頁為選填，遊戲可略過。
3. 詳閱修繕備註與寢室陪同維修條款，勾選同意，輸入畫面上的遊戲驗證碼，再預覽並確認送出。
4. 選錯房間、床位、設備、描述或驗證碼時可修改，草稿持續保留。正式送出後取得案件編號及「宿舍報修受理回條」，可在手機用學號／案件編號查詢，也可從道具欄出示回條重看。

取得受理紀錄即完成任務；燈具仍等待派工，不會立刻修好。遊戲不連線送出真實修繕申請，也不使用真實個資。

七項任務（中文課、英文免修、補卡、ATM、筆記本、加簽、報修）皆完成時，手機提醒返回禮齋 103 房。導航帶回左下角 2 床書桌，靠近按空白鍵查看生活紀錄，再確認收好紀錄，顯示結尾畫面。結尾紀錄列出每項任務完成的遊戲時間、總共花費的金額與最後的餘額；按 N 重新載入並開始新遊戲，或直接關閉視窗離開。未完成必要事項、取消或離開書桌時都不會提早結束。

一般移動速度由 `map-settings.json` 的 `move_speed` 控制，目前設定為每秒 45 遊戲座標，約為原本 87.75 的一半；沒有加速鍵。斜走不會比較快；碰到障礙物時只保留沿牆方向的速度，正面撞牆時停止。遊戲會停用文字輸入模式，避免輸入法組字攔截遊戲按鍵。

山壁與外圍森林的自動植栽密度由同一份 `map-settings.json` 的 `forest_coverage` 控制，未設定時預設為 `0.65`。可設 `0～1`：`0` 不生成自動植栽、露出林下地表，`1` 使用最密的交錯排列，數值越大越茂密。植栽在每個小區域內均衡保留，減少過度擁擠與連續空洞；區域內的分配方向、植栽位置和樹種仍有固定變化。這個比例表示保留多少植栽位置，不是樹冠覆蓋畫面的精確百分比；調低時保留的植栽不會改變位置或樣式。修改後重新啟動遊戲即可套用。

## 成就

手機的「成就」列出十六枚徽章。未解鎖時是灰色徽章，只顯示名稱；解鎖後變成彩色，並顯示達成條件。

| 成就 | 達成條件 | 對應進度 |
| --- | --- | --- |
| 中文小天才 | 上完中文課 | 旁聽第一堂中文課完成 |
| 加簽小達人 | 成功加簽中文課 | 中文課加簽完成 |
| 貪財貪財 | 成功領錢 | ATM 領錢完成 |
| 無字天書 | 成功買到筆記本 | 買筆記本完成 |
| 又 value 到啦！ | 成功領取包裹 | 在二區服務中心領到成績單包裹，不必等英文免修完成 |
| Wow Damn! | 成功免修英文 | 英文免修正式受理 |
| 愛迪生 | 成功報修宿舍電燈 | 宿舍報修完成 |
| 67 | 成功領到新的學生證 | 學生證補發完成 |
| 開發廢墟 | 靠近打造未來的清華施工區 | 走近任一處施工區 |
| dyy 的愛 | 靠近成功湖 | 走近成功湖 |
| 貽琦探險 | 探索梅園與校長墳墓 | 梅園與梅貽琦校長墓園都走進去過，順序不限 |
| 閃身步達人 | 用十次閃身步 | 累計十次，不必連續 |
| 唉呦我去 | 從二一坡滑下來 | 初次靠近華齋旁的彎梯會自動滑到坡底，之後可正常通行 |
| 汪汪汪 | 在校園遇到小狗 | 走近戴紅項圈的小狗即可，不用按空白鍵 |
| (風)好大受不了啦 | 被風吹走 | 被戶外的隨機陣風實際推動 |
| 校長夏威夷專機 | 看到高為元的飛機 | 啟程的專機實際飛入畫面 |

戶外可操作角色時，每隔 12～26 秒會颳起 4～7 秒的陣風，隨機選擇八個方向之一，且不連續重複風向；風力固定為角色一般移動速度的 70%。站著也會被吹動，可逆風走或閃身，風不會讓角色穿過牆壁或地圖邊界。風中有淡色像素風紋、飄葉與漸入漸出的風聲。

清華紫尾翼的專機會在戶外隨機出現。首次等待 16～32 秒，之後每趟間隔 24～52 秒，持續交替啟程與回程。專機在畫面上等速飛行，不受角色移動影響。啟程從畫面右下飛往左上，回程反向。只在實際看到啟程的飛機時解鎖成就。引擎聲會隨接近、遠離而改變音量，並跟著飛機左右移動。室內、選單、對話與失去焦點時暫停事件；專機在校園簡圖開啟時也會暫停，返回探索畫面後繼續。風與飛機音效是原創合成音，可用 `python tools/build_weather_audio.py` 重建，同樣遵守 F8 靜音與設定音量。

解鎖時，畫面上方的通知框會附上彩色徽章，手機通知也會保留一則紀錄。同時解鎖多項時輪流顯示，每個徽章出現時各播放一次慶祝音效。成就隨存檔保存，開始新遊戲時全部變回灰色。舊存檔中已達成的項目，讀取後直接顯示彩色，不再逐一通知。徽章圖檔放在 `assets/achievements/png/`，名稱與條件定義在 `nthu_quest/achievements.py`，地點與「靠近」的距離定義在 `nthu_quest/places.py`。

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
| water | 跟隨視角下，水波緩緩起伏，波峰的反光隨之伸縮、明暗交替。波紋對齊地圖座標，岸邊陰影和棧橋保持固定 |
| 特別渲染 | 操場、四座並排籃球場（八座籃框）、棒球場、網球場、排球場、梅貽琦校長墓園與成功湖畔直排輪場 |
| ATM | 依原始位置與旋轉角度繪製郵局綠色機台、螢幕、按鍵及出鈔口；隨地面深度處理遮擋 |
| 打造未來的清華 | 外圍沿輪廓繪製像素風白色施工圍籬，內部以網點薄霧與霧氣雲層覆蓋，區內建物呈低對比霧化輪廓；依地面深度排序，不切斷南方建物的拉高立面與屋頂 |

建築以角色腳下位置和建築輪廓判斷前後關係。站在斜牆前方時，建築保持不透明。走到建築後方且角色被遮住時，整棟建築會在 0.2 秒內淡至 `occluder_opacity` 設定的不透明度，離開後再以相同時間恢復。樹木則逐棵淡入淡出。人物的腳底對齊移動位置，動畫不改變碰撞大小。

地表使用分區快取，物件依可見範圍篩選。全圖縮圖在載入時預先建立，只保留 terrain 範圍，按 M 時直接使用快取；一般視角的外圍森林仍保留。不配置整張 8000 × 8000 高解析度地圖，也不在畫布外生成森林。圖塊和樹木變體由固定識別資料產生，鏡頭移動、區塊重建或重新啟動不會隨機換樣式。

### 調整縮放與移動速度

修改專案根目錄的 `map-settings.json`，再重新啟動遊戲：

```json
{
  "follow_zoom": 5.0,
  "move_speed": 45.0,
  "plane_speed": 120.0,
  "plane_scale": 1.0,
  "plane_start": [1.0, 0.80],
  "plane_end": [0.0, 0.20]
}
```

`follow_zoom` 越大，地圖越放大；`move_speed` 是每秒移動的遊戲座標，越小走得越慢，修改後重新啟動遊戲即可套用。兩者均須為大於 0 的有限數字。舊設定若沒有 `move_speed`，沿用原速 `87.75`；沒有 `follow_zoom` 時使用 `6.0`。格式錯誤會在啟動時顯示設定錯誤，設定檔位置不受啟動工作目錄影響。M 的全圖視角自動配合視窗尺寸，縮放約一秒完成，途中再按 M 可平滑反向。

`plane_speed` 是專機沿航線每秒飛過的畫面像素數，須大於 0，預設為 `120.0`。`plane_scale` 是專機的大小倍率，可設為 `0.25` 到 `3.0`，預設 `1.0` 時圖像長邊為 158 像素。改成 `0.8` 會縮小 20%，飛行速度不變。

`plane_start` 和 `plane_end` 是啟程的起點和終點，回程自動反向。兩點都用 `[x, y]` 表示，左上角是 `[0, 0]`，右下角是 `[1, 1]`。兩點不可相同。座標設在邊緣時，飛機會從畫面外飛入或完全飛出。座標設在畫面內時，飛機中心會直接從該點出發或在該點結束。若想讓飛機在畫面上方水平往左飛，可將起點設為 `[1, 0.3]`、終點設為 `[0, 0.3]`。

### 調整個別音量

修改 `map-settings.json` 裡的 `audio_volumes` 後重啟遊戲。每個值介於 `0` 到 `1`，設為 `0` 可單獨靜音。遊戲內音量設為 80% 時使用這些基準值，調到 40% 時全部減半。F8 仍可一起靜音。省略的項目會使用原本的音量。

| 設定名稱 | 聲音 |
| --- | --- |
| `bgm` | 背景音樂 |
| `sidestep` | 閃身步 |
| `alarm` | 書店防盜警報 |
| `action` | 空白鍵互動與手機按鈕 |
| `voice_0` 至 `voice_3` | 對話逐字音。老師用 0、1，主角用 2、3，其他角色用 1、2 |
| `achievement` | 成就解鎖 |
| `message` | 聊天訊息與來信 |
| `payment` | 收銀機 |
| `door` | 開門 |
| `wind` | 陣風 |
| `plane` | 飛機引擎 |

## 地圖編輯與碰撞

`map_manager.py` 載入 **打造未來的清華、階梯、小徑、樹木、櫻花樹、梅樹、停車位、特別渲染、buildings、road、草皮、water、山壁、terrain、圍欄障壁、ATM** 十六種校園美術圖層，另讀取「互動點」圖層作為進出範圍，不改變原本通行規則。ATM 物件以 Inkscape 名稱識別，目前的「郵局」物件作為領錢任務地標，保留 SVG 的位置與變換。一般樹 396 棵、櫻花樹 60 棵、梅樹 43 棵沿用目前 SVG 的位置與分類；樹種由圖層名稱識別，不以編輯用填色推測。resources 的大型描圖 PNG、站點及未配對的其他建物互動點不加入遊戲互動。

`foodcourt-1f.svg` 是小吃部一樓的主來源，包含使用者手工加入的三個內部互動點。`portals.py` 依兩張 SVG 的 Inkscape 名稱唯一配對，不依 SVG ID 相同與否猜測。`interior.py` 沿用目前碰撞規則，將地板填色扣除牆面、桌椅、櫃檯與回收桶，並以兩倍美術解析度呈現室內。`scenes.py` 管理安全落點、相機及單次按鍵切換。室內圖修改後勿以製圖腳本覆寫手工互動點；細節見 `nthu_map/buildings/foodcourt/README.md`。

風雲樓一至三樓的可編輯地圖為 `nthu_map/buildings/fengyun/fengyun-1f.svg`、`fengyun-2f.svg`、`fengyun-3f.svg`，依使用者標註保留可走範圍、水木書苑、廚房、櫃檯、桌椅及回收區，已使用手工新增的互動點接入遊戲。攤位店名仍留空；請直接修改 SVG，不要以初稿腳本覆寫已標好的互動點。連接對照、編輯與離屏預覽方式見 [風雲樓製圖說明](nthu_map/buildings/fengyun/README.md)。

學習資源中心與圖書館已使用手工互動點接入遊戲：校園的「學習資源中心1／2」各自進出一樓外層大廳，再由「圖書館」進入館內一樓。圖書館六層可經電梯選單或相鄰樓梯往返，五、六樓的兩組樓梯依名稱尾碼 1／2 分別配對。圖書館電梯只列 1～6 樓，與風雲樓的選單分開；長按空白鍵不會連續切換。SVG 與互動點位置由使用者維護，請勿以製圖腳本覆寫；對照表見 [圖書館製圖與連接說明](nthu_map/buildings/library/README.md)。

禮齋一樓已使用手工互動點接入遊戲：校園的「禮齋1／2」分別連至一樓南、北出入口，可按空白鍵雙向進出；「二區服務中心」是面向中央走廊的櫃檯服務點，靠近後按空白鍵查看。二、三樓待標記互動點後再接入。請直接維護 SVG，勿用製圖腳本覆寫；詳見 [禮齋製圖與連接說明](nthu_map/buildings/li-dorm/README.md)。

禮齋103寢室已依實拍與鉛筆圖繪製，四組上床下桌對稱配置，房內只有中央直向走道，中段兩側是爬梯。靠近一樓「103」互動點按空白鍵進房，再由房內上方唯一的「103」門口返回原處。切換須重新按鍵，並保留任務、道具及學生證補發進度。

駐警隊的校園入口已與辦公室上方「駐警隊」互動點接通，可按空白鍵雙向進出；須放開後重新按鍵才會再次切換。「發卡中心」標記暫時保留，不啟用服務。見 [駐警隊製圖與連接說明](nthu_map/buildings/campus-security/README.md)。

第二綜合大樓一、二樓已接入遊戲：三個校園入口連至一樓同名點，三組樓梯依尾碼配對，三組電梯各自抵達另一層的同名電梯。二樓左右兩區保持不相通，電梯選單只列本棟一、二樓。「第二綜合大樓206」與圖書館一樓「影印機」現已作為免修交件與影列印動作點，不是傳送點；詳見 [第二綜合大樓製圖與連接說明](nthu_map/buildings/general-2/README.md)。

劉炯朗館沿用 `ee-1f.svg` 的既有一樓配置，校園「劉炯朗館1／2／3」各自連至一樓同名點。從「劉炯朗館125」門口可進入獨立的 `ee-125.svg` 教室：24 張雙人桌、48 張朝右的椅子，右側黑板與投影幕、右下講桌，方向依使用者手繪圖。返回時回到同一個一樓門口；三個電梯點先保留，待其他樓層標記完成再接線。詳見 [劉炯朗館製圖與連接說明](nthu_map/buildings/ee/README.md)。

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

禮齋 103 房起始位置依左下角書桌的 SVG 幾何取得安全落點，不改動原圖；主角床號依使用者指定為 2 床，與製圖程式內部的家具組索引分開。中文課導航使用手工標記的劉炯朗館入口及 125 門口。ATM 使用靠近原輪廓、可站立的互動位置，配合附近較窄的通道。小狗從禮齋附近出發，沿校園道路隨機散步。各模組的分工見下方「專案結構」。

## 實景參考

美術參考使用新竹國立清華大學資料，保留各地標可辨識的形狀與設施，並以原創像素繪圖呈現；照片不代表 2026 年每個場地的即時狀態，也不另外將現實整修封閉加入遊戲。

- 運動場地：[田徑場相簿](https://nthupeo.site.nthu.edu.tw/p/404-1265-156528.php)、[籃球場](https://peo.nthu.edu.tw/facility/facility16.php)、[排球場](https://peo.nthu.edu.tw/facility/facility17.php)、[網球場](https://peo.nthu.edu.tw/facility/facility14.php)、[棒球場](https://peo.nthu.edu.tw/facility/facility15.php)。
- 梅貽琦校長墓園：[官方梅園導覽](https://attractions.site.nthu.edu.tw/p/406-1515-186932,r11.php?Lang=zh-tw)、[國家文化資產網](https://nchdb.boch.gov.tw/city/HCCG/assets/overview/commemorativeBuilding/20211207000002/)。方正石材平台、紀念牆、階梯、兩列龍柏與梅樹群為主要辨識特徵。
- 成功湖畔溜冰場：[官方場地用途表](https://dsa.site.nthu.edu.tw/p/404-1266-222955.php?Lang=en)確認為 Roller Skating Arena；青綠色硬地參考[工學院成功湖畔文章](https://coenthu.pixnet.net/blog/posts/10023297956)中的 2010 年梅竹賽照片，並非冰刀場。
- 建築外觀：[校園建物索引](https://campusmap.cc.nthu.edu.tw/xml/Markersite.xml)、[新齋資料](https://sthousing.site.nthu.edu.tw/p/404-1254-13727.php?Lang=zh-tw)、[綠建築圖集](https://construc.site.nthu.edu.tw/p/412-1167-17768.php?Lang=zh-tw)、[旺宏館導覽](https://attractions.site.nthu.edu.tw/p/406-1515-187049,r8697.php?Lang=zh-tw)。樓層高度與細節依遊戲閱讀尺度簡化。

## 專案結構

主角、教室 NPC、小狗和對話頭像都放在 [assets/characters](assets/characters/README.md)。替換圖片時請保留原本的分格與透明邊界。

手機美術放在 [assets/phone](assets/phone/)。`icons.png` 的 4 欄 × 3 列包含 11 個 App 圖示和手機快捷鍵圖示，`contacts.png` 的 3 欄 × 2 列是群組及聯絡人頭像。首頁和標題列採深綠色純色背景。手機外框、側鍵和聽筒由 [phone_art.py](nthu_quest/phone_art.py) 依視窗尺寸繪製。手機固定高度的控制項字級最多放大到 1.2 倍，文章、對話和信件內文會跟隨遊戲的 `text_scale` 設定。

| 路徑 | 內容 |
| --- | --- |
| `main.py` | 啟動入口，呼叫 `nthu_quest.game.main()` |
| `nthu_quest/game.py` | 命令列參數、載入流程、主迴圈、自動存檔與結尾後重新開始 |
| `nthu_quest/progress.py` | 共用進度、道具、金錢、任務註冊表 `TASK_IDS`、手機步驟提示與結尾紀錄 |
| `nthu_quest/quest.py`、`course.py`、`english.py`、`student_card.py`、`dorm.py` | 首堂課與 ATM／筆記本、Email 與正式加簽、英文免修、學生證補發、宿舍報修各任務的狀態 |
| `nthu_quest/achievements.py`、`places.py`、`badge_art.py` | 成就的名稱與達成條件、成就地點、徽章圖片載入 |
| `nthu_quest/slope.py`、`campus_dog.py` | 二一坡滑落事件、校園小狗的移動與相遇 |
| `nthu_quest/phone.py`、`card_phone.py`、`repair_phone.py`、`payment_kiosk.py` | 手機 App、校務資訊系統、宿舍修繕系統與自動繳費機頁面 |
| `nthu_quest/hud.py`、`hud_llm.py` | 介面繪製；`hud_llm.py` 放 OpenAI 聊天與信件流程 |
| `nthu_quest/text.py`、`ui_common.py` | 文字排版（含換行快取）、共用字型與色票 |
| `nthu_quest/markers.py` | 地圖上的目標、座位與互動點標記 |
| `nthu_quest/interactions.py`、`navigation.py`、`road_navigation.py` | 附近操作與物品交付、跨場景導航與道路路線 |
| `nthu_quest/scenes.py`、`portals.py` | 場景切換、出入口與單次按鍵保護 |
| `nthu_quest/map_manager.py`、`interior.py`、`campus_renderer.py` | SVG 解析與碰撞、室內圖與校園渲染 |
| `nthu_quest/savegame.py`、`settings.py` | 存檔／讀檔與離線等待推進；`map-settings.json` 等設定 |
| `tools/build_*.py`、`tools/build_common.py` | 室內 SVG 製圖腳本與共用的輸出／防覆寫工具 |
| `tests/`、`tests/shared_maps.py` | unittest 測試；`shared_maps.py` 讓所有測試共用同一份已解析的地圖 |

存檔讀取失敗時，原檔會改名保留為 `savegame.unreadable.json`，不會被新遊戲覆寫。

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
.venv\Scripts\python main.py --smoke-test --scene ee-1f --overview --screenshot artifacts\liu-hall-125\hall-game.png
.venv\Scripts\python main.py --smoke-test --scene ee-125 --overview --screenshot artifacts\liu-hall-125\classroom-game.png
.venv\Scripts\python main.py --smoke-test --phone home --screenshot artifacts\mission\phone.png
.venv\Scripts\python main.py --smoke-test --quest 4 --preview documents --inventory --screenshot artifacts\mission\documents.png
.venv\Scripts\python main.py --smoke-test --scene ee-125 --overview --screenshot artifacts\chinese-course\first-class.png
.venv\Scripts\python main.py --smoke-test --quest 5 --preview mail-replied --phone email --screenshot artifacts\chinese-course\email.png
.venv\Scripts\python main.py --smoke-test --quest 5 --preview enrollment-approved --phone enrollment --screenshot artifacts\chinese-course\result.png
.venv\Scripts\python main.py --smoke-test --quest 6 --preview card-lost --phone card_report --screenshot artifacts\student-card\report.png
.venv\Scripts\python main.py --smoke-test --quest 6 --preview card-ready --scene campus-security-1f --inventory --screenshot artifacts\student-card\ready.png
.venv\Scripts\python main.py --smoke-test --quest 7 --preview repair-fault --phone repair_home --screenshot artifacts\dorm-repair\form.png
.venv\Scripts\python main.py --smoke-test --quest 7 --preview repair-filed --phone repair_record --screenshot artifacts\dorm-repair\receipt.png
.venv\Scripts\python main.py --smoke-test --preview ending --screenshot artifacts\dorm-repair\ready-to-end.png
```

`--smoke-test` 使用離屏模式繪製一幀後結束，不開啟桌面視窗。`--at X Y` 指定目前場景座標，`--screenshot` 儲存 PNG，`--overview` 查看全圖。`--quest 1～7` 是開發預覽，分別啟用並追蹤首堂中文課、ATM、筆記本、英文免修、中文課加簽、補卡及報修；遊戲內仍使用手機，數字鍵無作用。`--phone` 可選 `home/tasks/achievements/chat/browser/form/notifications/email/enrollment/compose/mail_inbox`，與 `--inventory` 擇一。免修及購物的 `--preview` 可選 `parcel/documents/accepted/shopping`；課程可選 `after-class/mail-pending/mail-replied/application-pending/enrollment-approved/enrolled`，分別建立下課、待回信、已回信、正式申請待審、審核通過待確認及已確認入課表的進度。不指定就從新遊戲開始。`--scene` 可用場景沿用上述範例，省略時從禮齋 103 房左下角 2 床書桌前開始；測校園座標時請明確加上 `--scene campus`。

補卡開發預覽使用 `--quest 6`，`--preview` 可選 `card-lost/card-reported/card-paid/card-ready/card-replaced`，分別代表遺失、已掛失、已繳費待製卡、可領卡及已領新卡。`--phone` 另可選 `card_system/card_report/wait`。`--card-loss-in N` 指定 N 分鐘遊戲時間後遺失，0 為立即發現；`--no-card-loss` 停用自動遺失。指定場景、座標、任務或介面的開發預覽預設不安排隨機遺失，除非明確提供 `--card-loss-in`；一般 `python main.py` 新遊戲則自動安排。

報修開發預覽使用 `--quest 7`；`--preview repair-fault/repair-filed/ending` 分別為發現故障、已取得報修紀錄、七任務完成待回書桌。`--phone` 另可選 `repair_home/repair_form/repair_track/repair_record`。

驗證涵蓋真實 SVG 圖層、三種樹木、道路／障礙重疊、施工與圍欄優先級、校地範圍、巢狀變換與孔洞、出生點與任務點、碰撞滑動、移動速度、任務觸發與鏡頭。渲染另檢查固定素材、前後遮擋與透明度過渡、外圍森林與施工純白；近景、全圖及各地標預覽仍需逐張目視檢查。中文介面優先採系統微軟正黑體，其他系統請安裝 Noto Sans CJK 字型。
