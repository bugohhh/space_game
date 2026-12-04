"""
main.py — 遊戲主程式（執行這個檔案就能開始玩）
============================================
遊戲流程：用一張「待辦清單」self.steps，一個畫面接一個畫面播放：
  menu 標題 → chat 序章對話 → box 操作教學
  → 每一關：box 關卡敘述 → chat 開場對白 → playing 戰鬥 → chat Boss 對白
           → choice 選擇（有的話）→ chat 結尾對白
  → 判斷結局 → chat 結局對話 → win 結束畫面
  關卡四選「放下武器」→ 多一段 survive（撐過稀疏彈幕）
  戰鬥中心用完 → gameover，按空白鍵從這一關的開頭重來
戰鬥本身寫在 battle.py（小怪、小船、Boss），Boss 寫在 bosses.py。

畫面（self.state）：menu、chat、box、playing、choice、gameover、win
操作：方向鍵或 WASD 移動、空白鍵射擊／翻對話、X 種花、1 2 3 換射擊物、P 暫停、ESC 離開
大地圖：方向鍵選關卡、空白鍵進入（也可以用滑鼠點）
"""
import asyncio
import json
import os
import sys
import pygame

import settings as S
import assets as A
import sprites as SP
from battle import Battle
from levels import PROLOGUE, TUTORIAL, LEVELS, ENDING_A, ENDING_B

# 存檔固定放在遊戲資料夾裡（不管從哪個資料夾執行遊戲）
SAVE_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "save.json")
CONTINUE_BUTTON = pygame.Rect(S.CONTINUE_BUTTON)
MAP_BUTTONS = [pygame.Rect(spot["button"]) for spot in S.MAP_SPOTS]
CONFIRM_KEYS = (pygame.K_SPACE, pygame.K_RETURN)
INPUT_DELAY = 400   # 換畫面後多少毫秒內不接受按鍵，避免戰鬥中狂按空白鍵把對話直接跳過
WEB = sys.platform == "emscripten"   # True = 在瀏覽器裡跑（pygbag 網頁版）


# ---------------- 存檔的讀寫 ----------------
# 電腦版：寫在 save.json；網頁版：寫在瀏覽器的 localStorage（關掉網頁再開還在）
def read_save_text():
    """讀出存檔文字，沒有存檔就回傳 None。"""
    if WEB:
        import platform
        return platform.window.localStorage.getItem("lighthouse_save")
    if not os.path.exists(SAVE_FILE):
        return None
    with open(SAVE_FILE, "r", encoding="utf-8") as f:
        return f.read()


def write_save_text(text):
    """把存檔文字寫進去。"""
    if WEB:
        import platform
        platform.window.localStorage.setItem("lighthouse_save", text)
        return
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        f.write(text)


