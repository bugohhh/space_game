"""
不開視窗的自動測試：模擬玩一輪，確認主要流程不會壞掉。
執行方式（在專案根目錄）：python3 tests/smoke_test.py
"""
import os
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import pygame  # noqa: E402
import main  # noqa: E402
import settings as S  # noqa: E402
import sprites as SP  # noqa: E402
from levels import LEVELS, ENDING_A, ENDING_B  # noqa: E402

import tempfile  # noqa: E402

main.INPUT_DELAY = 0   # 測試時不用等換畫面的延遲
main.SAVE_FILE = os.path.join(tempfile.mkdtemp(), "save.json")   # 測試用暫存檔，不會蓋掉真正的存檔


class FakeKeys:
    """假裝按著某些鍵（代替 pygame.key.get_pressed()）。"""
    def __init__(self, *pressed):
        self.pressed = pressed

    def __getitem__(self, key):
        return key in self.pressed


HOLD_SPACE = FakeKeys(pygame.K_SPACE)


def key(k):
    return [pygame.event.Event(pygame.KEYDOWN, key=k)]


def space():
    return key(pygame.K_SPACE)


def click(pos):
    return [pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos)]


def skip_to_playing(g, pick="A"):
    """一路按空白鍵翻過對話和框框，遇到選擇就選 pick，直到進入戰鬥或結束畫面。"""
    for _ in range(500):
        if g.state in ("playing", "win", "gameover"):
            return
        if g.state == "choice":
            g.step(key(pygame.K_UP if pick == "A" else pygame.K_DOWN))
            assert g.choice_pick == (0 if pick == "A" else 1)
        g.step(space())
    raise AssertionError("卡住了：" + g.state)


def auto_play(g, max_seconds=150):
    """自動打完一場戰鬥：玩家不會受傷，一直射擊，並瞬間移動到目標正下方。回傳打了幾幀。"""
    b = g.battle
    for frame in range(max_seconds * S.FPS):
        if g.state != "playing" or g.battle is not b:
            return frame
        b.player.invincible = 10
        target = None
        if b.boss and b.boss.vulnerable():
            target = b.boss.weak_rect()
        elif [x for x in b.boats if not x.rescued()]:
            target = max((x for x in b.boats if not x.rescued()), key=lambda x: x.rect.y).rect
        elif b.enemies:
            enemy = max(b.enemies, key=lambda e: e.rect.y if e.rect.y < b.player.rect.y else -999)
            target = enemy.rect
            if enemy.weakness:
                b.weapon = enemy.weakness
        if target:
            b.player.rect.centerx = target.centerx
        g.step([], HOLD_SPACE)
    raise AssertionError(f"{max_seconds} 秒內沒打完：phase={b.phase}")


def play_through(g, picks):
    """picks：每一關打完後遇到選擇時要選 A 還是 B。"""
    skip_to_playing(g)
    for i in range(len(LEVELS)):
        assert g.state == "playing", g.state
        assert g.level_index == i
        auto_play(g)
        skip_to_playing(g, picks[i])
        if g.state == "playing" and g.battle.phase == "survive":   # 關卡四選 A 之後要撐過彈幕
            assert i == 3 and picks[i] == "A"
            auto_play(g)
            skip_to_playing(g)
    assert g.state == "win", g.state


# ---------- 拆對話 ----------
assert main.Game.split_line("阿燈：我沒事。") == ("阿燈", "我沒事。")
assert main.Game.split_line("旁白：燈塔很亮。") == ("", "燈塔很亮。")
assert main.Game.split_line("霧散開，第一座燈塔出現。") == ("", "霧散開，第一座燈塔出現。")

g = main.Game()

# ---------- 標題 → 序章對話（一則一則累積）→ 操作教學 → 關卡一 ----------
assert g.state == "menu"
g.step(space())
assert g.state == "chat", g.state
assert len(g.chat_blocks) == 1
g.step(space())
assert len(g.chat_blocks) == 2
while g.state == "chat":
    g.step(space())
assert g.state == "box" and g.box_title == "操作教學", g.state
g.step(space())
assert g.state == "map" and g.map_index == 0, g.state   # 大地圖
g.step(space())                                          # 用鍵盤進入關卡
assert g.state == "box" and g.box_title == LEVELS[0]["name"]
skip_to_playing(g)
assert g.state == "playing" and g.battle.phase == "mob"

