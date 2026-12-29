---
name: mio-game-art
description: "Cross-platform game art direction, style review, sprites, CG, VFX, game feel and editable UI/HUD creation. Use for hybrid UI reconstruction, screenshot decomposition, crop metadata, automatic reference positioning, native UI adapters and visual verification in Unity, web games, Unreal, Godot or other engines. 畫風校準、遊戲美術、拆圖、原生介面與跨平台移植。"
---

# Mio Game Art

涉及音效時先查專案音效工作流程。只做視覺時保持原有聲音。

先確定玩家在這一幕要認出什麼、感到什麼、接著做什麼。把作者選定的部分保留下來。作者只要審查、方向、概念、單件或預覽時，交到指定範圍。審查時不改遊戲。

## 先定判據

1. 查當前可玩入口、最近的作者留言、最後選稿和實際畫面。區分作者認可的畫法、構圖、角色身分、氣氛及暫用檔。新版意見只改它指到的範圍。找不到作者正例時，說清採用哪個暫定參照和理由。
2. 按目前作品建立風格基準，先核對已認可的實機畫面、原件及用途。不同作品各自立基準。
3. 全面審查、校準或多畫面交付先讀[實機畫風審查](playbooks/visual-audit.md)。**先寫出基準與證據範圍，再開始評判。** 收到新票時保存原票、改票和定位，另標推論。相同圖換位置要重新看。校準用過的資料不得充作盲測。
4. 依專案設計準則統整取捨。作者明確指示優先。

## 每一次都先看全景

- **找對對象。** 用玩家的顯示尺寸看未畫框全幕，記下第一眼落點，再框定物件、前後層與近鄰。放大檢查原圖後回全幕核對。把圖心、框、文字、底板和發光分開。若批評指向相鄰層，保留原話，單獨處理該層。
- **比畫法。** 同用途找一個接受例和一個反例，交代差在主輪廓、內外線、色塊、暗面、邊光、材質、細節密度或動勢的哪一處。可讀性、完成度和漂亮的光影都不能抵銷畫法偏離。先判最小可改單位。
- **比同框。** 查相對尺度、透視、落地、遮擋、色溫、明暗、留白與視線順序。小物件要看縮到遊戲尺寸後哪些線黏在一起。畫法可用而同框違和，先試位置、尺寸、合成和附近干擾。把操作、資訊設計和美術判斷分列。
- **交付能複核的結論。** 區分「符合」「放進畫面才違和」「畫法不符」「不確定」。沒看見的列「待驗」。每個問題連到證據和可驗證的最小修正。不要因同檔一處有問題就要求全域替換。只有定格時不判動作節奏或混音。
- **製作時回到同一幕。** 在受託版本中用相同存檔、狀態、尺寸和鄰物比改前後，順查其他共用位置。保住作者指定的鏡位和操作位置。新 CG 先把臉、手和衣物跟遊戲人物對照，確認畫法後才擴到整組。

## 動作與聲音

先以原速、實際混音看準備、出手、接觸、結果和恢復，再逐格對事件和聲音起點。武器還沒碰到就亮命中光時，先修接觸時刻與反作用力。親自聽候選音效和遊戲混音，逐層比較方向與重量。熟手連續操作時，鏡頭和餘韻要讓得出下一個提示。

## 先確認作品與平台

依委託、專案指引、實際入口及執行環境辨識目的地。分清參考圖來源、開發引擎、UI 系統與玩家裝置。移植時分開查來源及目的地。沒有現成作品時用指定目標與選稿立基準。審查或單件美術不必建立引擎環境。需要進遊戲時按[跨平台製作與驗收](playbooks/platform.md)選用專案既有工具。

## UI 與 HUD

- **有選稿的重建與移植必做[逐區原稿驗收](ui/references/region-check.md)。** 依原圖列出完整範圍與細項，逐平台跑 region_check.py，檢查每個區域和實機截圖。漏審、提示錯置、未核准的替換或缺件要先修正再交付。位置回讀和狀態還原另驗。

