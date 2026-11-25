"""
sprites.py — 戰鬥裡會動的東西
==============================
每個 class 是一種東西：玩家、射擊物、小怪、小船、敵人子彈、光之花、特效。
每一幀 battle.py 會呼叫 update(battle)，battle 就是「整場戰鬥」，
可以從它拿到玩家位置（battle.player）、發射敵人子彈（battle.shoot_at）等等。
要加新敵人或新道具（認領表第 9 格「新功能」），就在這裡新增一個 class。
"""
import math
import random
import pygame

import settings as S
import assets as A

IMAGES = {}   # 由 load_all_images() 填入


def sec(seconds):
    """把秒數換成幀數（遊戲每秒 S.FPS 幀）。"""
    return int(seconds * S.FPS)


def load_all_images():
    """在建立視窗之後呼叫一次，把戰鬥用的圖片讀進來。數字是寬度（像素）。"""
    widths = {
        "player": 40, "player_down": 140,
        "orb": 20, "plane": 26, "seed": 16, "flower": 52,
        "fog_spirit1": 46, "fog_spirit2": 46, "ghost1": 46, "ghost2": 46, "shard": 38,
        "fog_ball": 26, "bubble": 20, "letter_shot": 22, "mirror_shot": 24,
        "whale1": 240, "whale2": 240, "captain1": 150, "captain2": 150,
        "reflection1": 190, "reflection2": 190, "tide1": 400, "tide2": 400,
        "heart_full": 26, "heart_empty": 26, "bossbar_frame": 300, "bossbar_fill": 300,
        "part1": 64, "part2": 64, "part3": 64, "part4": 64,
    }
    for i in range(1, 5):
        widths[f"boat{i}_gray"] = 64
        widths[f"boat{i}_color"] = 56
        widths[f"memory{i}"] = 26
    for key, width in widths.items():
        IMAGES[key] = A.load_image(key, width, A.draw_ball(S.GRAY))
    IMAGES["bottle"] = A.load_image("bottle", 28, A.draw_power(S.GREEN, "+"))   # 信瓶還沒有素材時畫綠色圓圈


def on_screen(rect, margin=60):
    return rect.colliderect(pygame.Rect(-margin, -margin, S.WIDTH + margin * 2, S.HEIGHT + margin * 2))


