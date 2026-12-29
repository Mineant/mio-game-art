# Mio Game Art

**給 AI 助手一張介面圖，在 Unity、Unreal 或 Godot 裡得到可以繼續編輯的 UI。**

[比較三款引擎](https://mineant.github.io/mio-game-art/?compare=1) · [安裝](#安裝) · [English](README.md)

[![天鯨羅盤概念圖與 Unity、Unreal、Godot 的實機畫面，並排展示移除、替換及還原羽毛。](docs/skywhale/skywhale.gif)](https://mineant.github.io/mio-game-art/?compare=1)

## 把第二格的羽毛拿掉

[試著移除羽毛](https://mineant.github.io/mio-game-art/#test)。圖示與數量會一起消失，格框和旁邊的物品都留在原位。換上火焰碎片，再放回羽毛。

我們從[同一張生成概念圖](docs/skywhale/concept.webp)製作乾淨的面板、獨立格框、透明物品圖集和六組可獨立編輯的控制器提示。三款引擎各自輸出四張 1672 × 941 畫面。逐像素比較後，變動只出現在第二格，每款引擎還原後的畫面都與自己的起始畫面一致。點選上圖，拖動分隔線比較原圖與實機。各引擎的字型與重繪圖示仍有差異。

[比較底部控制器提示](https://mineant.github.io/mio-game-art/#prompts)。六組圖示與文字都能分開編輯。控制器提示只展示外觀，物品切換使用滑鼠點擊。

[逐區驗收工具](ui/references/region-check.md)會對照原始概念圖。這個範例檢查了 [70 個區域](docs/skywhale/regions.json)，包括每個物品格、屬性列、底欄按鍵和標籤。可查看 [Unity](docs/skywhale/unity-review.json)、[Unreal](docs/skywhale/unreal-review.json) 和 [Godot](docs/skywhale/godot-review.json) 的驗收紀錄。

| 引擎畫面 | 移除 | 替換 |
| --- | --- | --- |
| [Unity uGUI](docs/skywhale/unity-filled.webp) | [空格](docs/skywhale/unity-empty.webp) | [火焰碎片](docs/skywhale/unity-replaced.webp) |
| [Unreal UMG](docs/skywhale/unreal-filled.webp) | [空格](docs/skywhale/unreal-empty.webp) | [火焰碎片](docs/skywhale/unreal-replaced.webp) |
| [Godot Control](docs/skywhale/godot-filled.webp) | [空格](docs/skywhale/godot-empty.webp) | [火焰碎片](docs/skywhale/godot-replaced.webp) |

物品切換是這次示範另寫的程式。裝備、排序和分類頁籤只展示外觀。鯨魚和面板花紋保留在插畫裡。實際遊戲的規則、資料和事件需要依專案接線。

## 在編輯器裡看物件

Mio Game Art 讓 AI 助手把介面拆成圖層，依照格子、背包和畫布的相對位置，在引擎裡放好每個物件。

觀看 Elowen 編輯器實錄　[Unity](https://mineant.github.io/mio-game-art/?engine=unity#demo) · [Unreal](https://mineant.github.io/mio-game-art/?engine=unreal#demo) · [Godot](https://mineant.github.io/mio-game-art/?engine=godot#demo)

## 安裝

使用 Codex 時，在專案根目錄執行下列指令。個人安裝可將目的地改成 ~/.agents/skills/mio-game-art。

~~~sh
git clone https://github.com/Mineant/mio-game-art.git .agents/skills/mio-game-art
~~~

完成引擎設定後開啟新對話，附上有權使用的圖片，試試這段提示詞。

~~~text
$mio-game-art 請偵測專案的 UI 系統，用新場景或元件重建附圖的背包，保留現有畫面。
先給我看配置計畫。先做一格，讓格框、圖示、數量各自獨立。
在引擎裡移除再還原物品，確認格框保留後才做整個背包。
~~~

## 內建支援

| 設定 | 支援範圍 | 實測版本 |
| --- | --- | --- |
| [Unity uGUI](ui/references/unity.md) | 主螢幕的 Screen Space Overlay Canvas。可定位物件、建立群組與單張精靈圖片。命令列工具透過 Funplay MCP 操作，文字、圖集和按鈕可另用 Editor 程式接線。 | Unity 2022.3.62f3c1 |
| [Unreal UMG](ui/references/unreal.md) | 建立可等比縮放的新 Widget Blueprint。內附編輯器外掛，需要 Windows C++ 專案、相容編譯器與 Python 3。 | Unreal 5.9.0 |
| [Godot Control](ui/references/godot.md) | 透過 Godot 編輯器命令列和 GDScript 建立新的 .tscn 場景。 | Windows 上的 Godot 4.7.1 |

其他引擎若能透過程式操作編輯器，助手可依照[轉接器指南](ui/references/author-adapter.md)撰寫並驗證。網頁遊戲可走[瀏覽器流程](playbooks/selected-screen-verification.md)。

## 製作流程

1. [拆分圖層](ui/decomposition.md)。保留乾淨素材，用 ImageGen 補畫被遮住的部分，文字另外建立標籤。
2. [量測位置](ui/references/concept.md)。記下原圖座標和裁切偏移，避免透明留白影響位置。
3. [套用並驗證](ui/adapter.md)。轉成父物件的局部座標，讀回存檔，再檢查實機畫面、操作和其他長寬比。

助手需要能讀取 [SKILL.md](SKILL.md)。生成新圖需要 ImageGen 權限。若要使用 Python 工具，在技能目錄以 Python 3.11 虛擬環境執行下列指令。

~~~sh
python -m pip install -r requirements.txt
python -m unittest discover -s ui/scripts
python -m unittest discover -s tests
python ui/scripts/concept.py --help
~~~

[美術評審](playbooks/visual-audit.md) · [獨立素材](playbooks/isolated-assets.md) · [角色立繪](playbooks/character-portrait.md) · [劇情 CG](playbooks/narrative-cg.md) · [Unity 特效](playbooks/vfx-workflows.md)