# ---------- 關卡一：真的打一場 ----------
frames = auto_play(g)
print(f"關卡一打了 {frames // S.FPS} 秒，救出 {g.boats_saved}/{g.boats_total} 艘，分數 {g.score}")
assert g.boats_total == LEVELS[0]["boat_count"]
assert g.boats_saved > 0
assert g.state == "chat"   # 打完進到 Boss 對白

# ---------- 全部打完、全選 A → 經過「撐過彈幕」→ 結局 A ----------
g.new_game()
play_through(g, ["A", "A", "A", "A"])
print(f"全破：救出 {g.boats_saved}/{g.boats_total} 艘 → {g.ending_name}")
assert g.choices == {1: "A", 3: "A"}, g.choices
if g.boats_saved / g.boats_total >= S.GOOD_ENDING_SAVE_RATIO:
    assert g.ending_name == ENDING_A["name"], g.ending_name
g.step(space())
assert g.state == "menu"

# ---------- 關卡二選 B → 結局 B ----------
g.new_game()
play_through(g, ["A", "B", "A", "A"])
assert g.ending_name == ENDING_B["name"], g.ending_name

# ---------- 結局判定：小船不夠 → 結局 B ----------
g.choices = {1: "A", 3: "A"}
g.boats_total, g.boats_saved = 10, 6
assert not g.good_ending()
g.boats_saved = 7
assert g.good_ending()

# ---------- 滑鼠點「開始」按鈕 ----------
g.set_state("menu", "bg_title")
g.step(click(pygame.Rect(S.START_BUTTON).center))
assert g.state == "chat", g.state

# ---------- 關卡四：用錯射擊物會被彈開；切換射擊物；種花 ----------
g.new_game()
g.steps = g.level_steps(3)
g.next_step()
skip_to_playing(g)
b = g.battle
assert b.phase == "boss" and b.weapon == "光球"
g.step(key(pygame.K_2))
assert b.weapon == "紙飛機"
g.step(key(pygame.K_q))
assert b.weapon == "種子"
g.step(key(pygame.K_x))
assert len(b.flowers) == 1
white = SP.Enemy("回憶", "白", 200, 400)
b.enemies.add(white)
b.shots.add(SP.Shot("紙飛機", 200, 400))
b.check_hits()
assert white.alive(), "用紙飛機打白色影像應該被彈開"
b.shots.add(SP.Shot("光球", 200, 400))
b.check_hits()
assert not white.alive(), "用光球應該打得破白色影像"

# ---------- 打到已救出的船會扣分 ----------
boat = SP.Boat()
boat.rect.center = (100, 400)
boat.shell = 0
b.boats.add(boat)
g.score = 500
b.shots.add(SP.Shot("光球", 100, 400))
b.check_hits()
assert g.score == 500 + S.SCORE_HIT_BOAT, g.score

# ---------- 心用完 → 從這一關重來，分數、選擇、救船數回到進關時 ----------
g.new_game()
g.steps = g.level_steps(1)
g.next_step()
skip_to_playing(g)
start = (g.score, dict(g.choices), g.boats_saved, g.boats_total)
for _ in range(S.FPS * 15):   # 讓小船先出現幾艘
    g.step([], FakeKeys())
    g.battle.player.invincible = 10
g.score += 50
g.battle.player.hearts, g.battle.player.invincible = 1, 0
g.battle.shoot_at("bubble", g.battle.player.rect.center, (0, 0), 0)
g.step([], FakeKeys())
assert g.state == "gameover", g.state
g.step(space())
assert g.state == "map" and g.map_index == 1, g.state   # 先回到大地圖
g.step(space())
assert g.state == "box" and g.box_title == LEVELS[1]["name"], g.state
assert (g.score, g.choices, g.boats_saved, g.boats_total) == start
skip_to_playing(g)
assert g.battle.player.hearts == S.PLAYER_HEARTS

# ---------- 信瓶補心 ----------
b = g.battle
b.player.hearts = 1
bottle = SP.Bottle()
bottle.rect.center = b.player.rect.center
b.pickups.add(bottle)
b.check_hits()
assert b.player.hearts == 2

