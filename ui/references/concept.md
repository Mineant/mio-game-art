# 從已選概念圖直接製作原生 UI

已委託原生實作且有選稿時自動走這條路。全程不需 HTML。只討論流程時口頭示範即可。讀取原圖像素尺寸、實際畫面範圍及專案指引。先確認哪些是 UI、背景、影片覆蓋、游標和除錯資訊。保留原圖座標系，即使排除背景也不裁掉畫面原點。

## 拆件時保留位置

先按[混合製作流程](../hybrid.md)決定各層來源。rect 只描述位置，重製素材用 sprite 與必要的 assetRect，只有確定要直接裁圖才填 crop。由代理盤點可重用元件，按父層和繪製順序分批寫 regions.json。先用專案拆圖腳本、圖層匯出或既有裁切紀錄。只有平面圖就由代理看原圖量代表元件、格距、可視邊界，對照疊圖修正。腳本不會自行理解單張圖的語意。路徑相對專案根目錄。範例為四種獨立用法。

~~~json
[
  {"key":"Badge","rect":[210,90,48,48],"sprite":"Assets/UI/Badge.png","assetRect":[4,4,48,48]},
  {"key":"LabelSlot","rect":[272,90,140,48]},
  {"key":"Inset","rect":[42,80,64,64],"crop":"Assets/UI/Inset.png"},
  {"key":"Marker","sprite":"Assets/UI/Marker.png"}
]
~~~

- rect 是原稿左上 x、y、寬、高。透明圖加邊後，assetRect 指定素材內與 rect 對應的部分，工具反算整張圖的位置。去邊時同步縮小原稿 rect 並移動原點。不同密度用實際輸出圖尺寸。每個 key 在該批唯一。
- 無圖層的矩形提供原生容器。需要文字、按鈕、清單、3D 預覽、地圖、數值、焦點及輸入等，依專案工具建原生元件、綁資料、驗操作。重複格子做模板。既有物件使用 boxes 輸出搭配新 inspect 的 ID 修改，保留原接線。
- crop 只對確認可原樣取用的獨立矩形用整數像素直接裁切。立即寫入指定新 PNG，需已有目錄和寫入授權。先在工作區測試，發生錯誤先查已產生的檔案。背景混色、遮擋、文字或發光跨界時，改用乾淨 sprite 或依美術技能拆製。不要把整頁貼回遊戲。
- 只有 sprite 沒有 rect 時才做比圖。對重複圖案、純色、縮放、遮擋和重畫素材保守處理。先用已知排版和來源資料。

## 執行與核對

從專案根目錄執行 [concept.py](../scripts/concept.py)，Python 3.9+ 和 Pillow。只有搜尋及完整測試需要 numpy、opencv-python 或 opencv-python-headless。下例用 PowerShell 7，$c 指腳本絕對路徑。中間檔放在專用工作目錄，疊圖使用新檔名。原稿、版本 1 JSON 和獨立素材一起保留，包含相對路徑、尺寸、SHA-256、來源與候選分數。檔案有變就重新量測。

~~~powershell
python -B $c record Art/approved.png regions.json overlay.png > draft.json
python -B $c review draft.json Marker > layout.json
python -B $c boxes layout.json 1920 1080 > boxes.json
~~~

原稿與圖層密度不同時，可在 record 指定 --search-size 1920 1080 將搜尋畫布對準素材密度，或 --scales 0.5 1 2 搜尋多種倍率。候選轉回原稿座標。檢查 overlay.png 與 JSON 排序編號。青色是來源矩形，橙色是仍待核對的候選，紅色或無框需重新量測。代理逐件核對身分、狀態與周圍關係後才用 review 列出通過的 key。弱、重複或錯誤結果需獨立量得 rect 後重新 record，已裁的 PNG 改用 sprite。沒有搜尋就直接用 draft.json。未解決項目會阻止整批轉換。

boxes 適用各平台，預設等比置中 contain，原稿對應整個可視區。只在確定要雙軸拉伸時使用 --fit stretch。轉換以完整畫面為準，父層只決定物件歸屬。局部選稿需另加目標區偏移。正式版逐個檢查錨點、安全區及其他畫幅。

## Unity 新建一批

依 [Unity 操作說明](unity.md)確認匯入及備份。先取得 inspect.json 和現有父物件 $parent。使用相同 fit。以下先產生請求，再透過 Editor 預演。

~~~powershell
python -B $c plan layout.json inspect.json $parent > request.json
python -B $entry --port $port request.json
~~~

核對後依授權將原請求的 op 改成 apply 送出。等待穩定重新 inspect 至 after.json。重載後重新辨認父節點。不要重用舊 ID 或重送建立。不能將這些工作階段欄位存入素材紀錄。

~~~powershell
python -B $c verify layout.json after.json $parent
~~~

verify 按父層、唯一名稱、啟用及圖片路徑回查，報告 x、y、寬、高的最大絕對像素差。回讀仍需搭配 Game View 核對實際可見性、層級、文字、遮罩和互動。回歸測試用 python -B 執行 [test_concept.py](../scripts/test_concept.py)。
