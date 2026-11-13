"""
main.py — 遊戲主程式
============================================
遊戲流程（狀態）：
  menu 開始畫面 → story 劇情對話 → playing 遊戲中 → 過關後回到 story 進下一關
                                         ↘ 命用完 → gameover
  最後一關過關 → ending 結局 → win 勝利畫面

操作：← → 或 A D 移動、空白鍵射擊、空白鍵翻對話、ESC 離開
"""
import random
import pygame

import settings as S
import assets as A
import sprites as SP
from levels import LEVELS, ENDING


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
        self.font_big = A.font(40)
        self.font = A.font(22)
        self.font_small = A.font(16)

        self.running = True
        self.state = "menu"

    # ---------------- 流程控制 ----------------
    def new_game(self):
        self.score = 0
        self.level_index = 0
        self.player = SP.Player()
        self.start_story(LEVELS[0]["intro"], next_state="playing")

    def start_story(self, lines, next_state):
        self.story_lines = list(lines) or [""]
        self.story_index = 0
        self.after_story = next_state
        self.state = "story"
        if next_state == "playing":
            self.setup_level()

    def setup_level(self):
        level = LEVELS[self.level_index]
        self.all_sprites = pygame.sprite.Group(self.player)
        self.rocks = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.powers = pygame.sprite.Group()
        for _ in range(level["rock_count"]):
            self.add_rock()

    def add_rock(self):
        rock = SP.Rock(LEVELS[self.level_index]["speed_bonus"])
        self.rocks.add(rock)
        self.all_sprites.add(rock)

    # ---------------- 主迴圈 ----------------
    def run(self):
        while self.running:
            self.clock.tick(S.FPS)
            self.step(pygame.event.get())
        pygame.quit()

    def step(self, events):
        """處理一個畫面（一幀）：讀輸入 → 更新 → 畫圖。"""
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                else:
                    self.on_key(event.key)

        if self.state == "playing":
            self.update_playing()
        self.draw()

    def on_key(self, key):
        if self.state in ("menu", "gameover", "win") and key in (pygame.K_SPACE, pygame.K_RETURN):
            self.new_game()
        elif self.state == "story" and key in (pygame.K_SPACE, pygame.K_RETURN):
            self.story_index += 1
            if self.story_index >= len(self.story_lines):
                self.state = self.after_story

    def update_playing(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_SPACE] and self.player.can_shoot():
            new_bullets = self.player.shoot()
            self.bullets.add(*new_bullets)
            self.all_sprites.add(*new_bullets)
            self.sounds["shoot"].play()

        self.all_sprites.update()

        # 子彈打到石頭
        hits = pygame.sprite.groupcollide(self.rocks, self.bullets, True, True)
        for rock in hits:
            self.score += rock.radius
            self.sounds["explode"].play()
            self.all_sprites.add(SP.Explosion(rock.rect.center, rock.radius))
            if random.random() < S.POWER_DROP_CHANCE:
                power = SP.Power(rock.rect.center)
                self.powers.add(power)
                self.all_sprites.add(power)
            self.add_rock()

        # 石頭撞到玩家
        if not self.player.is_invincible():
            hits = pygame.sprite.spritecollide(self.player, self.rocks, True, pygame.sprite.collide_circle)
            for rock in hits:
                self.player.health -= rock.radius * 2
                self.all_sprites.add(SP.Explosion(rock.rect.center, rock.radius))
                self.add_rock()
                if self.player.health <= 0:
                    self.sounds["die"].play()
                    self.all_sprites.add(SP.Explosion(self.player.rect.center, 50))
                    self.player.lose_life()
                    if self.player.lives <= 0:
                        self.state = "gameover"
                        return
                    break

        # 吃到道具
        for power in pygame.sprite.spritecollide(self.player, self.powers, True):
            self.sounds["power"].play()
            if power.type == "heal":
                self.player.health = min(S.PLAYER_MAX_HEALTH, self.player.health + S.HEAL_AMOUNT)
            elif power.type == "gun":
                self.player.upgrade_gun()

        # 過關判斷
        if self.score >= LEVELS[self.level_index]["goal_score"]:
            self.level_index += 1
            if self.level_index >= len(LEVELS):
                self.start_story(ENDING, next_state="win")
            else:
                self.start_story(LEVELS[self.level_index]["intro"], next_state="playing")

    # ---------------- 畫面 ----------------
    def text(self, msg, font, color, center):
        surf = font.render(msg, True, color)
        self.screen.blit(surf, surf.get_rect(center=center))

    @staticmethod
    def wrap(msg, font, max_width):
        """把太長的句子切成好幾行（中文逐字切）。"""
        lines, cur = [], ""
        for ch in msg:
            if font.size(cur + ch)[0] > max_width:
                lines.append(cur)
                cur = ch
            else:
                cur += ch
        return lines + [cur]

    def draw(self):
        self.screen.blit(SP.IMAGES["background"], (0, 0))
        cx = S.WIDTH // 2

        if self.state == "menu":
            self.text(S.TITLE, self.font_big, S.WHITE, (cx, S.HEIGHT // 3))
            self.text("← → 移動　空白鍵 射擊", self.font, S.WHITE, (cx, S.HEIGHT // 2))
            self.text("按空白鍵開始", self.font, S.YELLOW, (cx, S.HEIGHT * 2 // 3))

        elif self.state == "story":
            title = "結局" if self.after_story == "win" else LEVELS[self.level_index]["name"]
            self.text(title, self.font_big, S.YELLOW, (cx, S.HEIGHT // 3))
            box = pygame.Rect(20, S.HEIGHT - 180, S.WIDTH - 40, 140)
            pygame.draw.rect(self.screen, (20, 20, 40), box)
            pygame.draw.rect(self.screen, S.WHITE, box, 2)
            lines = self.wrap(self.story_lines[self.story_index], self.font_small, box.width - 30)
            for i, line in enumerate(lines):
                y = box.centery - (len(lines) - 1) * 12 + i * 24
                self.text(line, self.font_small, S.WHITE, (box.centerx, y))
            self.text("空白鍵 繼續", self.font_small, S.GRAY, (box.right - 60, box.bottom - 15))

        elif self.state == "playing":
            self.all_sprites.draw(self.screen)
            self.draw_hud()

        elif self.state == "gameover":
            self.text("遊戲結束", self.font_big, S.RED, (cx, S.HEIGHT // 3))
            self.text(f"分數：{self.score}", self.font, S.WHITE, (cx, S.HEIGHT // 2))
            self.text("按空白鍵重新開始", self.font, S.YELLOW, (cx, S.HEIGHT * 2 // 3))

        elif self.state == "win":
            self.text("任務完成！", self.font_big, S.GREEN, (cx, S.HEIGHT // 3))
            self.text(f"分數：{self.score}", self.font, S.WHITE, (cx, S.HEIGHT // 2))
            self.text("按空白鍵再玩一次", self.font, S.YELLOW, (cx, S.HEIGHT * 2 // 3))

        pygame.display.flip()

    def draw_hud(self):
        # 分數
        level = LEVELS[self.level_index]
        self.text(f"{self.score} / {level['goal_score']}", self.font, S.WHITE, (S.WIDTH // 2, 20))
        # 血條
        ratio = max(self.player.health, 0) / S.PLAYER_MAX_HEALTH
        pygame.draw.rect(self.screen, S.GREEN, (10, 10, int(100 * ratio), 10))
        pygame.draw.rect(self.screen, S.WHITE, (10, 10, 100, 10), 2)
        # 剩幾條命
        icon = pygame.transform.smoothscale(SP.IMAGES["player"], (20, 16))
        for i in range(self.player.lives):
            self.screen.blit(icon, (S.WIDTH - 30 - i * 25, 8))


if __name__ == "__main__":
    Game().run()