class Game:
    def __init__(self):
        pygame.init()
        try:
            pygame.mixer.init()
        except pygame.error:
            pass  # 沒有音效裝置也能玩
        self.screen = pygame.display.set_mode((S.WIDTH, S.HEIGHT))
        pygame.display.set_caption(S.TITLE)
        self.clock = pygame.time.Clock()

        SP.load_all_images()
        self.sounds = {k: A.load_sound(k) for k in S.SOUNDS}
        A.play_music()
        self.font_big = A.font(30)
        self.font = A.font(20)
        self.font_chat = A.font(17)
        self.font_small = A.font(14)

        # 介面圖片
        self.backgrounds = {}
        self.portraits = {}
        self.box_img = A.load_raw(S.IMAGES["narration_box"])
        self.button_img = A.load_raw(S.IMAGES["choice_button"])
        arrow = A.load_raw(S.IMAGES["next_arrow"])
        self.arrow = pygame.transform.smoothscale(arrow, (64, 55)) if arrow else None
        self.shade = pygame.Surface((S.WIDTH, S.HEIGHT), pygame.SRCALPHA)
        self.shade.fill((0, 0, 0, 120))   # 蓋在背景上的半透明黑色，讓字比較清楚

        self.running = True
        self.score = 0
        self.steps = []
        self.menu_pick = 0
        self.save_data = self.load_save()
        self.set_state("menu", "bg_title")

    # ---------------- 存檔與讀檔 ----------------
    def load_save(self):
        """讀取存檔（若沒有存檔或格式損毀則回傳 None）。"""
        try:
            text = read_save_text()
            if not text:
                return None
            data = json.loads(text)
            if isinstance(data, dict) and "map_index" in data:
                return data
        except (OSError, ValueError):
            pass
        return None

    def write_save(self):
        """將目前最高進度寫入 save.json。"""
        data = {
            "map_index": self.map_index,
            "highest_unlocked": self.highest_unlocked,
            "score": self.score,
            "boats_saved": self.boats_saved,
            "boats_total": self.boats_total,
            "choices": {str(k): v for k, v in self.choices.items()},
        }
        try:
            write_save_text(json.dumps(data, ensure_ascii=False, indent=2))
            self.save_data = data
        except OSError:
            pass

    def continue_game(self):
        """從存檔繼續遊戲，直接進入上次解鎖的大海圖進度。"""
        data = self.load_save()
        if not data:
            return
        self.score = data.get("score", 0)
        self.highest_unlocked = min(data.get("highest_unlocked", 0), len(LEVELS) - 1)
        start_idx = min(data.get("map_index", self.highest_unlocked), len(LEVELS) - 1)
        self.boats_saved = data.get("boats_saved", 0)
        self.boats_total = data.get("boats_total", 0)
        raw_choices = data.get("choices", {})
        self.choices = {int(k): v for k, v in raw_choices.items()}
        self.steps = self.level_steps(start_idx)
        self.next_step()

    # ---------------- 小工具 ----------------
    def set_state(self, state, background=None):
        self.state = state
        self.state_time = pygame.time.get_ticks()
        if background:
            self.background = self.bg(background)
        if state == "menu":
            self.save_data = self.load_save()
            self.menu_pick = 1 if self.save_data else 0

    def bg(self, key):
        """讀背景圖（讀過的會記住，不用每次重讀）。"""
        if key not in self.backgrounds:
            self.backgrounds[key] = A.load_image(key, (S.WIDTH, S.HEIGHT), A.draw_background)
        return self.backgrounds[key]

    def portrait(self, name):
        if name not in self.portraits:
            self.portraits[name] = A.load_portrait(name, S.PORTRAIT_SIZE)
        return self.portraits[name]

    @staticmethod
    def split_line(line):
        """把「角色：台詞」拆成 (角色, 台詞)；旁白或沒有角色名就回傳 ("", 台詞)。"""
        if "：" in line:
            name, text = line.split("：", 1)
            if name == "旁白":
                return "", text
            if len(name) <= 8:
                return name, text
        return "", line

    # ---------------- 流程控制 ----------------
    def new_game(self):
        self.score = 0
        self.highest_unlocked = 0
        self.choices = {}        # 每次選擇選了 "A" 還是 "B"
        self.boats_saved = 0     # 救出的小船數（之後做好救船玩法再累加）
        self.boats_total = 0     # 出現過的小船數
        self.steps = [
            ("chat", PROLOGUE, "bg_prologue"),
            ("box", TUTORIAL, "bg_prologue", "操作教學"),
        ] + self.level_steps(0)
        self.next_step()

    def level_steps(self, start, replay=False):
        """從第 start 關（0 = 第一關）開始，一直到結局的所有畫面。"""
        steps = []
        stop = start + 1 if replay else len(LEVELS)
        for i in range(start, stop):
            level = LEVELS[i]
            bg = level["background"]
            if not replay:
                steps.append(("map", i))
            steps.append(("level", i))
            steps.append(("box", level["narration"], bg, level["name"]))
            steps.append(("chat", level["intro"], bg))
            steps.append(("playing", bg))
            steps.append(("chat", level["boss_talk"], bg))
            if level["choice"]:
                steps.append(("choice", level["choice"], bg))
            steps.append(("chat", level["outro"], bg))
        if not replay:
            steps.append(("ending",))
        else:
            steps.append(("replay_done",))
        return steps

    def next_step(self):
        """從待辦清單拿出下一個畫面，切換過去。"""
        while self.steps:
            step = self.steps.pop(0)
            kind = step[0]
            if kind == "map":
                self.map_index = step[1]
                self.map_pick = step[1]   # 鍵盤選關的游標，一開始指著目前這一關
                self.highest_unlocked = max(self.highest_unlocked, self.map_index)
                self.write_save()   # 抵達新關卡大海圖時自動存檔
                self.set_state("map", "sea_map")
                return
            elif kind == "level":
                self.start_level(step[1])
            elif kind == "replay_done":
                self.score = self.level_start_score
                self.boats_saved, self.boats_total = self.level_start_boats
            elif kind == "ending":
                ending = ENDING_A if self.good_ending() else ENDING_B
                self.steps = [("chat", ending["lines"], ending["background"]),
                              ("win", ending["name"], ending["background"])] + self.steps
            elif kind == "chat" and step[1]:          # 沒有對話的段落就跳過
                self.start_chat(step[1], step[2])
                return
            elif kind == "box" and step[1]:
                self.start_box(step[1], step[2], step[3])
                return
            elif kind == "playing":
                self.battle = Battle(self, LEVELS[self.level_index])
                self.set_state("playing", step[1])
                return
            elif kind == "survive":   # 關卡四選「放下武器」後要撐幾秒
                self.battle = Battle(self, LEVELS[self.level_index], survive_time=step[1])
                self.set_state("playing", step[2])
                return
            elif kind == "choice":
                self.start_choice(step[1], step[2])
                return
            elif kind == "win":
                self.ending_name = step[1]
                self.set_state("win", step[2])
                return
        self.set_state("menu", "bg_title")

    def start_level(self, index):
        self.level_index = index
        self.level_start_score = self.score            # 重來時分數回到這裡
        self.level_start_choices = self.choices.copy()
        self.level_start_boats = (self.boats_saved, self.boats_total)

    def retry_level(self):
        """命用完：從這一關的關卡敘述重新開始。"""
        self.score = self.level_start_score
        self.choices = self.level_start_choices.copy()
        self.boats_saved, self.boats_total = self.level_start_boats
        self.steps = self.level_steps(self.level_index)
        self.next_step()

    def good_ending(self):
        """結局 A：每個選擇都選 A，而且救出足夠多的小船。"""
        all_a = all(c == "A" for c in self.choices.values())
        if self.boats_total == 0:
            saved_enough = True   # 戰鬥還沒有小船，先當作有達到
        else:
            saved_enough = self.boats_saved / self.boats_total >= S.GOOD_ENDING_SAVE_RATIO
        return all_a and saved_enough

    # ---------------- 主迴圈 ----------------
    async def run(self):
        while self.running:
            self.clock.tick(S.FPS)
            self.step(pygame.event.get())
            await asyncio.sleep(0)   # 網頁版需要：每一幀讓瀏覽器喘口氣，不然網頁會卡住
        pygame.quit()

    def step(self, events, keys=None):
        """處理一個畫面（一幀）：讀輸入 → 更新 → 畫圖。keys 是測試用的假按鍵，平常不用給。"""
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if not WEB:              # 網頁版不能關視窗，按 ESC 遊戲會停住，所以不理它
                        self.running = False
                else:
                    self.on_key(event.key)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.on_click(event.pos)
            elif event.type == pygame.MOUSEMOTION:
                if self.state == "choice":
                    for i, rect in enumerate(self.choice_rects):
                        if rect.collidepoint(event.pos):
                            self.choice_pick = i
                elif self.state == "menu" and self.save_data:
                    if pygame.Rect(S.START_BUTTON).collidepoint(event.pos):
                        self.menu_pick = 0
                    elif CONTINUE_BUTTON.collidepoint(event.pos):
                        self.menu_pick = 1

        if self.state == "playing":
            result = self.battle.update(keys or pygame.key.get_pressed())
            if result == "win":
                self.next_step()
            elif result == "menu":
                self.set_state("menu", "bg_title")
            elif result == "lose":
                if self.level_index < self.highest_unlocked:
                    self.score = self.level_start_score
                    self.boats_saved, self.boats_total = self.level_start_boats
                    self.steps = self.level_steps(self.highest_unlocked)
                    self.next_step()
                else:
                    self.set_state("gameover")
        self.draw()

    def on_key(self, key):
        if pygame.time.get_ticks() - self.state_time < INPUT_DELAY and self.state != "menu":
            return
        if self.state == "playing":
            self.battle.on_key(key)
        elif self.state == "menu":
            if key in (pygame.K_UP, pygame.K_w):
                self.menu_pick = 0
            elif key in (pygame.K_DOWN, pygame.K_s) and self.save_data:
                self.menu_pick = 1
            elif key in CONFIRM_KEYS:
                if self.save_data and self.menu_pick == 1:
                    self.continue_game()
                else:
                    self.new_game()
            elif key == pygame.K_c and self.save_data:
                self.continue_game()
        elif self.state == "map":
            # 鍵盤選關：↑ ← 往前一關、↓ → 往後一關（只能選已經解鎖的）
            if key in (pygame.K_UP, pygame.K_LEFT, pygame.K_w, pygame.K_a):
                self.map_pick = max(0, self.map_pick - 1)
            elif key in (pygame.K_DOWN, pygame.K_RIGHT, pygame.K_s, pygame.K_d):
                self.map_pick = min(self.highest_unlocked, self.map_pick + 1)
            elif key in CONFIRM_KEYS:
                self.enter_map_level(self.map_pick)
        elif self.state == "chat" and key in CONFIRM_KEYS:
            self.chat_next()
        elif self.state == "box" and key in CONFIRM_KEYS:
            self.next_step()
        elif self.state == "choice":
            if key in (pygame.K_UP, pygame.K_w, pygame.K_LEFT, pygame.K_a):
                self.choice_pick = 0
            elif key in (pygame.K_DOWN, pygame.K_s, pygame.K_RIGHT, pygame.K_d):
                self.choice_pick = 1
            elif key in CONFIRM_KEYS:
                self.pick_choice(self.choice_pick)
        elif self.state == "gameover" and key in CONFIRM_KEYS:
            self.retry_level()
        elif self.state == "win" and key in CONFIRM_KEYS:
            self.set_state("menu", "bg_title")

    def on_click(self, pos):
        if pygame.time.get_ticks() - self.state_time < INPUT_DELAY and self.state != "menu":
            return
        if self.state == "menu":
            if pygame.Rect(S.START_BUTTON).collidepoint(pos):
                self.new_game()
            elif self.save_data and CONTINUE_BUTTON.collidepoint(pos):
                self.continue_game()
        elif self.state == "map":
            for i, button in enumerate(MAP_BUTTONS):
                if button.collidepoint(pos) and i <= self.highest_unlocked:
                    self.enter_map_level(i)
                    return
        elif self.state == "choice":
            for i, rect in enumerate(self.choice_rects):
                if rect.collidepoint(pos):
                    self.pick_choice(i)
        elif self.state != "playing":
            self.on_key(pygame.K_SPACE)   # 其他畫面：點一下 = 按空白鍵

    def enter_map_level(self, i):
        """在大地圖上選了第 i 關：目前這一關就往下玩；打過的關卡就重玩一次，打完回到大地圖。"""
        if i == self.map_index:
            self.next_step()
        else:
            replay_steps = self.level_steps(i, replay=True)
            return_to_map = ("map", self.map_index)
            self.steps = replay_steps + [return_to_map] + self.steps
            self.next_step()

    # ---------------- 對話畫面（chat）----------------
    def start_chat(self, lines, background):
        self.chat_lines = lines
        self.chat_blocks = []    # 已經顯示出來的每一則對話（畫好的圖）
        self.set_state("chat", background)
        self.chat_next()

    def chat_next(self):
        """顯示下一則；全部顯示完再按就進到下一個畫面。"""
        if len(self.chat_blocks) < len(self.chat_lines):
            line = self.chat_lines[len(self.chat_blocks)]
            self.chat_blocks.append(self.make_chat_block(line))
        else:
            self.next_step()

    def make_chat_block(self, line):
        """把一句對話畫成一塊圖：頭像 + 名字 + 對話泡泡；旁白則是置中的框。"""
        name, text = self.split_line(line)
        width = S.WIDTH

        if not name:   # 旁白
            lines = self.wrap(text, self.font_chat, width - 90)
            h = len(lines) * 24 + 18
            block = pygame.Surface((width, h + 14), pygame.SRCALPHA)
            box = pygame.Rect(30, 0, width - 60, h)
            pygame.draw.rect(block, S.NARRATION_BG + (210,), box, border_radius=8)
            pygame.draw.rect(block, S.GOLD, box, 1, border_radius=8)
            for i, l in enumerate(lines):
                surf = self.font_chat.render(l, True, S.GOLD)
                block.blit(surf, surf.get_rect(centerx=width // 2, top=9 + i * 24))
            return block

        size = S.PORTRAIT_SIZE
        left = name.split("（")[0] in S.LEFT_SPEAKERS
        color = S.BUBBLE_LEFT if left else S.BUBBLE_RIGHT
        lines = self.wrap(text, self.font_chat, width - size - 70)
        bubble_w = max(self.font_chat.size(l)[0] for l in lines) + 24
        bubble_h = len(lines) * 24 + 14
        name_h = 20
        block = pygame.Surface((width, max(size, name_h + bubble_h) + 14), pygame.SRCALPHA)

        if left:
            px = 12
            bx = px + size + 12
        else:
            px = width - 12 - size
            bx = px - 12 - bubble_w
        block.blit(self.portrait(name), (px, 0))

        name_surf = self.font_small.render(name, True, S.WHITE)
        block.blit(name_surf, (bx if left else bx + bubble_w - name_surf.get_width(), 0))

        bubble = pygame.Rect(bx, name_h, bubble_w, bubble_h)
        pygame.draw.rect(block, color, bubble, border_radius=10)
        pygame.draw.rect(block, S.WHITE, bubble, 2, border_radius=10)
        ty = name_h + 16   # 泡泡尖角指向頭像
        if left:
            tail = [(bx + 2, ty - 6), (bx + 2, ty + 6), (bx - 8, ty)]
        else:
            tail = [(bx + bubble_w - 2, ty - 6), (bx + bubble_w - 2, ty + 6), (bx + bubble_w + 8, ty)]
        pygame.draw.polygon(block, color, tail)
        for i, l in enumerate(lines):
            block.blit(self.font_chat.render(l, True, S.WHITE), (bx + 12, name_h + 7 + i * 24))
        return block

    # ---------------- 框框畫面（box：操作教學、關卡敘述）----------------
    def start_box(self, lines, background, title):
        wrapped = []
        for i, line in enumerate(lines):
            if i > 0:
                wrapped.append("")   # 段落之間空一行
            wrapped += self.wrap(line, self.font_chat, S.WIDTH - 110)
        box = A.stretch_box(self.box_img, S.WIDTH - 32, len(wrapped) * 26 + 64, 22)
        for i, line in enumerate(wrapped):
            box.blit(self.font_chat.render(line, True, S.WHITE), (36, 32 + i * 26))
        self.box_surface = box
        self.box_title = title
        self.set_state("box", background)

    # ---------------- 選擇畫面（choice）----------------
    def start_choice(self, choice, background):
        self.choice = choice
        self.choice_pick = 0
        lines = self.wrap(choice["question"], self.font, S.WIDTH - 110)
        self.question_surface = A.stretch_box(self.box_img, S.WIDTH - 32, len(lines) * 30 + 60, 22)
        for i, line in enumerate(lines):
            surf = self.font.render(line, True, S.WHITE)
            self.question_surface.blit(surf, surf.get_rect(centerx=(S.WIDTH - 32) // 2, top=30 + i * 30))
        bw, bh = S.WIDTH - 80, 64
        self.button_surface = A.stretch_box(self.button_img, bw, bh, 10)
        self.choice_rects = [pygame.Rect(40, S.HEIGHT // 2 + 20, bw, bh),
                             pygame.Rect(40, S.HEIGHT // 2 + 110, bw, bh)]
        self.set_state("choice", background)

    def pick_choice(self, index):
        self.choices[self.level_index] = "AB"[index]
        survive = LEVELS[self.level_index].get("survive_if_A", 0)
        if index == 0 and survive:   # 選 A 之後要先撐過一段彈幕
            self.steps.insert(0, ("survive", survive, LEVELS[self.level_index]["background"]))
        self.next_step()

    # ---------------- 畫面 ----------------
    def text(self, msg, font, color, center):
        surf = font.render(msg, True, color)
        self.screen.blit(surf, surf.get_rect(center=center))

    @staticmethod
    def wrap(msg, font, max_width):
        """把太長的句子切成好幾行（中文逐字切）。標點符號不會出現在行首。"""
        lines, cur = [], ""
        for ch in msg:
            if font.size(cur + ch)[0] > max_width and ch not in "，。、！？；：」』）…":
                lines.append(cur)
                cur = ch
            else:
                cur += ch
        return lines + [cur]

    def draw_arrow(self):
        """右下角的「下一頁」箭頭，會上下輕輕跳動。"""
        bob = 4 if (pygame.time.get_ticks() // 400) % 2 else 0
        if self.arrow:
            self.screen.blit(self.arrow, (S.WIDTH - 76, S.HEIGHT - 70 + bob))
        else:
            self.text("空白鍵 繼續", self.font_small, S.WHITE, (S.WIDTH - 60, S.HEIGHT - 30 + bob))

    def draw(self):
        self.screen.blit(self.background, (0, 0))
        cx = S.WIDTH // 2

        if self.state == "menu":
            # 標題圖上已經有遊戲名稱和「開始」「繼續」按鈕，這裡畫閃爍箭頭指著目前選項
            pick = self.menu_pick if self.save_data else 0
            btn = CONTINUE_BUTTON if pick == 1 else pygame.Rect(S.START_BUTTON)
            if (pygame.time.get_ticks() // 500) % 2:
                x, y, w, h = btn
                cy = y + h // 2
                pygame.draw.polygon(self.screen, S.GOLD, [(x - 22, cy - 9), (x - 22, cy + 9), (x - 8, cy)])
            if self.save_data:
                saved_stage = self.save_data.get("map_index", 0) + 1
                self.text(f"↑↓ 選擇 / 空白鍵確定（存檔：第 {saved_stage} 關）", self.font_small, S.WHITE, (cx, S.HEIGHT - 18))
            else:
                self.text("按空白鍵開始", self.font_small, S.WHITE, (cx, S.HEIGHT - 18))
        elif self.state == "map":
            for i, spot in enumerate(S.MAP_SPOTS):
                position = spot["label"]
                if i == self.highest_unlocked:
                    color = S.GOLD
                elif i < self.highest_unlocked:
                    color = S.WHITE
                else:
                    color = S.GRAY
                label = self.font.render(LEVELS[i]["name"], True, color)
                label_rect = label.get_rect(center=position)
                pygame.draw.rect(self.screen, (22, 30, 58), label_rect.inflate(16, 8), border_radius=6)
                self.screen.blit(label, label_rect)
                if i == self.map_pick and (pygame.time.get_ticks() // 500) % 2:   # 鍵盤游標：閃爍的箭頭
                    x, cy = label_rect.left - 14, label_rect.centery
                    pygame.draw.polygon(self.screen, S.GOLD, [(x - 14, cy - 8), (x - 14, cy + 8), (x - 2, cy)])
            hint = "點關卡或按空白鍵進入"
            hint_surf = self.font_small.render(hint, True, S.WHITE)
            hint_rect = hint_surf.get_rect(center=(cx, S.HEIGHT - 14))
            pygame.draw.rect(self.screen, (10, 15, 35), hint_rect.inflate(12, 6), border_radius=4)
            self.screen.blit(hint_surf, hint_rect)
        elif self.state == "chat":
            self.screen.blit(self.shade, (0, 0))
            top, bottom = 16, S.HEIGHT - 80
            total = sum(b.get_height() for b in self.chat_blocks)
            y = top if total <= bottom - top else bottom - total   # 太多則就往上捲
            self.screen.set_clip(pygame.Rect(0, top, S.WIDTH, bottom - top))
            for block in self.chat_blocks:
                self.screen.blit(block, (0, y))
                y += block.get_height()
            self.screen.set_clip(None)
            self.draw_arrow()

        elif self.state == "box":
            self.screen.blit(self.shade, (0, 0))
            rect = self.box_surface.get_rect(center=(cx, S.HEIGHT // 2 + 20))
            self.text(self.box_title, self.font_big, S.GOLD, (cx, rect.top - 36))
            self.screen.blit(self.box_surface, rect)
            self.draw_arrow()

        elif self.state == "choice":
            self.screen.blit(self.shade, (0, 0))
            rect = self.question_surface.get_rect(center=(cx, S.HEIGHT // 3))
            self.screen.blit(self.question_surface, rect)
            for i, button in enumerate(self.choice_rects):
                self.screen.blit(self.button_surface, button)
                label = self.choice["AB"[i]]
                if i == self.choice_pick:
                    pygame.draw.rect(self.screen, S.GOLD, button.inflate(8, 8), 3, border_radius=6)
                    pygame.draw.polygon(self.screen, S.GOLD, [(button.x + 18, button.centery - 8),
                                                              (button.x + 18, button.centery + 8),
                                                              (button.x + 30, button.centery)])
                    self.text(label, self.font, S.WHITE, button.center)
                else:
                    self.text(label, self.font, S.GRAY, button.center)
            self.text("↑ ↓ 選擇，空白鍵確定", self.font_small, S.WHITE, (cx, S.HEIGHT - 30))

        elif self.state == "playing":
            self.battle.draw(self.screen)

        elif self.state == "gameover":
            self.screen.blit(self.shade, (0, 0))
            self.text("燈火熄滅了", self.font_big, S.RED, (cx, S.HEIGHT // 3))
            down = SP.IMAGES["player_down"]
            self.screen.blit(down, down.get_rect(center=(cx, S.HEIGHT // 3 + 80)))
            self.text(f"分數：{self.score}", self.font, S.WHITE, (cx, S.HEIGHT // 2))
            self.text("按空白鍵從這一關重新開始", self.font, S.YELLOW, (cx, S.HEIGHT * 2 // 3))

        elif self.state == "win":
            self.screen.blit(self.shade, (0, 0))
            self.text(self.ending_name, self.font_big, S.GOLD, (cx, S.HEIGHT // 3))
            self.text(f"分數：{self.score}", self.font, S.WHITE, (cx, S.HEIGHT // 2))
            self.text("按空白鍵回到標題", self.font, S.YELLOW, (cx, S.HEIGHT * 2 // 3))

        pygame.display.flip()


if __name__ == "__main__":
    asyncio.run(Game().run())
