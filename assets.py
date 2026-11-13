"""
assets.py — 讀取圖片、音效、字型
================================
有素材檔就用素材檔；沒有就用程式畫的圖形代替，讓遊戲在還沒有美術素材時也能跑。
"""
import os
import pygame

import settings as S

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSET_PATH = os.path.join(BASE_DIR, S.ASSET_DIR)


def _path(filename):
    return os.path.join(ASSET_PATH, filename)


def load_image(key, size, fallback):
    """讀取 settings.IMAGES[key] 的圖片並縮放成 size；找不到就呼叫 fallback(size) 畫一個。"""
    filename = S.IMAGES.get(key)
    if filename and os.path.exists(_path(filename)):
        img = pygame.image.load(_path(filename)).convert_alpha()
        return pygame.transform.smoothscale(img, size)
    return fallback(size)


class _SilentSound:
    """沒有音效檔（或電腦沒有音效裝置）時用的假音效，play() 什麼都不做。"""
    def play(self):
        pass


def load_sound(key):
    filename = S.SOUNDS.get(key)
    if pygame.mixer.get_init() and filename and os.path.exists(_path(filename)):
        return pygame.mixer.Sound(_path(filename))
    return _SilentSound()


def play_music():
    if pygame.mixer.get_init() and os.path.exists(_path(S.MUSIC)):
        pygame.mixer.music.load(_path(S.MUSIC))
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(-1)


# 中文字型：依序找電腦裡有的中文字型（Windows 微軟正黑體、Mac 蘋方、Linux Noto）
_CJK_FONTS = [
    "microsoftjhenghei", "microsoftjhengheiui", "mingliu", "pmingliu",
    "pingfangtc", "pingfang", "heitisc", "stheitimedium",
    "notosanscjktc", "notosanscjk", "notosanstc", "wenquanyimicrohei",
]
_font_path = None


def font(size):
    global _font_path
    if _font_path is None:
        custom = _path("font.ttf")          # 放一個 font.ttf 到 assets/ 就會優先使用
        if os.path.exists(custom):
            _font_path = custom
        else:
            _font_path = next((p for p in (pygame.font.match_font(n) for n in _CJK_FONTS) if p), "")
    return pygame.font.Font(_font_path or None, size)


# ---------- 沒有素材時的替代圖形 ----------
def draw_player(size):
    w, h = size
    surf = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.polygon(surf, S.BLUE, [(w // 2, 0), (0, h), (w // 2, h * 3 // 4), (w, h)])
    return surf


def draw_rock(size):
    w, h = size
    surf = pygame.Surface(size, pygame.SRCALPHA)
    pygame.draw.circle(surf, S.GRAY, (w // 2, h // 2), min(w, h) // 2)
    pygame.draw.circle(surf, (110, 110, 110), (w // 3, h // 3), min(w, h) // 6)
    return surf


def draw_bullet(size):
    surf = pygame.Surface(size, pygame.SRCALPHA)
    surf.fill(S.YELLOW)
    return surf


def draw_power(color, letter):
    def _draw(size):
        surf = pygame.Surface(size, pygame.SRCALPHA)
        pygame.draw.circle(surf, color, (size[0] // 2, size[1] // 2), size[0] // 2)
        txt = pygame.font.Font(None, size[0]).render(letter, True, S.WHITE)
        surf.blit(txt, txt.get_rect(center=(size[0] // 2, size[1] // 2)))
        return surf
    return _draw


def draw_background(size):
    import random
    surf = pygame.Surface(size)
    surf.fill(S.BLACK)
    rng = random.Random(1)
    for _ in range(120):   # 畫星星
        pygame.draw.circle(surf, S.WHITE, (rng.randrange(size[0]), rng.randrange(size[1])), rng.choice([1, 1, 2]))
    return surf
