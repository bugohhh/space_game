"""
sprites.py — 遊戲裡會動的東西：玩家、石頭、子彈、道具、爆炸
==========================================================
要加新敵人或新道具，就在這裡新增一個 class。
"""
import random
import pygame

import settings as S
import assets as A

IMAGES = {}   # 由 load_all_images() 填入


def load_all_images():
    """在建立視窗之後呼叫一次，把所有圖片讀進來。"""
    IMAGES["background"] = A.load_image("background", (S.WIDTH, S.HEIGHT), A.draw_background)
    IMAGES["player"] = A.load_image("player", (50, 40), A.draw_player)
    IMAGES["rock"] = A.load_image("rock", (S.ROCK_MAX_SIZE, S.ROCK_MAX_SIZE), A.draw_rock)
    IMAGES["bullet"] = A.load_image("bullet", (6, 16), A.draw_bullet)
    IMAGES["power_heal"] = A.load_image("power_heal", (28, 28), A.draw_power(S.GREEN, "+"))
    IMAGES["power_gun"] = A.load_image("power_gun", (28, 28), A.draw_power(S.YELLOW, "G"))


class Player(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = IMAGES["player"]
        self.rect = self.image.get_rect(centerx=S.WIDTH // 2, bottom=S.HEIGHT - 10)
        self.radius = 20
        self.health = S.PLAYER_MAX_HEALTH
        self.lives = S.PLAYER_LIVES
        self.gun_level = 1
        self.gun_time = 0
        self.last_shot = 0
        self.invincible_until = 0

    def update(self):
        now = pygame.time.get_ticks()
        if self.gun_level > 1 and now - self.gun_time > S.GUN_UPGRADE_TIME:
            self.gun_level = 1

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= S.PLAYER_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += S.PLAYER_SPEED
        self.rect.clamp_ip(pygame.Rect(0, 0, S.WIDTH, S.HEIGHT))

        # 無敵時間內閃爍
        if self.is_invincible():
            self.image.set_alpha(80 if (now // 100) % 2 else 255)
        else:
            self.image.set_alpha(255)

    def can_shoot(self):
        return pygame.time.get_ticks() - self.last_shot >= S.SHOOT_COOLDOWN

    def shoot(self):
        """回傳這次射出的子彈列表。"""
        self.last_shot = pygame.time.get_ticks()
        if self.gun_level == 1:
            return [Bullet(self.rect.centerx, self.rect.top)]
        return [Bullet(self.rect.left + 5, self.rect.centery),
                Bullet(self.rect.right - 5, self.rect.centery)]

    def upgrade_gun(self):
        self.gun_level = 2
        self.gun_time = pygame.time.get_ticks()

    def is_invincible(self):
        return pygame.time.get_ticks() < self.invincible_until

    def lose_life(self):
        self.lives -= 1
        self.health = S.PLAYER_MAX_HEALTH
        self.rect.centerx = S.WIDTH // 2
        self.invincible_until = pygame.time.get_ticks() + S.INVINCIBLE_TIME


class Rock(pygame.sprite.Sprite):
    def __init__(self, speed_bonus=0):
        super().__init__()
        size = random.randint(S.ROCK_MIN_SIZE, S.ROCK_MAX_SIZE)
        self.original = pygame.transform.smoothscale(IMAGES["rock"], (size, size))
        self.image = self.original
        self.rect = self.image.get_rect()
        self.radius = int(size * 0.85 / 2)
        self.speed_bonus = speed_bonus
        self.angle = 0
        self.spin = random.randint(-3, 3)
        self.reset()

    def reset(self):
        """從畫面上方隨機位置重新出發。"""
        self.rect.x = random.randrange(0, S.WIDTH - self.rect.width)
        self.rect.y = random.randrange(-180, -100)
        self.speedx = random.randint(-3, 3)
        self.speedy = random.randint(S.ROCK_MIN_SPEED_Y, S.ROCK_MAX_SPEED_Y) + self.speed_bonus

    def update(self):
        # 旋轉
        self.angle = (self.angle + self.spin) % 360
        center = self.rect.center
        self.image = pygame.transform.rotate(self.original, self.angle)
        self.rect = self.image.get_rect(center=center)
        # 移動
        self.rect.x += self.speedx
        self.rect.y += self.speedy
        if self.rect.top > S.HEIGHT or self.rect.right < 0 or self.rect.left > S.WIDTH:
            self.reset()


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = IMAGES["bullet"]
        self.rect = self.image.get_rect(centerx=x, bottom=y)

    def update(self):
        self.rect.y -= S.BULLET_SPEED
        if self.rect.bottom < 0:
            self.kill()


class Power(pygame.sprite.Sprite):
    TYPES = ["heal", "gun"]

    def __init__(self, center):
        super().__init__()
        self.type = random.choice(self.TYPES)
        self.image = IMAGES["power_" + self.type]
        self.rect = self.image.get_rect(center=center)

    def update(self):
        self.rect.y += S.POWER_SPEED
        if self.rect.top > S.HEIGHT:
            self.kill()


class Explosion(pygame.sprite.Sprite):
    """簡單的爆炸效果：一個慢慢變大、變透明的圓。之後可換成爆炸動畫圖片。"""
    def __init__(self, center, size):
        super().__init__()
        self.center = center
        self.max_r = size
        self.frame = 0
        self.frames = 15
        self.image = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
        self.rect = self.image.get_rect(center=center)

    def update(self):
        self.frame += 1
        if self.frame >= self.frames:
            self.kill()
            return
        r = int(self.max_r * self.frame / self.frames)
        alpha = 255 - int(255 * self.frame / self.frames)
        self.image.fill((0, 0, 0, 0))
        pygame.draw.circle(self.image, (255, 160, 0, alpha), (self.max_r, self.max_r), r)
