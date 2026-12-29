# Mio Game Art

讓 AI 代理在遊戲裡檢查畫風、拆解介面、重製獨立素材，並在實際操作中驗收。可用自己的語言下指令。

[互動示範](https://mineant.github.io/mio-game-art/) · [English](README.md) · [技能入口](SKILL.md)

## Elowen 的背包

[查看概念圖、Unity 重製畫面與三種實拍狀態](https://mineant.github.io/mio-game-art/#elowen)。本例以 ImageGen 原創選稿為基準，用 Unity uGUI 重製介面。移除左上角的六瓶藥水，再放入十二顆紫水晶，確認空格邊框和鄰格不變。

## 安裝

在使用 Codex 的遊戲專案根目錄執行以下指令。

```sh
git clone https://github.com/Mineant/mio-game-art.git .agents/skills/mio-game-art
```

要跨專案共用，可改裝到 `~/.agents/skills/mio-game-art`。兩種方式擇一。已有同名資料夾時先檢查本機修改。安裝後開新對話，附上有權使用的參考圖。

> $mio-game-art 依這張截圖在現有遊戲重製背包，排除場景背景。先在隔離預覽做一格，展示有物品、移除和替換後的畫面，再組整頁。

## 預設做法

參考圖提供版位。乾淨的原件直接沿用，被遮住或混有舊字的圖層用 ImageGen 補製。數字、焦點與操作交給目標平台。清空格子時要留下底板，確認舊圖示、數量與邊框都消失，旁邊格子也不受影響。

- [混合製作流程](ui/hybrid.md)與[拆解元件](ui/decomposition.md)
- [跨平台製作](playbooks/platform.md)與[畫風審查](playbooks/visual-audit.md)
- [選稿定位與裁切紀錄](ui/references/concept.md)與[操作驗收](playbooks/selected-screen-verification.md)

## 支援範圍

Unity 內建轉接器在 2022.3.62f3c1 的 uGUI Overlay 實測。命令列入口需要本機 Funplay MCP，會執行 Editor 程式，請先核對目標、備份和預演。網頁沿用現有遊戲。Unreal、Godot 及其他引擎提供通用定位資料及轉接指引，尚未內建專用轉接器。

生圖需要代理環境提供 ImageGen。Python 工具建議使用 Python 3.11，在技能根目錄執行 `python -m pip install -r requirements.txt`。其他相依項及離線測試見[安裝需求](README.md#requirements)。