# ---------- 關卡四「放下武器」：站著不動就不會被打中 ----------
g.new_game()
g.level_index = 3
g.steps = [("survive", LEVELS[3]["survive_if_A"], "bg_stage4")]
g.next_step()
b = g.battle
directions = set()
assert b.hint_left > 0
while b.hint_left > 0:   # 開頭提示的時候還沒有子彈
    assert len(b.enemy_bullets) == 0
    g.step([], FakeKeys())
while g.state == "playing":
    for bullet in b.enemy_bullets:
        directions.add((bullet.vx > 0.5) - (bullet.vx < -0.5))
        directions.add(10 * ((bullet.vy > 0.5) - (bullet.vy < -0.5)))
    if b.phase == "survive" and b.survive_left < S.FPS * 9:
        assert b.hint_left == 0   # 提示只在開頭出現
    g.step([], FakeKeys())
assert b.done == "win" and b.player.hearts == S.PLAYER_HEARTS, b.player.hearts
assert directions >= {1, -1, 10, -10}, directions   # 上下左右都有子彈飛來

# 跑 20 次確認運氣不好也不會被打到
for _ in range(20):
    g.new_game()
    g.level_index = 3
    g.steps = [("survive", 10, "bg_stage4")]
    g.next_step()
    b = g.battle
    b.player.rect.center = (S.WIDTH // 2 + (_ * 37) % 150 - 75, S.HEIGHT - 120 - (_ * 53) % 300)
    while g.state == "playing":
        g.step([], FakeKeys())
    assert b.player.hearts == S.PLAYER_HEARTS, f"第 {_} 次站著不動也被打到了"

# ---------- 存檔：固定在遊戲資料夾；回到大地圖就存；重開遊戲按「繼續」接著玩 ----------
assert os.path.isabs(main.SAVE_FILE)
if os.path.exists(main.SAVE_FILE):
    os.remove(main.SAVE_FILE)
g = main.Game()
assert g.save_data is None and g.menu_pick == 0
g.new_game()
g.steps = g.level_steps(2)
g.score = 1234
g.choices = {1: "B"}
g.boats_saved, g.boats_total = 5, 8
g.next_step()
assert g.state == "map" and os.path.exists(main.SAVE_FILE)
g2 = main.Game()
assert g2.save_data and g2.menu_pick == 1   # 有存檔時預設選「繼續」
g2.step(space())
assert g2.state == "map" and g2.map_index == 2, g2.state
assert (g2.score, g2.choices, g2.boats_saved, g2.boats_total) == (1234, {1: "B"}, 5, 8)
# 存檔壞掉不會當機
with open(main.SAVE_FILE, "w", encoding="utf-8") as f:
    f.write("{壞掉的檔案")
g3 = main.Game()
assert g3.save_data is None

# ---------- 大地圖：鍵盤選打過的關卡重玩，打完回到地圖 ----------
g = g2
assert g.highest_unlocked == 2 and g.map_pick == 2
g.step(key(pygame.K_DOWN))
assert g.map_pick == 2   # 還沒解鎖的關卡選不到
g.step(key(pygame.K_UP))
g.step(key(pygame.K_UP))
assert g.map_pick == 0
g.step(space())
assert g.state == "box" and g.box_title == LEVELS[0]["name"], g.state
skip_to_playing(g)
g.battle.done = "win"
g.step([])
skip_to_playing(g)        # 重玩完回到大地圖就停下來（skip_to_playing 會一路按空白鍵）
assert g.state in ("map", "playing"), g.state
assert g.map_index == 2

# ---------- 暫停：P 暫停時戰鬥不動，M 回標題 ----------
g = main.Game()
g.new_game()
g.steps = g.level_steps(0)
g.next_step()
skip_to_playing(g)
b = g.battle
g.step(key(pygame.K_p))
assert b.paused
frame = b.frame
for _ in range(30):
    g.step([], HOLD_SPACE)
assert b.frame == frame and len(b.shots) == 0, "暫停時戰鬥不應該動"
g.step(key(pygame.K_p))
assert not b.paused
g.step([], HOLD_SPACE)
assert b.frame > frame, "取消暫停後戰鬥應該繼續"
g.step(key(pygame.K_p))
g.step(key(pygame.K_m))
g.step([])
assert g.state == "menu", g.state

print("全部測試通過")
