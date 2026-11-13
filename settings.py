"""
settings.py — 遊戲的所有數值設定
================================
想調整遊戲手感（速度、血量、難度）只要改這個檔案，不用動其他程式。
"""

# ---------- 視窗 ----------
WIDTH = 500          # 視窗寬度（像素）
HEIGHT = 600         # 視窗高度（像素）
FPS = 60             # 每秒畫面更新次數
TITLE = "太空射擊（暫定名稱）"   # 視窗標題，等劇情組定好遊戲名稱再改

# ---------- 顏色 (R, G, B) ----------
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 220, 0)
RED = (230, 40, 40)
YELLOW = (255, 220, 0)
BLUE = (60, 140, 255)
GRAY = (150, 150, 150)

# ---------- 玩家 ----------
PLAYER_SPEED = 8          # 左右移動速度
PLAYER_MAX_HEALTH = 100   # 每條命的血量
PLAYER_LIVES = 3          # 幾條命
SHOOT_COOLDOWN = 250      # 兩發子彈間隔（毫秒），越小射越快
INVINCIBLE_TIME = 1500    # 復活後無敵時間（毫秒）

# ---------- 子彈 ----------
BULLET_SPEED = 10

# ---------- 石頭（敵人）----------
ROCK_MIN_SPEED_Y = 2      # 往下掉的最慢速度
ROCK_MAX_SPEED_Y = 6      # 往下掉的最快速度
ROCK_MIN_SIZE = 25
ROCK_MAX_SIZE = 60

# ---------- 道具 ----------
POWER_DROP_CHANCE = 0.10  # 打爆石頭掉道具的機率（0.10 = 10%）
POWER_SPEED = 3
HEAL_AMOUNT = 20          # 補血道具回多少血
GUN_UPGRADE_TIME = 5000   # 雙發子彈維持多久（毫秒）

# ---------- 素材 ----------
# 把圖片 / 音效放進 assets/ 資料夾，檔名照下面填，遊戲就會自動換上。
# 找不到檔案時會用簡單的圖形代替，所以沒有素材也能玩。
ASSET_DIR = "assets"
IMAGES = {
    "background": "background.png",
    "player": "player.png",
    "rock": "rock.png",
    "bullet": "bullet.png",
    "power_heal": "power_heal.png",
    "power_gun": "power_gun.png",
}
SOUNDS = {
    "shoot": "shoot.wav",
    "explode": "explode.wav",
    "power": "power.wav",
    "die": "die.wav",
}
MUSIC = "background_music.ogg"   # 背景音樂
