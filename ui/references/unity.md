# Unity uGUI 轉接器

內建[描述檔](../adapters/unity-ugui/adapter.json)中的檔名相對於描述檔。使用 [Python 入口](../adapters/unity-ugui/adapter.py) 和 [Editor 核心](../adapters/unity-ugui/Overlay.cs)。兩者都在技能內，不必把檔案複製到遊戲專案。

## 先探測

1. 讀專案指引及當次 Editor 連線。核對實際專案路徑、版本、指定畫面與 UI 系統，確認沒有正在編譯或切換模式。遵守該專案的髒場景、備份、Undo、接線與保存流程。沒有 Canvas 就先依專案慣例建立原生根容器。不要為了使用本工具切換場景、啟用其他 Canvas 或重建作者的 UI。
2. 在目標專案根目錄使用 Python 3.9 以上。從當前 Funplay MCP 設定及 Editor 的執行狀態核對實際本機埠。不能依賴上次的埠。入口需要 get_editor_state、execute_code、get_task。其他 Unity Editor 主機可透過自己的 Editor 指令呼叫 MioOverlay.Run，提供原生 Undo 建立與修改回呼。尚未驗收其他主機。
3. 以 UTF-8 JSON 檔或標準輸入傳入一個請求。下例中的 $entry 是上述入口的絕對路徑，$port 是已確認的埠。stdout 是 JSON，stderr 是工作 ID。發生逾時先按工作 ID 查詢及讀回，不能盲目重送寫入。

~~~powershell
'{"op":"probe"}' | python -B $entry --port $port -
python -B $entry --port $port request.json
~~~

probe 回傳場景、模式、Unity 版本及 Canvas 清單。檢查目的地後用本次 Canvas 的 GameObject ID 執行 inspect。ID 可為負數。以下數字是範例，每次都取新值。

~~~json
{"op":"inspect","root":101}
~~~

確認目前全幅 Game View 和 width、height、根矩形吻合，先排除編輯器邊框或縮圖比例。rows 提供 ID、父層、同層排序 sibling（從 0 開始）、名稱、類型、啟用狀態、錨點與 pivot、圖片來源、阻擋原因和左上角像素矩形。矩形不代表實際可見、遮罩或點擊範圍。讀取不強制排版。等待畫面穩定再讀。不要以名稱作唯一識別。

## 建立和修改

先用 plan 驗證整批。把下列 root、snapshot 和節點 ID 換成本次 inspect 的值。box 依次為 x、y、寬、高。id 修改既有矩形，parent 加 name 在既有父層建立子物件，加 sprite 建立非射線目標的原生 Image。sprite 是專案內已匯入且只有一張 Sprite 的資產。先建立容器、重讀取得 ID，下一批再建立其子物件。

~~~json
{
  "op":"plan",
  "root":101,
  "snapshot":"從本次 inspect 原樣帶入",
  "changes":[
    {"id":102,"box":[120,80,400,36]},
    {"parent":103,"name":"Badge","sprite":"Assets/UI/Badge.png","box":[48,72,56,56]}
  ]
}
~~~

核對預演、來源圖和原生物件後，在受託範圍內將 op 改成 apply。先備份並列出受影響物件。移動父層可能連帶移動子層。新物件預設固定左上，既有物件保留 anchors、pivot、縮放和旋轉。需要其他響應式行為、文字、按鈕、九宮格、選單接線時，沿用原生元件工具。若 Sprite 需保留設計師指定邊框或 prefab 結構，先建立原生元件，這裡只改矩形。

apply 回傳 before 和 after。下一幀重做 inspect，檢查指定四邊、其他元素和實際截圖。組內幾何驗證失敗會嘗試回滾。需要撤回時先核對目前仍是本次 Undo 群組，再用 Editor 復原。工具不自動存檔。依專案規範存檔和重新驗證。Play Mode 僅供預覽，持久修改在 Edit Mode 進行。不要把舊 snapshot、埠、工作 ID 或物件 ID 存入共用設定。

## 限制與證據

只處理現在作用中場景、主顯示器、已啟用的 Screen Space Overlay，及座標軸對齊、正縮放的元件。受控欄位、動畫、停用目標、旋轉與鏡射路徑會保守拒絕。自訂腳本仍可能在下一幀覆寫位置。UI Toolkit、Camera、World Space、Prefab Stage 及其他顯示器另走[平台指南](author-adapter.md)。離線或 MCP 沒開放命令時先排查工具。缺少這些條件不能推斷專案需要重寫轉接器。

Unity 2022.3.62f3c1、Funplay 0.7.8。兩個專案做唯讀探測。隔離專案使用 800×450 參考尺寸、非等比縮放的父層及兩個同名 Image。以 ID 指定一個，保留非中央 pivot 和分離錨點，另建一個帶有引號和中文名稱的 Sprite Image。拒絕 Layout Group 受控的批次與失效快照。這些證據只涵蓋上述組合，其他專案要先核對自身能力。

實機重開後在 2560 × 1440 量測。兩個程式校準用色塊的左上矩形分別為 [200,150,180,92] 和 [485,270,132,80]，截圖四邊誤差均為 0 px。重複套用相同矩形未弄髒場景，錯誤的專案連線在執行前被拒絕。
