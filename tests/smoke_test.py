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
from levels import LEVELS, ENDING_A, ENDING_B  # noqa: E402

main.INPUT_DELAY = 0   # 測試時不用等換畫面的延遲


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


def clear_level(g):
    g.score = LEVELS[g.level_index]["goal_score"]
    g.step([])


def play_through(g, picks):
    """picks：每一關打完後遇到選擇時要選 A 還是 B。"""
    skip_to_playing(g)
    for i in range(len(LEVELS)):
        assert g.state == "playing", g.state
        assert g.level_index == i
        clear_level(g)
        skip_to_playing(g, picks[i])
    assert g.state == "win", g.state


# 拆對話
assert main.Game.split_line("阿燈：我沒事。") == ("阿燈", "我沒事。")
assert main.Game.split_line("旁白：燈塔很亮。") == ("", "燈塔很亮。")
assert main.Game.split_line("霧散開，第一座燈塔出現。") == ("", "霧散開，第一座燈塔出現。")

g = main.Game()

# 標題 → 序章對話（一則一則累積）→ 操作教學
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
assert g.state == "box" and g.box_title == LEVELS[0]["name"]

# 第一關戰鬥跑 300 幀
skip_to_playing(g)
for _ in range(300):
    if g.player.can_shoot():
        b = g.player.shoot()
        g.bullets.add(*b)
        g.all_sprites.add(*b)
    g.step([])
    if g.state != "playing":
        break

# 全選 A → 結局 A
g.new_game()
play_through(g, ["A", "A", "A", "A"])
assert g.ending_name == ENDING_A["name"], g.ending_name
assert g.choices == ["A", "A"], g.choices
g.step(space())
assert g.state == "menu"

# 關卡二選 B → 結局 B
g.new_game()
play_through(g, ["A", "B", "A", "A"])
assert g.ending_name == ENDING_B["name"], g.ending_name

# 救出的小船不夠 → 結局 B
g.new_game()
skip_to_playing(g)
g.boats_total, g.boats_saved = 10, 5
play_through(g, ["A", "A", "A", "A"])
assert g.ending_name == ENDING_B["name"], g.ending_name

# 滑鼠點「開始」按鈕
g.set_state("menu", "bg_title")
g.step(click(pygame.Rect(S.START_BUTTON).center))
assert g.state == "chat", g.state

# 滑鼠點選項
g.new_game()
skip_to_playing(g)
clear_level(g)          # 第一關
skip_to_playing(g)
clear_level(g)          # 第二關 → Boss 對白 → 選擇
while g.state == "chat":
    g.step(space())
assert g.state == "choice", g.state
g.step(click(g.choice_rects[1].center))
assert g.choices == ["B"], g.choices

# 命用完 → 從這一關重來，分數和選擇回到進關時
skip_to_playing(g)
assert g.level_index == 2
start_score = g.score
g.score += 50
g.player.lives, g.player.health, g.player.invincible_until = 1, 1, 0
rock = next(iter(g.rocks))
rock.rect.center = g.player.rect.center
rock.speedx = rock.speedy = rock.spin = 0
g.step([])
assert g.state == "gameover", g.state
g.step(space())
assert g.state == "box" and g.box_title == LEVELS[2]["name"], g.state
assert g.score == start_score
assert g.choices == ["B"]
assert g.player.lives == S.PLAYER_LIVES

print("全部測試通過")