# ==================== 玩家 ====================
class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = IMAGES["player"].copy()
        self.rect = self.image.get_rect(centerx=S.WIDTH // 2, bottom=S.HEIGHT - 30)
        self.radius = S.PLAYER_HITBOX
        self.hearts = S.PLAYER_HEARTS
        self.invincible = 0   # 還剩幾幀無敵

    def update(self, battle):
        keys = battle.keys
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        self.rect.x += dx * S.PLAYER_SPEED
        self.rect.y += dy * S.PLAYER_SPEED
        self.rect.clamp_ip(pygame.Rect(0, S.HEIGHT // 3, S.WIDTH, S.HEIGHT * 2 // 3))  # 只能在下面 2/3 移動

        # 無敵時間內閃爍
        if self.invincible > 0:
            self.invincible -= 1
            self.image.set_alpha(80 if (self.invincible // 6) % 2 else 255)
        else:
            self.image.set_alpha(255)

    def hit(self):
        """被打中：扣一顆心並回傳 True；無敵中就沒事，回傳 False。"""
        if self.invincible > 0:
            return False
        self.hearts -= 1
        self.invincible = sec(S.INVINCIBLE_TIME)
        return True


# ==================== 玩家的射擊物 ====================
SHOT_IMAGES = {"光球": "orb", "紙飛機": "plane", "種子": "seed"}


class Shot(pygame.sprite.Sprite):
    """光球、種子：直直往上飛。紙飛機：會轉彎追蹤最近的敵人。"""
    def __init__(self, kind, x, y):
        super().__init__()
        self.kind = kind
        self.base_image = IMAGES[SHOT_IMAGES[kind]]
        self.image = self.base_image
        self.rect = self.image.get_rect(center=(x, y))
        self.x, self.y = float(x), float(y)
        self.vx, self.vy = 0.0, -S.SHOT_SPEED[kind]
        if kind == "紙飛機":
            self.turn_image()

    def update(self, battle):
        if self.kind == "紙飛機":
            target = battle.nearest_target(self.x, self.y)
            if target:
                dx, dy = target.centerx - self.x, target.centery - self.y
                dist = math.hypot(dx, dy) or 1
                self.vx += dx / dist * S.PLANE_TURN
                self.vy += dy / dist * S.PLANE_TURN
                speed = math.hypot(self.vx, self.vy) or 1
                self.vx = self.vx / speed * S.SHOT_SPEED["紙飛機"]
                self.vy = self.vy / speed * S.SHOT_SPEED["紙飛機"]
            self.turn_image()
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (round(self.x), round(self.y))
        if not on_screen(self.rect, 20):
            self.kill()

    def turn_image(self):
        """讓紙飛機的頭朝向飛行方向（原圖的頭朝右上約 35 度）。"""
        angle = math.degrees(math.atan2(-self.vy, self.vx))
        self.image = pygame.transform.rotate(self.base_image, angle - 35)
        self.rect = self.image.get_rect(center=self.rect.center)


class Flower(pygame.sprite.Sprite):
    """光之花：種在玩家前面，擋住敵人的子彈，幾秒後消失。"""
    def __init__(self, x, y):
        super().__init__()
        self.base_image = IMAGES["flower"]
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(center=(x, y))
        self.radius = self.rect.width // 2
        self.life = sec(S.FLOWER_TIME)

    def update(self, battle):
        self.life -= 1
        if self.life <= 0:
            self.kill()
        elif self.life < S.FPS:   # 最後一秒慢慢變透明
            self.image.set_alpha(int(255 * self.life / S.FPS))


# ==================== 小怪 ====================
# 關卡四的三色回憶影像：顏色 → (色調, 用哪隻小怪的圖, 要用哪種射擊物才打得破)
MEMORY_COLORS = {
    "白": ((255, 255, 255), "fog_spirit1", "光球"),
    "藍": ((110, 160, 255), "ghost1", "紙飛機"),
    "綠": ((120, 235, 130), "shard", "種子"),
}


def make_memory_image(color):
    rgb, key, _ = MEMORY_COLORS[color]
    body = IMAGES[key].copy()
    if color != "白":
        body.fill((70, 70, 70, 0), special_flags=pygame.BLEND_RGBA_ADD)    # 先調亮
        body.fill(rgb + (255,), special_flags=pygame.BLEND_RGBA_MULT)      # 再染色
    surf = pygame.Surface((body.get_width() + 20, body.get_height() + 20), pygame.SRCALPHA)
    pygame.draw.ellipse(surf, rgb + (90,), surf.get_rect())   # 彩色光暈
    surf.blit(body, (10, 10))
    return surf


class Enemy(pygame.sprite.Sprite):
    """小怪。kind 可以是：
    霧靈          慢慢飄下來
    信使          慢慢飄下來，會朝玩家吐沉默泡泡
    碎裂的倒影     朝玩家直線衝過來
    回憶          關卡四的三色影像，要用對應顏色的射擊物才打得破（color = 白／藍／綠）"""
    def __init__(self, kind, color=None, x=None, y=None):
        super().__init__()
        self.kind = kind
        self.weakness = None   # 只有這種射擊物打得破（None = 都可以）
        if kind == "霧靈":
            self.frames = [IMAGES["fog_spirit1"], IMAGES["fog_spirit2"]]
        elif kind == "信使":
            self.frames = [IMAGES["ghost1"], IMAGES["ghost2"]]
        elif kind == "碎裂的倒影":
            self.frames = [IMAGES["shard"]]
        else:
            self.frames = [make_memory_image(color)]
            self.weakness = MEMORY_COLORS[color][2]
        self.image = self.frames[0]
        if x is None:
            x = random.randint(40, S.WIDTH - 40)
        if y is None:
            y = -self.image.get_height() // 2
        self.x, self.y = float(x), float(y)
        self.rect = self.image.get_rect(center=(x, y))
        self.radius = int(self.rect.width * 0.4)
        self.age = 0
        self.wobble = random.uniform(0, 6.28)
        self.vx, self.vy = 0.0, 1.5
        if kind == "信使":
            self.vy = 1.0
            self.shoot_timer = random.randint(30, 150)
        elif kind == "回憶":
            self.vy = 1.3

    def update(self, battle):
        self.age += 1
        if self.kind == "碎裂的倒影":
            if self.age == 1:   # 出現時瞄準玩家，之後直直衝
                px, py = battle.player.rect.center
                dist = math.hypot(px - self.x, py - self.y) or 1
                self.vx, self.vy = (px - self.x) / dist * 3.2, (py - self.y) / dist * 3.2
            self.x += self.vx
        else:
            self.x += math.sin(self.age / 30 + self.wobble) * 1.2   # 左右飄
        self.y += self.vy

        if self.kind == "信使":
            self.shoot_timer -= 1
            if self.shoot_timer <= 0:
                self.shoot_timer = sec(2.5)
                battle.shoot_at("bubble", self.rect.center, battle.player.rect.center, 2.5)

        self.image = self.frames[(self.age // 20) % len(self.frames)]
        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))
        if not on_screen(self.rect):
            self.kill()


class MirrorAdeng(pygame.sprite.Sprite):
    """關卡三：鏡中的阿燈。在畫面上方模仿玩家幾秒前的位置和射擊，打不倒，要用光之花擋它的子彈。"""
    def __init__(self):
        super().__init__()
        img = pygame.transform.flip(IMAGES["player"], False, True)   # 上下顛倒，像水面倒影
        img.fill((150, 190, 255, 255), special_flags=pygame.BLEND_RGBA_MULT)
        img.set_alpha(170)
        self.image = img
        self.rect = self.image.get_rect(center=(S.WIDTH // 2, 150))
        self.history = []   # 玩家每一幀的 (x 位置, 有沒有射擊)

    def update(self, battle):
        self.history.append((battle.player.rect.centerx, battle.shot_this_frame))
        if len(self.history) > sec(S.MIRROR_DELAY):
            x, shot = self.history.pop(0)
            self.rect.centerx = x
            if shot:
                battle.shoot_angle("mirror_shot", self.rect.midbottom, 90, 5)


# ==================== 小船、道具 ====================
class Boat(pygame.sprite.Sprite):
    """迷航的小船：外面包著霧殼（灰色）。打破霧殼就救出來（變彩色），
    救出後會往旁邊開走回家，開走之前再打到它會扣分。"""
    def __init__(self):
        super().__init__()
        n = random.randint(1, 4)
        self.gray_image = IMAGES[f"boat{n}_gray"]
        self.color_image = IMAGES[f"boat{n}_color"]
        self.memory_image = IMAGES[f"memory{random.randint(1, 4)}"]
        self.image = self.gray_image
        self.x, self.y = float(random.randint(50, S.WIDTH - 50)), -40.0
        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))
        self.shell = S.BOAT_SHELL_HP   # 霧殼還要打幾下，0 = 已經救出
        self.age = 0

    def update(self, battle):
        self.age += 1
        if self.rescued():   # 往比較近的那一邊開走
            self.x += 3 if self.x > S.WIDTH / 2 else -3
        else:
            self.y += S.BOAT_SPEED
            self.x += math.sin(self.age / 40) * 0.6
        self.rect = self.image.get_rect(center=(round(self.x), round(self.y)))
        if not on_screen(self.rect, 80):
            self.kill()

    def rescued(self):
        return self.shell <= 0

    def hit_shell(self):
        """霧殼被打中一下。破掉（救出）就回傳 True。"""
        self.shell -= 1
        if self.shell <= 0:
            self.image = self.color_image
            return True
        self.image = self.gray_image.copy()
        self.image.set_alpha(255 - (S.BOAT_SHELL_HP - self.shell) * 50)   # 霧殼越打越淡
        return False


class Bottle(pygame.sprite.Sprite):
    """關卡二的信瓶：慢慢漂下來，撿到補一顆心。"""
    def __init__(self):
        super().__init__()
        self.image = IMAGES["bottle"]
        self.rect = self.image.get_rect(center=(random.randint(40, S.WIDTH - 40), -20))

    def update(self, battle):
        self.rect.y += 2
        if self.rect.top > S.HEIGHT:
            self.kill()


# ==================== 敵人的攻擊 ====================
class EnemyBullet(pygame.sprite.Sprite):
    def __init__(self, key, pos, vx, vy):
        super().__init__()
        self.image = IMAGES[key]
        self.rect = self.image.get_rect(center=pos)
        self.radius = int(min(self.rect.size) * 0.4)
        self.x, self.y = float(pos[0]), float(pos[1])
        self.vx, self.vy = vx, vy

    def update(self, battle):
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (round(self.x), round(self.y))
        if not on_screen(self.rect):
            self.kill()


class Sweep(pygame.sprite.Sprite):
    """迷霧鯨的尾巴橫掃：先閃紅色警告 1 秒，然後掃過半個畫面。要躲到另一半。"""
    def __init__(self, left_side):
        super().__init__()
        top = int(S.HEIGHT * 0.45)
        x = 0 if left_side else S.WIDTH // 2
        self.rect = pygame.Rect(x, top, S.WIDTH // 2, S.HEIGHT - top)
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        self.age = 0
        self.warn = sec(1)
        self.active = False

    def update(self, battle):
        self.age += 1
        self.image.fill((0, 0, 0, 0))
        if self.age < self.warn:
            if (self.age // 8) % 2:
                self.image.fill((255, 60, 60, 70))   # 閃爍的紅色警告
        elif self.age < self.warn + sec(0.4):
            self.active = True
            self.image.fill((230, 235, 255, 170))    # 霧白色的尾巴
        else:
            self.kill()

    def hits(self, player):
        return self.active and self.rect.collidepoint(player.rect.center)


class Wave(pygame.sprite.Sprite):
    """沉船船長的船錨衝擊波：一條橫跨畫面的波往下推，中間有一個缺口，要躲進缺口。"""
    def __init__(self, y):
        super().__init__()
        self.gap_x = random.randint(20, S.WIDTH - 130)
        self.gap_w = 110
        self.image = pygame.Surface((S.WIDTH, 16), pygame.SRCALPHA)
        self.image.fill((140, 200, 255, 200))
        self.image.fill((0, 0, 0, 0), (self.gap_x, 0, self.gap_w, 16))
        self.rect = self.image.get_rect(top=y)
        self.y = float(y)

    def update(self, battle):
        self.y += 3.2
        self.rect.top = round(self.y)
        if self.rect.top > S.HEIGHT:
            self.kill()

    def hits(self, player):
        box = pygame.Rect(0, 0, S.PLAYER_HITBOX * 2, S.PLAYER_HITBOX * 2)
        box.center = player.rect.center
        in_gap = self.gap_x <= player.rect.centerx <= self.gap_x + self.gap_w
        return self.rect.colliderect(box) and not in_gap


# ==================== 特效 ====================
class Explosion(pygame.sprite.Sprite):
    """一個慢慢變大、變透明的光圈。"""
    def __init__(self, center, size, color=(255, 220, 140)):
        super().__init__()
        self.max_r = size
        self.color = color
        self.frame = 0
        self.frames = 15
        self.image = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=center)

    def update(self, battle=None):
        self.frame += 1
        if self.frame >= self.frames:
            self.kill()
            return
        r = int(self.max_r * self.frame / self.frames)
        alpha = 255 - int(255 * self.frame / self.frames)
        self.image.fill((0, 0, 0, 0))
        pygame.draw.circle(self.image, self.color + (alpha,), (self.max_r, self.max_r), r)


class FloatUp(pygame.sprite.Sprite):
    """往上飄、慢慢消失的圖或字（例如救出小船時飄出的回憶、「+100」）。"""
    def __init__(self, image, center, frames=50):
        super().__init__()
        self.base_image = image
        self.image = image.copy()
        self.rect = self.image.get_rect(center=center)
        self.frames = frames
        self.age = 0

    def update(self, battle=None):
        self.age += 1
        self.rect.y -= 1
        self.image = self.base_image.copy()
        self.image.set_alpha(255 - int(255 * self.age / self.frames))
        if self.age >= self.frames:
            self.kill()


def float_text(text, center, color):
    return FloatUp(A.font(16).render(text, True, color), center)
