"""
不開視窗的自動測試：模擬玩一輪，確認主要流程不會壞掉。
執行方式：python3 tests/smoke_test.py
"""
import os
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

import pygame  # noqa: E402
import main  # noqa: E402
from levels import LEVELS  # noqa: E402


def space():
    return [pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)]


def skip_story(g):
    while g.state == "story":
        g.step(space())


g = main.Game()

# 開始畫面 → 劇情 → 遊戲中
g.step(space())
assert g.state == "story", g.state
skip_story(g)
assert g.state == "playing", g.state

# 連續射擊跑 300 幀
for _ in range(300):
    if g.player.can_shoot():
        b = g.player.shoot()
        g.bullets.add(*b)
        g.all_sprites.add(*b)
    g.step([])
    if g.state != "playing":
        break

# 依序過完所有關卡 → 勝利
for _ in range(len(LEVELS)):
    if g.state == "playing":
        g.score = LEVELS[g.level_index]["goal_score"]
        g.step([])
    skip_story(g)
assert g.state == "win", g.state

# 命用完 → 遊戲結束
g.new_game()
skip_story(g)
g.player.lives, g.player.health, g.player.invincible_until = 1, 1, 0
rock = next(iter(g.rocks))
rock.rect.center = g.player.rect.center
rock.speedx = rock.speedy = rock.spin = 0
g.step([])
assert g.state == "gameover", g.state

print("全部測試通過")
