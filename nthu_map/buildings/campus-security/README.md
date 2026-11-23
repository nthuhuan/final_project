# 駐警隊辦公室

`campus-security-1f.svg` 依使用者修正後的手繪草圖製作，保留上方入口，以及中央走道左右各兩個辦公桌區。上排 L 形桌的橫桌面位於桌區下緣，下排位於上緣，直桌面均靠中央縱向走道，椅子面向橫桌面。四區均配置電腦、電話與文件盤，桌區之間、中央與兩側保留通路。沒有等候椅。

文件櫃、印表機、飲水機、勤務公告板、掛鐘及桌上設備是使用者允許的補繪示意，不代表已確認的實際陳設。房間採遊戲比例，方向未旋轉，非實測尺寸。「辦公桌 1～4」只用於辨識桌區。

## 編輯與接入狀態

保留地板、牆面、裝飾、文字及互動點五個圖層。桌子、椅子、櫃子、印表機工作台及飲水機會阻擋角色；螢幕、電話及文件等桌上物件置於裝飾圖層。

使用者手動標記的「駐警隊」已與校園同名入口雙向接通。靠近校園入口按空白鍵進入辦公室上方門口，再放開並按空白鍵可返回同一校園位置；長按不會連續切換。導航可由辦公室出口返回校園，進出保留任務與道具狀態。

「發卡中心」互動點現已接為補發學生證的服務點，不提供傳送。完成掛失與 200 元繳費後，等待下一個工作日下午 13:00，從道具欄出示繳費收據領取新卡。原始互動點位置、形狀與 SVG 保持原樣。`campus-security-1f` 已納入啟動、預覽與校園入口圖例；地圖位置由 `nthu_quest/map_assets.py` 解析。

繪圖來源為 `tools/campus_security.py`，產生器為 `tools/build_campus_security.py`，預設遇到既有 SVG 或驗證資料即停止。後續若已手動編輯，請用 `--output-dir` 另存比對，不要覆寫原圖。

```powershell
python tools/build_campus_security.py --output-dir artifacts/campus-security/rebuilt
python tools/review_indoor.py --svg nthu_map/buildings/campus-security/campus-security-1f.svg --cases nthu_map/buildings/campus-security/campus-security-1f.validation.json --output-dir artifacts/campus-security/review
python main.py --smoke-test --scene campus-security-1f --overview --screenshot artifacts/campus-security/game.png
```

原圖通過 136 項遊戲引擎檢查，包含上方入口到四個辦公桌區與共用設備的實際行走、桌椅與外牆阻擋，以及兩個原始互動點的名稱與安全落點。入口連線、單次按鍵切換、導航、進度保留及發卡中心服務另由 `tests/test_campus_security_portals.py` 與 `tests/test_student_card_ui.py` 驗證。