- 建立、修改、移植可操作畫面時，依[UI 工作流程](playbooks/ui-workflow.md)預設採用[跨平台混合製作](ui/hybrid.md)。截圖用來定位，優先沿用乾淨原件，缺損或混層的美術用 ImageGen 拆製。動態內容由目標平台獨立呈現，先驗清空與替換再量產。有截圖或選稿先由代理[拆解元件](ui/decomposition.md)，再用[內建定位與轉接工具](ui/adapter.md)預演、組裝、回讀。目的地是原生 UI 時直接在該平台製作，不需先建立 HTML。
- 只要求拆解、素材、概念或評審時停在指定交付物。只要求座標或轉接器時直接讀[定位工具](ui/adapter.md)，不用重做美術。
- **Unreal** 確認 UMG 與版本後，依[Unreal 操作說明](ui/references/unreal.md)使用內建 Editor 外掛建立新的 Widget Blueprint。已有介面、Slate 或不相容版本先查原生專案工具。
- **Godot** 目標為 Control 時，依[Godot 操作說明](ui/references/godot.md)使用內建 GDScript 產生新的可編輯場景，交由專案負責縮放和輸入。
- **其他引擎** 先重用專案現有能力。若缺少相容介面且可確認 API，依[轉換層指南](ui/references/author-adapter.md)在委託範圍內補齊並實測。
- **現行 HTML 遊戲**需要改動時在原遊戲改，從玩家入口按[瀏覽器操作驗收](playbooks/selected-screen-verification.md#可操作的-html-試稿)重玩。使用實際輸入和音軌。只有明確指定定格還原時才用[靜態 HTML](playbooks/static-html.md)。
- **Unity** 用 [Unity 試玩流程](playbooks/unity-iteration.md)在同一段 Play 中重播，核對 Game View 和實際狀態。優先沿用可用的 Hot Reload。

## 何時主動提供多個方向

作者交給你決定時，自行比較仍開放的做法，選定後做進受託的版本。明確修正直接做一版對照原稿。作者要親自選時，才用[候選批次](playbooks/candidate-batch.md)提供編號穩定、可直接比較的實物。指定數量、預算和停點優先。

已選原圖只改待選部分。動效用同一事件的原速片段，音色用可試聽樣本。改合作方式或挑長期畫風才讀[迭代約定](references/iteration-agreement.md)。

## 按交付物查方法

| 工作 | 方法 |
|---|---|
| 畫風校準、全素材複審 | [實機畫風審查](playbooks/visual-audit.md) |
| 視覺方向 | [參考拆解](playbooks/reference-brief.md)、[完整畫面與選單](playbooks/game-screen-concepts.md) |
| 劇情插圖、跨章連戲與按編號重畫 | [敘事 CG](playbooks/narrative-cg.md) |
| 宣傳和人物 | [氣氛主視覺](playbooks/mood-key-art.md)、[角色肖像](playbooks/character-portrait.md) |
| 圖示、Sprite、去背、局部重畫 | [獨立素材](playbooks/isolated-assets.md)、[選稿修改與畫質重建](playbooks/selected-image-edit.md) |
| Unity 戰鬥特效 | [Shuriken 與參考影片](playbooks/vfx-workflows.md#完整參考影片與-shuriken)、[特效判讀](references/vfx-judgment.md) |
| 重播和驗收 | [操作與時序](playbooks/selected-screen-verification.md)、[評論與交付](playbooks/review-delivery.md) |
| 作者要求逐項比較手感 | [整段試玩](playbooks/game-feel.md) |

## 留下可接續的原件

沿用專案紀錄。多輪選稿或交接才補一份紀錄，保存目標、採用版本、取捨和下一步。普通修改免建報告。

生圖先確認環境有提供 ImageGen 並讀取其使用說明。無法生成時標明限制。實際附上圖片，保留原檔、提示詞、附圖順序與用途、工具回傳和原始輸出。將首次交稿和後來裁切、疊圖、混合的成品連回來源。用 `python <mio-game-art>/scripts/inspect_art.py <image.png>` 核對尺寸、雜湊、透明度和可見邊界。路徑從本技能目錄起算。

把外部說法、實際觀察和作者選擇分開。只有經實作支持的通用方法才寫回專篇。
