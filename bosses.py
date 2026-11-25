"""
bosses.py — 四隻 Boss
=====================
每隻 Boss 都有：血量、弱點（只有打中弱點才會扣血）、自己的攻擊方式（attack）。
弱點寫成「在圖片上的比例位置」：(左, 上, 寬, 高)，數字是 0～1，
例如 (0.5, 0, 0.5, 0.5) 就是圖片的右上角那一塊。每張圖各寫一個。
血量在 settings.py 的 BOSS_HP。
"""
import math
import random
import pygame

import settings as S
from sprites import IMAGES, sec, Enemy


class Boss(pygame.sprite.Sprite):
    name = ""
    image_keys = []      # 用哪幾張圖（第 0 張是平常的樣子）
    weak_spots = []      # 每張圖的弱點位置

    def __init__(self):
        super().__init__()
        self.frames = [IMAGES[k] for k in self.image_keys]
        self.frame = 0
        self.image = self.frames[0]
        self.max_hp = S.BOSS_HP.get(self.name, 20)
        self.hp = self.max_hp
        self.x = S.WIDTH / 2
        self.y = -self.image.get_height() / 2           # 從畫面上方慢慢進場
        self.home_y = self.image.get_height() / 2 + 95  # 進場後停在這個高度（上面留給血條）
        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))
        self.age = 0
        self.flash = 0   # 被打中時閃白光幾幀

    def update(self, battle):
        if self.entering():
            self.y += 2
        else:
            self.age += 1
            self.attack(battle)
        self.image = self.frames[self.frame]
        if self.flash > 0:
            self.flash -= 1
            self.image = self.image.copy()
            self.image.fill((50, 50, 50, 0), special_flags=pygame.BLEND_RGBA_ADD)
        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))

    def entering(self):
        return self.y < self.home_y

    def attack(self, battle):
        """每一幀的攻擊方式，每隻 Boss 自己寫。"""

    def vulnerable(self):
        """現在打得動嗎？"""
        return not self.entering()

    def weak_rect(self):
        left, top, w, h = self.weak_spots[self.frame]
        r = self.rect
        spot = pygame.Rect(r.x + left * r.width, r.y + top * r.height, w * r.width, h * r.height)
        return spot.inflate(12, 12)   # 稍微放大一點，比較好打中

    def take_hit(self, shot):
        """被射擊物打到弱點就扣血，回傳 True。打到身體其他地方會直接穿過去（回傳 False）。"""
        if self.vulnerable() and shot.rect.colliderect(self.weak_rect()):
            self.hp -= 1
            self.flash = 2
            return True
        return False

    def defeated(self):
        return self.hp <= 0

    def draw_weak_spot(self, screen):
        """在弱點畫一個一閃一閃的金色圈圈，告訴玩家要打哪裡。"""
        if self.vulnerable():
            glow = 2 + (self.age // 10) % 3
            pygame.draw.ellipse(screen, S.GOLD, self.weak_rect(), glow)


class Whale(Boss):
    """迷霧鯨：吐慢速霧團、尾巴橫掃半個畫面。弱點：頭上的燈籠。"""
    name = "迷霧鯨"
    image_keys = ["whale2", "whale1"]   # 0 = 閉嘴，1 = 張嘴吐霧
    weak_spots = [(0.84, 0.08, 0.16, 0.22), (0.64, 0.05, 0.16, 0.2)]

    def attack(self, battle):
        self.x = S.WIDTH / 2 + math.sin(self.age / 90) * 70
        t = self.age % sec(1.8)
        self.frame = 1 if t < sec(0.5) else 0
        if t == 1:   # 張嘴，吐出三顆霧團
            mouth = (self.rect.x + self.rect.width * 0.62, self.rect.y + self.rect.height * 0.6)
            for spread in (-20, 0, 20):
                battle.shoot_at("fog_ball", mouth, battle.player.rect.center, 2.5, spread)
        if self.age % sec(6) == sec(3):   # 尾巴掃向玩家所在的那一半
            battle.add_hazard_sweep(battle.player.rect.centerx < S.WIDTH // 2)


class Captain(Boss):
    """沉船船長：船錨砸出衝擊波、噴信紙彈幕。弱點：胸前那封未寄出的信。"""
    name = "沉船船長"
    image_keys = ["captain1", "captain2"]   # 1 = 舉起船錨
    weak_spots = [(0.32, 0.54, 0.24, 0.16), (0.57, 0.61, 0.17, 0.14)]

    def attack(self, battle):
        self.x = S.WIDTH / 2 + math.sin(self.age / 120) * 110
        if self.age % sec(2.2) == 0:   # 信紙彈幕：扇形七張
            for k in range(-3, 4):
                battle.shoot_angle("letter_shot", self.rect.center, 90 + k * 15, 3)
        t = self.age % sec(5.5)
        self.frame = 1 if t >= sec(4.5) else 0   # 舉起船錨 1 秒當作預告
        if t == sec(5.5) - 1:
            battle.add_hazard_wave(self.rect.bottom)


class Reflection(Boss):
    """完美的倒影：像鏡子一樣跟著玩家左右相反移動，射出左右對稱的彈幕。
    每 4 秒會「出錯」一次，露出胸前的裂縫，只有這時候打得動。"""
    name = "完美的倒影"
    image_keys = ["reflection1", "reflection2"]   # 1 = 出錯，露出裂縫
    weak_spots = [(0.27, 0.46, 0.12, 0.17), (0.21, 0.4, 0.13, 0.2)]

    def attack(self, battle):
        target = S.WIDTH - battle.player.rect.centerx   # 鏡子：玩家往左，它往右
        self.x += (target - self.x) * 0.03
        half = self.rect.width / 2
        self.x = max(half, min(S.WIDTH - half, self.x))
        t = self.age % sec(4)
        self.frame = 1 if t >= sec(2.6) else 0
        if self.frame == 0 and self.age % sec(1.1) == 0:
            for a in (0, 22, 44):   # 左右對稱
                battle.shoot_angle("mirror_shot", self.rect.center, 90 - a, 3.2)
                if a:
                    battle.shoot_angle("mirror_shot", self.rect.center, 90 + a, 3.2)

    def vulnerable(self):
        return super().vulnerable() and self.frame == 1


class Tide(Boss):
    """遺忘潮：本身打不到。不斷放出白、藍、綠三色回憶影像，
    要用對應的射擊物打破（白＝光球、藍＝紙飛機、綠＝種子）。打破 TIDE_IMAGES 個就結束。"""
    name = "遺忘潮"
    image_keys = ["tide1", "tide2"]
    weak_spots = [(0, 0, 0, 0), (0, 0, 0, 0)]

    def __init__(self):
        super().__init__()
        self.frames = [f.copy() for f in self.frames]
        for f in self.frames:
            f.set_alpha(200)   # 半透明的潮水
        self.max_hp = self.hp = S.TIDE_IMAGES
        self.home_y = 140

    def attack(self, battle):
        self.frame = (self.age // sec(1.5)) % 2
        if self.age % sec(1) == 0:
            color = random.choice(["白", "藍", "綠"])
            x = random.randint(50, S.WIDTH - 50)
            battle.enemies.add(Enemy("回憶", color, x, self.rect.bottom - 80))

    def vulnerable(self):
        return False

    def take_hit(self, shot):
        return False   # 子彈直接穿過潮水


BOSSES = {"迷霧鯨": Whale, "沉船船長": Captain, "完美的倒影": Reflection, "遺忘潮": Tide}


def make_boss(name):
    return BOSSES[name]()
