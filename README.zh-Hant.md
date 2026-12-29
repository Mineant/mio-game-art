# Mio Game Art

**這套技能讓 AI 程式代理依照參考圖建立 Unity UI。你可以直接在 Inspector 裡繼續編輯。**

AI 看得出按鈕在截圖上的位置。要把它放進 Unity，還得考慮錨點、軸心和 Canvas 縮放，換算出相對於父物件的位置。Mio Game Art 會讀取場景，在 Unity uGUI 裡直接換算座標，省去製作 HTML 中間稿的步驟。

[觀看 Unity 示範影片](https://mineant.github.io/mio-game-art/#demo) · [安裝](#安裝) · [引擎支援](#引擎支援) · [English](README.md)

[![從奇幻背包概念圖到可編輯的 Unity uGUI 物件。Inspector 顯示藥水移除、換成水晶，再還原的過程。](docs/elowen/editor.gif)](https://mineant.github.io/mio-game-art/#demo)

## 哪些部分可以改？

[Elowen 的背包](https://mineant.github.io/mio-game-art/#elowen)裡，每一格都共用同一個 Prefab。移除左上角的藥水，數字會一起消失，格框留在原位。換上十二顆紫水晶，旁邊的藍寶石也不受影響。

| 六瓶藥水 | 清空格子 | 十二顆紫水晶 |
|:---:|:---:|:---:|
| ![藥水圖示和數量 6](docs/elowen/filled.png) | ![空格保留邊框，數量消失](docs/elowen/empty.png) | ![紫水晶圖示和數量 12](docs/elowen/replaced.png) |

對照 [ImageGen 原創概念圖](docs/elowen/concept.png)與 [Unity 重製畫面](docs/elowen/unity.png)，可以看見角色、裝備與背包各自獨立，場景背景也沒有混進介面。

## AI 如何建立場景

1. **拆解版面。** 代理標出面板、代表格和格距。[排版腳本](ui/decomposition.md)會算出其餘格子在畫面上的位置與尺寸。
2. **分離素材。** [混合製作流程](ui/hybrid.md)優先沿用乾淨原件，只裁切獨立的細節。物品遮住了格底時，代理可以用 ImageGen 補畫。
3. **定位物件。** [定位工具](ui/references/concept.md)將參考圖上的矩形換算到目標畫面。[Unity 轉接器](ui/references/unity.md)讀取 Canvas、預演變更，再依父物件座標系設定各個 `RectTransform`。
4. **接上操作並驗收。** 代理沿用專案的 Editor 工具製作 Prefab、文字和互動行為。重開場景後，對照參考圖核對位置，再到遊戲裡測試物品替換。

## 引擎支援

| 目標 | 支援範圍 |
|---|---|
| Unity uGUI | 內附 [Editor 轉接器](ui/references/unity.md)，已在 Unity 2022.3.62f3c1 實測。可在主顯示器上已啟用的 **Screen Space Overlay** Canvas 調整物件位置與大小，建立群組和使用單一 Sprite 的 Image。 |
| Unreal、Godot 與自製引擎 | 可以沿用版面資料，需另[撰寫原生轉接器](ui/references/author-adapter.md)。目前未內附。 |
| 網頁遊戲 | 在既有專案使用[瀏覽器驗收流程](playbooks/selected-screen-verification.md)。 |

## 安裝

使用 Codex 時，在專案根目錄執行以下指令。若要跨專案共用，請將目的地改為 `~/.agents/skills/mio-game-art`。

```sh
git clone https://github.com/Mineant/mio-game-art.git .agents/skills/mio-game-art
```

Unity 命令列工具會透過本機 Funplay MCP 連線執行 Editor 程式。套用變更前，先[核對專案和連接埠](ui/references/unity.md)、備份場景，並確認預演結果。

開啟新對話，附上有權使用的參考圖，再試試這段指令。

```text
$mio-game-art 請在獨立的 Unity uGUI 預覽場景重製這張圖裡的背包。
排除背景，套用前先給我看排版計畫。
先做一格，測試移除、替換和還原物品。
完成整個背包後，確認格框和鄰格都不受影響。
```

## 環境需求

使用支援 [SKILL.md](SKILL.md) 的代理並保留完整技能資料夾。生圖需要代理環境提供 ImageGen。請自備專案與素材。

建議使用 Python 3.11 虛擬環境，在技能根目錄執行 `python -m pip install -r requirements.txt`。參見[離線測試及其他相依套件](README.md#requirements)。請另外在引擎內驗收實際場景。

## 其他美術工作

[畫風審查](playbooks/visual-audit.md) · [獨立素材](playbooks/isolated-assets.md) · [角色肖像](playbooks/character-portrait.md) · [劇情插畫](playbooks/narrative-cg.md) · [Unity 特效](playbooks/vfx-workflows.md)

[回報問題](https://github.com/Mineant/mio-game-art/issues)時，請附上 UI 系統、版本、重現步驟與預期結果。發文前請移除私人路徑、憑證與未公開素材。
