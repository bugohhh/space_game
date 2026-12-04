# 遺忘之海的守燈人

照範本影片〈pygame 3小時製作一個遊戲〉擴充的 2D 射擊遊戲。

目前完成：
- **劇情部分（全部）**：標題 → 序章 → 操作教學 → 四關（關卡敘述 → 開場對白 → 戰鬥 → Boss 對白 → 選擇 → 結尾對白）→ 雙結局
- **戰鬥（全部四關）**：照劇本的玩法流程做，每關先打小怪段（40 秒），再打 Boss
  - 關卡一 迷霧港：光球打掉霧殼救小船；Boss 迷霧鯨（打頭上的燈籠，躲尾巴橫掃）
  - 關卡二 沉船墓場：紙飛機自動追蹤，撿信瓶補心；Boss 沉船船長（打胸前的信，躲進衝擊波的缺口）
  - 關卡三 鏡之群島：種子＋光之花擋子彈，鏡中的阿燈會模仿你 2 秒前的動作；Boss 完美的倒影（露出裂縫時才打得動）
  - 關卡四 風暴之眼：三種射擊物切換，打破三色回憶影像；選「放下武器」要撐過 10 秒彈幕
  - 3 顆燈芯心，心用完從這一關開頭重來；救出小船的比例會影響結局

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

操作：方向鍵或 W A S D 移動、空白鍵射擊／翻對話、X 種光之花、1 2 3 或 Q 換射擊物、P 暫停（暫停時按 M 回標題）、ESC 離開。大地圖用方向鍵選關卡、空白鍵進入。對話、選擇、大地圖也可以用滑鼠點。

進度會在每次回到大地圖時自動存成 `save.json`，下次開遊戲在標題畫面選「繼續」就能接著玩。刪掉 `save.json` 就是重新開始。

## 網頁版（用瀏覽器玩，不用裝 Python）

**直接玩：https://bugohhh.github.io/space_game/**（等它載完、點一下畫面開始）

每次推上 `main`，GitHub 會自動重新打包、更新這個網址（設定在 `.github/workflows/pages.yml`，約 2～3 分鐘）。打包進度可以在 GitHub 的 Actions 分頁看。

下面是在自己電腦打包的方法：

用 pygbag 把遊戲打包成網頁。打包設定在 `pygbag.ini`（不放進網頁的資料夾），打包結果在 `build/web/`（不會推上 GitHub）。

1. 安裝打包工具（只要一次）：
   ```
   python3 -m pip install pygbag certifi
   ```
2. 打包：
   ```
   SSL_CERT_FILE=$(python3 -m certifi) python3 -m pygbag --build --width 432 --height 768 --title "遺忘之海的守燈人" --template web.tmpl .
   ```
   （前面的 `SSL_CERT_FILE=...` 是 Mac 用 python.org 裝的 Python 才需要，不加會出現 CERTIFICATE_VERIFY_FAILED。）
3. 在自己電腦試玩（會順便重新打包）：
   ```
   SSL_CERT_FILE=$(python3 -m certifi) python3 -m pygbag --width 432 --height 768 --title "遺忘之海的守燈人" --template web.tmpl .
   ```
   再用瀏覽器開 http://localhost:8000 ，等它載完、點一下畫面開始。
   （不能用 `python3 -m http.server` 試玩：它少了 pygame 的檔案，會卡在載入畫面。）
4. 要上傳到 itch.io：第 2 步最後加上 `--archive`，會產生 `build/web.zip`，上傳這個檔案，類型選 HTML。

網頁版的存檔存在瀏覽器裡（同一台電腦、同一個瀏覽器，關掉再開還在）。中文字型用內附的思源黑體 `assets/font.otf`（SIL OFL 授權，見 `assets/font_LICENSE.txt`）。

> 執行後資料夾裡會多出 `__pycache__` 資料夾，這是 Python 自動產生的快取，可以不用理它，也可以直接刪掉，下次執行會再自動產生。分享檔案給組員時不用一起傳。

## 檔案說明：誰改哪個檔案

| 檔案 | 內容 | 怎麼改它 |
| --- | --- | --- |
| `levels.py` | 整份劇本：序章、教學、四關的敘述與對白、選擇、兩個結局 | 照格式換文字（檔案開頭有教學） |
| `assets/` 資料夾 | 圖片、音效、音樂、字型 | 放素材 |
| `settings.py` | 速度、心的數量、Boss 血量、分數等所有數值，以及素材檔名 | 直接改 |
| `sprites.py` | 玩家、射擊物、小怪、小船、敵人子彈、光之花、特效 | 新功能：新敵人、新道具加在這裡 |
| `bosses.py` | 四隻 Boss 的攻擊方式和弱點位置 | 新功能 |
| `battle.py` | 一場戰鬥：小怪段 → Boss → 拿零件、碰撞判斷、戰鬥畫面 | 新功能 |
| `main.py` | 遊戲流程（標題、對話、選擇、結局）、畫面 | 主程式 |

## 換素材

素材放在 `assets/` 資料夾，檔名都改成英文。要換圖就用同樣的檔名覆蓋過去；沒有的圖，遊戲會用程式畫的圖形代替，不會當機。

| 資料夾 | 內容 |
| --- | --- |
| `assets/backgrounds/` | `title`、`prologue`、`stage1`～`stage4`、`ending_a`、`ending_b`（9:16 直式，不用去背） |
| `assets/portraits/` | 對話頭像：`adeng` 阿燈、`owl` 領航、`master` 師父、`whale` 迷霧鯨、`captain` 船長、`reflection` 倒影、`tide` 遺忘潮（要去背） |
| `assets/ui/` | `narration_box` 旁白框、`choice_button` 選擇按鈕、`next_arrow` 下一頁箭頭（要去背） |
| `assets/battle/` | 戰鬥用的所有圖：阿燈、射擊物、小怪、小船、回憶小物、敵人子彈、Boss、燈芯心、Boss 血條、零件（要去背） |

- **還缺：信瓶**（關卡二補心用），目前是程式畫的綠色圓圈，做好存成 `assets/battle/bottle.png` 就會自動換上。
- 頭像對應哪個角色名，在 `settings.py` 的 `PORTRAITS` 改；圖檔路徑在 `IMAGES` 改。
- 字型：電腦版先用電腦裡的中文字型，找不到就用內附的 `assets/font.otf`（思源黑體）。想換字型就放一個 `assets/font.ttf`，會優先使用。

## 還沒做

- 玩家自己錄射擊音效
- 音效、背景音樂
