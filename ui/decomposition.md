# 自動拆解選稿

由代理看圖、查既有元件並決定語意。使用者交一張圖即可，不必手寫清單。腳本負責展開重複項目、換算座標和按父節點分批。只要口頭建議時直接說明。

1. 以原始全幅為基準，列入這次需要的 UI。另記世界、外部影片、浮水印與不在範圍內的內容。遮住的部分標成未知，先找其他狀態或專案原件。保留原點。先核對目標 UI 系統、平台及原有結構。
2. 從大區塊往內找視覺邊界、對齊線、相同輪廓、重複格距、捲動及裁切範圍。分清裝飾、可變文字與數值、點擊範圍、焦點及顯示動態內容的區域。看不出互動時不推定接線。對照首格、中間和末格驗證行列。遮擋時用可見間距推估並標記待驗。
3. 先用已存在元件。以一個可重用模板代表同類物件，區分共用美術和逐項資料。可伸縮框找出固定角和可伸展段。乾淨獨立素材走[拆件流程](../playbooks/isolated-assets.md)，變動文字、圖示數量和快捷鍵分開。依[混合製作流程](hybrid.md)補製缺件。只做拆解或仍無法取得素材時才預留容器並註明。既有平面裁切表可提供位置，先核對每層是否可獨立使用，再用 [record](references/concept.md)。
4. 巢狀或重複版面由代理建立 tree.json。size 是原圖像素，rect 是相對父層左上的 x、y、寬、高。grid 是行數、列數、水平和垂直起點間距。子項按繪製順序。角色有 group、image、text、control、template、viewport。只有單一葉片圖片可省 rect 以搜尋 sprite。

~~~json
{
  "size":[1280,720],
  "excluded":["世界背景"],
  "nodes":[
    {"key":"Bag","role":"group","rect":[480,120,240,340],"children":[
      {"key":"Slot","role":"template","rect":[8,24,28,28],"grid":[3,7,30,30]},
      {"key":"Weight","role":"text","rect":[8,300,210,24]}
    ]}
  ]
}
~~~

由專案根目錄用 PowerShell 7 執行。$d 指 [decompose.py](scripts/decompose.py)，$c 指 [concept.py](scripts/concept.py)。工作檔放於任務目錄。每批使用獨立名稱。

~~~powershell
python -B $d approved.png tree.json > batches.json
python -B $d approved.png tree.json --batch 0 > root.json
python -B $c record approved.png root.json root.png > root-layout.json
~~~

比對原稿雜湊、疊圖和批次清單。parent 是邏輯路徑，空陣列代表已確認的根節點。每批 regions 已轉成原稿全幅座標，勿再加父層偏移。按[裁切、搜尋與定位](references/concept.md)得到 boxes 或預演請求。先處理父層再重新讀取 ID。roles 留在 batches.json，轉接器只負責矩形和支援的圖片。文字、按鈕和預覽區由專案原生元件接手。格子座標供模板和清單核對，已有排版容器時不逐格覆寫。不要同時建立模板實例和重複的空容器。對照原圖逐批檢查遺漏和錯層，最後按[平台流程](../playbooks/platform.md)驗收。
