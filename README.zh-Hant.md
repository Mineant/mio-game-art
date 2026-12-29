# Mio Game Art

**用一張參考圖製作可編輯的遊戲介面。內建 Unity uGUI 與 Unreal UMG 轉接器。**

AI 看到的是像素，引擎需要的是物件階層、父層座標和縮放規則。Mio Game Art 協助代理拆分美術圖層，直接在引擎內建立可編輯的原生元件，省去 HTML 中間稿。

[Unity 示範](https://mineant.github.io/mio-game-art/#demo) · [Unreal 示範](https://mineant.github.io/mio-game-art/?engine=unreal#demo) · [安裝](#安裝) · [引擎支援](#引擎支援) · [English](README.md)

| Unity · uGUI | Unreal · UMG |
|:---:|:---:|
| [![從奇幻背包概念圖到可編輯的 Unity uGUI 物件。Inspector 顯示藥水移除、換成水晶，再還原的過程。](docs/elowen/editor.gif)](https://mineant.github.io/mio-game-art/#demo) | [![從背包概念圖到 Unreal Widget Blueprint，並在遊戲中替換藥水。](docs/elowen/unreal.gif)](https://mineant.github.io/mio-game-art/?engine=unreal#demo) |

## 哪些部分可以改？

兩個示範共用原畫、拆好的素材和位置資料。Unity 可在 Inspector 編輯格子 Prefab，Unreal 可在 Widget Blueprint 的 Designer 單獨選取圖示或數字。物品切換由示範專案的程式處理，格框和鄰格保持原位。

| 六瓶藥水 | 清空格子 | 十二顆紫水晶 |
|:---:|:---:|:---:|
| ![藥水圖示和數量 6](docs/elowen/filled.png) | ![空格保留邊框，數量消失](docs/elowen/empty.png) | ![紫水晶圖示和數量 12](docs/elowen/replaced.png) |

對照 [原始概念圖](docs/elowen/concept.png)、[Unity 畫面](docs/elowen/unity.png)與 [Unreal 實機畫面](docs/elowen/unreal.png)。[切換引擎與物品狀態](https://mineant.github.io/mio-game-art/?engine=unreal#elowen)。

## AI 如何建立場景

1. **拆解版面。** 代理標出面板、代表格和格距。[排版腳本](ui/decomposition.md)會算出其餘格子在畫面上的位置與尺寸。
2. **分離素材。** [混合製作流程](ui/hybrid.md)優先沿用乾淨原件，只裁切獨立的細節。物品遮住了格底時，代理可以用 ImageGen 補畫。
3. **放置原生元件。** [Unity 轉接器](ui/references/unity.md)把畫面矩形換算成 RectTransform。[Unreal 轉接器](ui/references/unreal.md)將相同矩形換算成新 Widget Blueprint 裡的 Canvas Panel Slot。
4. **接上操作並驗收。** 代理使用專案程式接上互動，重開儲存的介面，在不同尺寸下核對實際畫面。

## 引擎支援

| 目標 | 支援範圍 |
|---|---|
| Unity uGUI | 內附 [Editor 轉接器](ui/references/unity.md)，已在 Unity 2022.3.62f3c1 實測。可在主顯示器上已啟用的 **Screen Space Overlay** Canvas 調整物件位置與大小，建立群組和使用單一 Sprite 的 Image。 |
| Unreal UMG | 內附 [Editor 外掛](ui/references/unreal.md)。已在 Windows 上以兩個 Unreal 5.9.0 C++ 專案實測，可新建等比例縮放的 Widget Blueprint，保留既有資產。 |
| Godot 與其他引擎 | 可沿用圖層與畫面矩形。若有合適的原生 API，代理可[撰寫並測試轉接器](ui/references/author-adapter.md)。每個平台都需另行驗證。 |
| 網頁遊戲 | 在既有專案使用[瀏覽器驗收流程](playbooks/selected-screen-verification.md)。 |

## 安裝

使用 Codex 時，在專案根目錄執行以下指令。若要跨專案共用，請將目的地改為 `~/.agents/skills/mio-game-art`。

```sh
git clone https://github.com/Mineant/mio-game-art.git .agents/skills/mio-game-art
```

使用 Unreal 時，代理以專案的 C++ 工具鏈[安裝並編譯內附外掛](ui/references/unreal.md)。無需 Unreal MCP 伺服器。

Unity 命令列工具會透過本機 Funplay MCP 連線執行 Editor 程式。套用變更前，先[核對專案和連接埠](ui/references/unity.md)、備份場景，並確認預演結果。

開啟新對話，附上有權使用的參考圖，再試試這段指令。

```text
$mio-game-art 請先確認專案使用的 UI 系統，在新的 Unity uGUI 場景或 Unreal UMG Widget Blueprint 重製背包。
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
