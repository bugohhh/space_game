"""
battle.py — 一場戰鬥
====================
一關的戰鬥分成幾個階段（self.phase）：
  mob      小怪段：小怪和迷航的小船漂下來，時間到 Boss 出場
  boss     Boss 戰：打中弱點把 Boss 的血打光
  clear    打倒 Boss，顯示拿到的零件，幾秒後結束
  survive  關卡四選「放下武器」後的特別戰鬥：不能射擊，撐過四面八方的彈幕

main.py 每一幀呼叫 update(keys)，回傳：
  "win"  過關  "lose"  心用完了  "menu"  暫停時選擇回標題  None  還在打
"""
import math
import random
import pygame

import settings as S
import assets as A
import sprites as SP
import bosses
from sprites import IMAGES, sec


class Battle:
    def __init__(self, game, level, survive_time=0):
        self.game = game          # 用來加分數、播音效、記錄救出幾艘小船
        self.level = level        # levels.py 裡這一關的設定
        self.player = SP.Player()
        self.shots = pygame.sprite.Group()          # 玩家的射擊物
        self.enemies = pygame.sprite.Group()        # 小怪（包含關卡四的回憶影像）
        self.boats = pygame.sprite.Group()          # 迷航的小船
        self.enemy_bullets = pygame.sprite.Group()  # 敵人的子彈
        self.hazards = pygame.sprite.Group()        # 尾巴橫掃、衝擊波
        self.flowers = pygame.sprite.Group()        # 光之花
        self.pickups = pygame.sprite.Group()        # 信瓶
        self.effects = pygame.sprite.Group()        # 爆炸、飄字
        self.boss = None
        self.mirror = None

        self.weapons = level["weapons"]
        self.weapon = self.weapons[0]
        self.keys = pygame.key.get_pressed()
        self.frame = 0
        self.shoot_wait = 0
        self.flower_wait = 0
        self.shot_this_frame = False
        self.saved_here = 0        # 這一關救出幾艘
        self.done = None
        self.paused = False        # 是否處於暫停狀態
        self.hint_left = sec(4)    # 開場提示顯示幾幀
        self.font = A.font(16)
        self.font_big = A.font(26)
        frame = IMAGES["bossbar_frame"]
        self.bar_frame = pygame.transform.smoothscale(frame, (220, round(frame.get_height() * 220 / frame.get_width())))

        if survive_time:
            self.phase = "survive"
            self.survive_left = sec(survive_time)
            self.hint_left = sec(S.SURVIVE_INTRO)   # 提示顯示完才開始有子彈
        elif level["mob_time"] > 0:
            self.phase = "mob"
            self.mob_left = sec(level["mob_time"])
            # 小船平均分散在小怪段出現
            count = level["boat_count"]
            self.boat_frames = [int(self.mob_left * (i + 0.5) / count) for i in range(count)]
            if level["enemy"] == "碎裂的倒影":   # 關卡三才有鏡中的阿燈
                self.mirror = SP.MirrorAdeng()
        else:
            self.start_boss()

    # ---------------- 給敵人用的小工具 ----------------
    def shoot_angle(self, key, pos, angle, speed):
        """從 pos 朝 angle 角度發射一顆敵人子彈（90 度 = 正下方）。"""
        rad = math.radians(angle)
        self.enemy_bullets.add(SP.EnemyBullet(key, pos, math.cos(rad) * speed, math.sin(rad) * speed))

    def shoot_at(self, key, pos, target, speed, spread=0):
        """從 pos 朝 target 位置發射，spread 是額外偏幾度（做扇形用）。"""
        angle = math.degrees(math.atan2(target[1] - pos[1], target[0] - pos[0]))
        self.shoot_angle(key, pos, angle + spread, speed)

    def add_hazard_sweep(self, left_side):
        self.hazards.add(SP.Sweep(left_side))

    def add_hazard_wave(self, y):
        self.hazards.add(SP.Wave(y))

    def nearest_target(self, x, y):
        """紙飛機要追的目標：最近的敵人或 Boss 弱點（回傳一個 Rect，沒有就回傳 None）。"""
        targets = [e.rect for e in self.enemies if e.weakness in (None, "紙飛機")]
        targets += [b.rect for b in self.boats if not b.rescued()]
        if self.boss and self.boss.vulnerable():
            targets.append(self.boss.weak_rect())
        if not targets:
            return None
        return min(targets, key=lambda r: (r.centerx - x) ** 2 + (r.centery - y) ** 2)

    # ---------------- 階段 ----------------
    def start_boss(self):
        self.phase = "boss"
        self.boss = bosses.make_boss(self.level["boss"])
        self.mirror = None

    def boss_defeated(self):
        self.phase = "clear"
        self.clear_left = sec(2.5)
        for _ in range(12):   # 化成一片光雨
            pos = (self.boss.rect.x + random.randint(0, self.boss.rect.width),
                   self.boss.rect.y + random.randint(0, self.boss.rect.height))
            self.effects.add(SP.Explosion(pos, random.randint(15, 40)))
        for enemy in self.enemies:
            self.effects.add(SP.Explosion(enemy.rect.center, 20))
        self.enemies.empty()
        self.enemy_bullets.empty()
        self.hazards.empty()
        self.boss = None
        self.game.sounds["explode"].play()

    def update_phase(self):
        if self.phase == "mob":
            self.mob_left -= 1
            if self.level["enemy"] and self.frame % sec(S.ENEMY_SPAWN_TIME) == 0:
                self.enemies.add(SP.Enemy(self.level["enemy"]))
            if self.frame in self.boat_frames:
                self.boats.add(SP.Boat())
                self.game.boats_total += 1
            if self.level["enemy"] == "信使" and self.frame % sec(S.BOTTLE_SPAWN_TIME) == 0:
                self.pickups.add(SP.Bottle())
            if self.mob_left <= 0:
                self.start_boss()
        elif self.phase == "boss":
            if self.boss.defeated():
                self.boss_defeated()
        elif self.phase == "clear":
            self.clear_left -= 1
            if self.clear_left <= 0:
                self.done = "win"
        elif self.phase == "survive" and self.hint_left == 0:   # 提示結束後才開始
            self.survive_left -= 1
            if self.survive_left % sec(S.SURVIVE_BULLET_TIME) == 0:
                for _ in range(S.SURVIVE_BULLETS_PER_WAVE):
                    self.spawn_survive_bullet()
            if self.survive_left <= 0:
                self.done = "win"

    def spawn_survive_bullet(self):
        """從畫面四邊隨便一個地方射進來一顆子彈。
        子彈的路線一定離玩家「現在的位置」夠遠，所以玩家不亂動就不會被打中。"""
        px, py = self.player.rect.center
        for _ in range(30):   # 試幾次，找一條不會打到玩家的路線
            side = random.choice(["上", "下", "左", "右"])
            if side == "上":
                start = (random.randint(0, S.WIDTH), -15)
            elif side == "下":
                start = (random.randint(0, S.WIDTH), S.HEIGHT + 15)
            elif side == "左":
                start = (-15, random.randint(0, S.HEIGHT))
            else:
                start = (S.WIDTH + 15, random.randint(0, S.HEIGHT))
            # 一半瞄準玩家「旁邊」擦身而過，一半隨便亂飛
            if random.random() < 0.5:
                angle = random.uniform(0, 6.28)
                gap = random.uniform(S.SURVIVE_SAFE_DISTANCE + 10, S.SURVIVE_SAFE_DISTANCE + 60)
                target = (px + math.cos(angle) * gap, py + math.sin(angle) * gap)
            else:
                target = (random.randint(0, S.WIDTH), random.randint(0, S.HEIGHT))
            dx, dy = target[0] - start[0], target[1] - start[1]
            length = math.hypot(dx, dy) or 1
            # 玩家到這條直線的距離（向量外積 ÷ 長度）
            distance = abs((px - start[0]) * dy - (py - start[1]) * dx) / length
            if distance >= S.SURVIVE_SAFE_DISTANCE:
                speed = random.uniform(2.5, 4)
                key = random.choice(["fog_ball", "bubble", "letter_shot", "mirror_shot"])
                self.enemy_bullets.add(SP.EnemyBullet(key, start, dx / length * speed, dy / length * speed))
                return

    # ---------------- 每一幀 ----------------
    def on_key(self, key):
        """戰鬥中按下的按鍵：暫停、種花、切換射擊物。"""
        if key == pygame.K_p:
            self.paused = not self.paused
            return
        if self.paused:
            if key == pygame.K_m:
                self.done = "menu"
            return

        if key == pygame.K_x and "種子" in self.weapons and self.phase != "survive":
            if self.flower_wait == 0 and len(self.flowers) < S.FLOWER_MAX:
                self.flowers.add(SP.Flower(self.player.rect.centerx, self.player.rect.top - 40))
                self.flower_wait = sec(S.FLOWER_COOLDOWN)
        numbers = {pygame.K_1: 0, pygame.K_2: 1, pygame.K_3: 2}
        if key in numbers and numbers[key] < len(self.weapons):
            self.weapon = self.weapons[numbers[key]]
        elif key == pygame.K_q:
            i = self.weapons.index(self.weapon)
            self.weapon = self.weapons[(i + 1) % len(self.weapons)]

    def try_shoot(self):
        self.shot_this_frame = False
        if self.shoot_wait > 0:
            self.shoot_wait -= 1
        if self.flower_wait > 0:
            self.flower_wait -= 1
        if self.phase in ("survive", "clear"):
            return
        if self.keys[pygame.K_SPACE] and self.shoot_wait == 0:
            self.shots.add(SP.Shot(self.weapon, self.player.rect.centerx, self.player.rect.top))
            self.shoot_wait = sec(S.SHOT_COOLDOWN[self.weapon])
            self.shot_this_frame = True
            self.game.sounds["shoot"].play()

    def update(self, keys):
        if self.done:
            return self.done
        if self.paused:
            return None
        self.keys = keys
        self.frame += 1
        if self.hint_left > 0:
            self.hint_left -= 1
        self.player.update(self)
        self.try_shoot()
        self.update_phase()
        for group in (self.shots, self.enemies, self.boats, self.enemy_bullets,
                      self.hazards, self.flowers, self.pickups, self.effects):
            group.update(self)
        if self.boss:
            self.boss.update(self)
        if self.mirror:
            self.mirror.update(self)
        self.check_hits()
        if self.player.hearts <= 0:
            self.done = "lose"
        return self.done

    def check_hits(self):
        score = 0
        # 1. 玩家的射擊物打到敵人、小船、Boss
        for shot in list(self.shots):
            enemy = pygame.sprite.spritecollideany(shot, self.enemies)
            if enemy:
                shot.kill()
                if enemy.weakness and shot.kind != enemy.weakness:   # 用錯射擊物，被彈開
                    self.effects.add(SP.float_text("彈開", shot.rect.center, S.GRAY))
                    continue
                enemy.kill()
                score += S.SCORE_ENEMY
                self.effects.add(SP.Explosion(enemy.rect.center, 22))
                if enemy.kind == "信使":   # 變回人形，慢慢飄走
                    self.effects.add(SP.FloatUp(enemy.image, enemy.rect.center, 40))
                if enemy.kind == "回憶" and self.boss:
                    self.boss.hp -= 1
                self.game.sounds["explode"].play()
                continue

            boat = pygame.sprite.spritecollideany(shot, self.boats)
            if boat:
                shot.kill()
                if boat.rescued():   # 打到已經救出的船：扣分
                    score += S.SCORE_HIT_BOAT
                    self.effects.add(SP.float_text(str(S.SCORE_HIT_BOAT), boat.rect.center, S.RED))
                elif boat.hit_shell():   # 霧殼破了：救出小船，回憶飄出來
                    score += S.SCORE_BOAT
                    self.saved_here += 1
                    self.game.boats_saved += 1
                    self.effects.add(SP.FloatUp(boat.memory_image, boat.rect.center, 70))
                    self.effects.add(SP.float_text(f"+{S.SCORE_BOAT}", boat.rect.midtop, S.GOLD))
                    self.game.sounds["power"].play()
                continue

            if self.boss and self.boss.take_hit(shot):   # 打中 Boss 的弱點
                shot.kill()
                self.effects.add(SP.Explosion(shot.rect.center, 14))

        self.game.score = max(0, self.game.score + score)

        # 2. 光之花擋住敵人的子彈
        pygame.sprite.groupcollide(self.enemy_bullets, self.flowers, True, False, pygame.sprite.collide_circle)

        # 3. 玩家被打中
        hurt = pygame.sprite.spritecollide(self.player, self.enemy_bullets, True, pygame.sprite.collide_circle)
        hurt += pygame.sprite.spritecollide(self.player, self.enemies, True, pygame.sprite.collide_circle)
        hurt += [h for h in self.hazards if h.hits(self.player)]
        if hurt and self.player.hit():
            self.game.sounds["die"].play()
            self.effects.add(SP.Explosion(self.player.rect.center, 30, (255, 120, 120)))

        # 4. 撿到信瓶：補一顆心
        for _ in pygame.sprite.spritecollide(self.player, self.pickups, True):
            self.player.hearts = min(S.PLAYER_HEARTS, self.player.hearts + 1)
            self.effects.add(SP.float_text("+1", self.player.rect.midtop, S.GREEN))
            self.game.sounds["power"].play()

    # ---------------- 畫面 ----------------
    def text(self, screen, msg, font, color, center):
        surf = font.render(msg, True, color)
        screen.blit(surf, surf.get_rect(center=center))

    def draw(self, screen):
        self.flowers.draw(screen)
        self.boats.draw(screen)
        if self.boss:
            screen.blit(self.boss.image, self.boss.rect)
            self.boss.draw_weak_spot(screen)
        if self.mirror:
            screen.blit(self.mirror.image, self.mirror.rect)
        self.enemies.draw(screen)
        self.hazards.draw(screen)
        self.pickups.draw(screen)
        self.enemy_bullets.draw(screen)
        self.shots.draw(screen)
        screen.blit(self.player.image, self.player.rect)
        self.effects.draw(screen)
        self.draw_hud(screen)
        if self.paused:
            self.draw_pause(screen)

    def draw_pause(self, screen):
        cx, cy = S.WIDTH // 2, S.HEIGHT // 2
        shade = pygame.Surface((S.WIDTH, S.HEIGHT), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 175))
        screen.blit(shade, (0, 0))
        box = pygame.Rect(40, cy - 85, S.WIDTH - 80, 170)
        pygame.draw.rect(screen, (15, 25, 45), box, border_radius=12)
        pygame.draw.rect(screen, S.GOLD, box, 2, border_radius=12)
        self.text(screen, "遊戲暫停", self.font_big, S.GOLD, (cx, cy - 42))
        self.text(screen, "按 P 鍵：繼續戰鬥", self.font, S.WHITE, (cx, cy + 5))
        self.text(screen, "按 M 鍵：回到標題畫面", self.font, S.GRAY, (cx, cy + 42))

    def draw_hud(self, screen):
        cx = S.WIDTH // 2
        # 燈芯心
        for i in range(S.PLAYER_HEARTS):
            img = IMAGES["heart_full"] if i < self.player.hearts else IMAGES["heart_empty"]
            screen.blit(img, (10 + i * 30, 10))
        # 分數、救出的小船、暫停提示
        self.text(screen, f"分數 {self.game.score}", self.font, S.WHITE, (S.WIDTH - 60, 20))
        if self.level["boat_count"] and self.phase != "survive":
            self.text(screen, f"小船 {self.saved_here}/{self.level['boat_count']}", self.font, S.GOLD,
                      (S.WIDTH - 60, 42))
            self.text(screen, "[P] 暫停", self.font, S.GRAY, (S.WIDTH - 60, 64))
        else:
            self.text(screen, "[P] 暫停", self.font, S.GRAY, (S.WIDTH - 60, 42))

        if self.phase == "mob":
            self.text(screen, f"Boss 倒數 {self.mob_left // S.FPS + 1}", self.font, S.WHITE, (cx, 20))
        elif self.phase == "boss" and not self.boss.entering():
            self.draw_boss_bar(screen)
        elif self.phase == "clear":
            self.draw_clear(screen)
        elif self.phase == "survive" and self.hint_left == 0:
            self.text(screen, f"撐住！ {self.survive_left // S.FPS + 1}", self.font_big, S.GOLD, (cx, 60))

        # 射擊物（關卡四可以切換）
        if len(self.weapons) > 1 and self.phase != "survive":
            for i, w in enumerate(self.weapons):
                box = pygame.Rect(10 + i * 46, S.HEIGHT - 52, 40, 40)
                pygame.draw.rect(screen, (10, 20, 40), box, border_radius=6)
                pygame.draw.rect(screen, S.GOLD if w == self.weapon else S.GRAY, box, 2, border_radius=6)
                icon = IMAGES[SP.SHOT_IMAGES[w]]
                screen.blit(icon, icon.get_rect(center=box.center))
                self.text(screen, str(i + 1), self.font, S.WHITE, (box.right - 6, box.top + 8))
        # 光之花（按 X）
        if "種子" in self.weapons and self.phase != "survive":
            icon = IMAGES["flower"].copy()
            icon.set_alpha(255 if self.flower_wait == 0 else 90)
            rect = icon.get_rect(bottomright=(S.WIDTH - 8, S.HEIGHT - 8))
            screen.blit(icon, rect)
            self.text(screen, "X", self.font, S.WHITE, (rect.left - 8, rect.centery))

        # 開場提示
        if self.hint_left > 0:
            hint = "不要亂動" if self.phase == "survive" else self.level.get("hint", "")
            if hint:
                lines = self.game.wrap(hint, self.font, S.WIDTH - 60)
                box = pygame.Rect(20, S.HEIGHT // 2 - 20, S.WIDTH - 40, len(lines) * 22 + 16)
                shade = pygame.Surface(box.size, pygame.SRCALPHA)
                shade.fill((0, 0, 0, 170))
                screen.blit(shade, box)
                for i, line in enumerate(lines):
                    self.text(screen, line, self.font, S.WHITE, (cx, box.top + 19 + i * 22))

    def draw_boss_bar(self, screen):
        frame = self.bar_frame
        rect = frame.get_rect(midtop=(S.WIDTH // 2, 30))
        # 血條的內框位置（照 boss血條 圖片量的比例）
        inner = pygame.Rect(rect.x + rect.width * 0.24, rect.y + rect.height * 0.37,
                            rect.width * 0.52, rect.height * 0.25)
        fill_w = int(inner.width * max(self.boss.hp, 0) / self.boss.max_hp)
        if fill_w > 0:
            fill = pygame.transform.smoothscale(IMAGES["bossbar_fill"], (fill_w, inner.height))
            screen.blit(fill, inner.topleft)
        screen.blit(frame, rect)
        self.text(screen, self.boss.name, self.font, S.GOLD, (S.WIDTH // 2, rect.bottom + 2))

    def draw_clear(self, screen):
        cx, cy = S.WIDTH // 2, S.HEIGHT // 3
        part = self.level.get("part")
        if part:
            img = IMAGES[S.PART_IMAGES[part]]
            screen.blit(img, img.get_rect(center=(cx, cy)))
            self.text(screen, f"獲得零件：{part}", self.font_big, S.GOLD, (cx, cy + 70))
        else:
            self.text(screen, f"擊退了{self.level['boss']}！", self.font_big, S.GOLD, (cx, cy))
