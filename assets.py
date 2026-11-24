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


def load_raw(filename):
    """讀取 assets/ 裡的圖片，保持原本大小；找不到就回傳 None。"""
    if filename and os.path.exists(_path(filename)):
        return pygame.image.load(_path(filename)).convert_alpha()
    return None


def load_portrait(name, size):
    """讀取角色頭像。「師父（殘影）」會去找「師父」的頭像。找不到就畫一個圓圈加名字第一個字。"""
    short = name.split("（")[0].split("(")[0]
    img = load_raw(S.PORTRAITS.get(name) or S.PORTRAITS.get(short))
    if img:
        return pygame.transform.smoothscale(img, (size, size))
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    pygame.draw.circle(surf, S.GRAY, (size // 2, size // 2), size // 2)
    txt = font(size // 2).render(short[:1], True, S.WHITE)
    surf.blit(txt, txt.get_rect(center=(size // 2, size // 2)))
    return surf


def stretch_box(img, width, height, border):
    """把有邊框的框框圖拉成指定大小，邊框不會被拉歪。
    做法：先等比例縮放到指定寬度，再把上、下邊框保留，只拉長中間那一段。
    border 是縮放後邊框的厚度（像素）。img 是 None 時畫一個簡單的框。"""
    if img is None:
        surf = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(surf, (20, 40, 70, 230), surf.get_rect(), border_radius=8)
        pygame.draw.rect(surf, S.GOLD, surf.get_rect(), 2, border_radius=8)
        return surf
    h = round(img.get_height() * width / img.get_width())
    img = pygame.transform.smoothscale(img, (width, h))
    border = min(border, height // 2, h // 2)
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    surf.blit(img, (0, 0), (0, 0, width, border))                                   # 上邊框
    surf.blit(img, (0, height - border), (0, h - border, width, border))            # 下邊框
    middle = img.subsurface((0, border, width, h - border * 2))
    surf.blit(pygame.transform.smoothscale(middle, (width, height - border * 2)), (0, border))  # 中間
    return surf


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
