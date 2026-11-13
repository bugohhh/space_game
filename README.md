# 太空射擊遊戲（基礎版）

照範本影片〈pygame 3小時製作一個遊戲〉做的基礎版本，已經可以玩：飛船移動射擊、石頭旋轉掉落、爆炸、分數、血條、3 條命、補血與雙發子彈道具、3 個關卡、關卡之間的劇情對話、開始／結束／勝利畫面。

## 怎麼執行

1. 安裝 Python 3（https://www.python.org ）
2. 開終端機（Mac：終端機；Windows：命令提示字元），進到這個資料夾，安裝 pygame-ce：
   ```
   python3 -m pip install pygame-ce
   ```
   （Windows 把 `python3` 換成 `py`。用 pygame-ce 而不是原版 pygame，是因為新版 Python 3.14 裝不了原版。）
3. 執行：
   ```
   python3 main.py
   ```

操作：← → 或 A D 移動、空白鍵射擊／翻對話、ESC 離開。

> 執行後資料夾裡會多出 `__pycache__` 資料夾，這是 Python 自動產生的快取，可以不用理它，也可以直接刪掉，下次執行會再自動產生。分享檔案給組員時不用一起傳。

## 檔案說明：誰改哪個檔案

| 檔案 | 內容 | 怎麼改它 |
| --- | --- | --- |
| `levels.py` | 關卡名稱、難度、過關分數、劇情對話 | 照格式換文字 |
| `assets/` 資料夾 | 圖片、音效、音樂、字型 | 放素材 |
| `settings.py` | 速度、血量、掉寶率等所有數值，以及素材檔名 | 直接改 | 
| `sprites.py` | 玩家、石頭、子彈、道具、爆炸 | 新功能：新敵人、新道具加在這裡 |
| `main.py` | 遊戲流程、碰撞判斷、畫面 | 主程式 |

## 換素材

在 `assets/` 資料夾放入下列檔名的檔案，遊戲會自動使用；沒放的就用程式畫的圖形代替。

- 圖片：`background.png`、`player.png`、`rock.png`、`bullet.png`、`power_heal.png`、`power_gun.png`
- 音效：`shoot.wav`、`explode.wav`、`power.wav`、`die.wav`
- 背景音樂：`background_music.ogg`
- 字型（選用）：`font.ttf`。如果電腦顯示中文變成方塊，就放一個中文字型進來。

檔名可以在 `settings.py` 的 `IMAGES`、`SOUNDS` 裡改。

## 還沒做、等劇情組決定的

- 遊戲名稱（`settings.py` 的 `TITLE`）
- 真正的故事、對話、關卡數量（`levels.py` 目前是範例文字）
- 魔王關、新敵人、新武器種類
