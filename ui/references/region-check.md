# 逐區對照原稿

重建或移植有原稿的 UI 時，每一個引擎、指定畫面和有對應原稿的狀態都要跑。由代理建立清單、看圖、修正和複驗。作者只需提供原稿與需求。先保存原稿，不要拿拆件底圖、輸出計畫、其他引擎畫面或上一版成品當標準。

## 先量再做

從原稿的左上角開始，以原始像素記下所有區域。按頂欄、側欄、主區、底欄和四角掃過全幅，再逐一列出每個重複格、標籤、控制器圖示、按鍵提示、裝飾與底板。小圖示要獨立量，保留父區以檢查對齊、間距與合成。不能單靠輸出節點反推清單，否則漏做的元件會一起消失。每個區域記下應呈現的內容、字樣、數值、順序及判定方式。背景若在委託之外也要列出，確認它沒有被誤帶進成品。

在專案根目錄執行下列指令，取得原圖尺寸與雜湊，再填入 regions。已有清單時保留原檔。

~~~sh
python .agents/skills/mio-game-art/ui/scripts/region_check.py --init concept.png > regions.json
~~~

也可把 [concept.py](../scripts/concept.py) 的 reference 物件或 [decompose.py](../scripts/decompose.py) 的同名欄位原封保留。使用 regions 陣列，每列 key 唯一，rect 為整數 [左, 上, 寬, 高]，expect 是原稿對應的視覺判據。可重疊，聯集必須覆蓋全幅。以下只示範資料格式，實際製作要繼續拆分細節。

~~~json
{
  "reference": {"path":"concept.png","size":[400,240],"sha256":"填入原圖檔案的 SHA-256"},
  "regions": [
    {"key":"bag","rect":[0,0,400,200],"expect":"背包內的物品與數量"},
    {"key":"footer","rect":[0,200,400,40],"expect":"半透明藍色底板，左右漸淡"},
    {"key":"backIcon","rect":[310,204,32,32],"expect":"深底圓框紅色 B"},
    {"key":"backLabel","rect":[346,204,54,32],"expect":"白色 Back，與 B 垂直對齊"}
  ]
}
~~~

## 每個目標獨立驗收

在專案根目錄執行。PNG 或無損 WebP 必須同尺寸、同狀態。另有不同長寬比時先驗原尺寸，再依錨點與安全區另驗。不要把不同尺寸硬拉齊。

~~~sh
python .agents/skills/mio-game-art/ui/scripts/region_check.py regions.json engine.png > report.json
python .agents/skills/mio-game-art/ui/scripts/region_check.py regions.json engine.png --review review.json > checked.json
~~~

第一次會輸出各區像素差及 snapshot，待審時離開碼為 1。每區同時看原稿和實機的全幅及原尺寸局部。逐一讀文字、按鍵與數量，對照符號、選取、裁切、圖層順序、透光、邊緣和裝飾。不能把 expect 複製成觀察結果或一鍵全勾。建立 review.json，每區要有獨立觀察，像這樣。

~~~json
{
  "snapshot":"填入本次報告的 snapshot",
  "decisions":{
    "backIcon":{"status":"match","note":"圓形深底和紅 B 在右下角可辨，外框略細"},
    "backLabel":{"status":"mismatch","note":"Back 被截成 Ba"}
  }
}
~~~

漏審或不符時離開碼為 1。資料不合法、缺少畫面範圍或沿用舊圖判定時為 2。修正後重新擷取、逐區看圖並更新判定。只有全部符合才會回傳 0。無法確認就保留 pending。刻意改字、刪圖示或改功能要先取得作者同意，在對應區域保留原要求與核准內容。展示用說明放在畫面外。

工具會列出 RGB 及透明度的平均絕對差，範圍為 0 至 255，以及改變的像素數。若有可解釋的容許範圍，可事先為該區填 max_mae。任一差值超標會擋下通過。零值要求完全一致。沒有預設的通用美術門檻。數字無法辨識按鍵語意、字體風格或是否真的接線，必須保留人工或代理看圖結果。最後再驗清空、替換、還原及互動，分開回報視覺、幾何與行為結果。
