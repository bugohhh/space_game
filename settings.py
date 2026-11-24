"""
settings.py — 遊戲的所有數值設定
================================
想調整遊戲手感（速度、血量、難度）只要改這個檔案，不用動其他程式。
"""

# ---------- 視窗 ----------
WIDTH = 432          # 視窗寬度（像素），配合背景圖 9:16 的比例
HEIGHT = 768         # 視窗高度（像素）
FPS = 60             # 每秒畫面更新次數
TITLE = "遺忘之海的守燈人"   # 視窗標題

# ---------- 顏色 (R, G, B) ----------
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 220, 0)
RED = (230, 40, 40)
YELLOW = (255, 220, 0)
BLUE = (60, 140, 255)
GRAY = (150, 150, 150)
GOLD = (240, 210, 140)

# ---------- 對話畫面 ----------
LEFT_SPEAKERS = ["阿燈"]           # 這些角色的話放左邊（藍色），其他角色放右邊（紫色）
BUBBLE_LEFT = (40, 85, 160)        # 左邊對話泡泡顏色
BUBBLE_RIGHT = (105, 65, 150)      # 右邊對話泡泡顏色
NARRATION_BG = (10, 15, 35)        # 旁白框顏色
PORTRAIT_SIZE = 56                 # 頭像大小（像素）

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

# ---------- 結局 ----------
GOOD_ENDING_SAVE_RATIO = 0.7   # 救出小船的比例要達到多少才能走結局 A（0.7 = 70%）

# ---------- 標題畫面 ----------
START_BUTTON = (138, 533, 156, 44)   # 標題圖上「開始」按鈕的位置 (x, y, 寬, 高)，可以用滑鼠點

# ---------- 素材 ----------
# 把圖片 / 音效放進 assets/ 資料夾，檔名照下面填，遊戲就會自動換上。
# 找不到檔案時會用簡單的圖形代替，所以沒有素材也能玩。
ASSET_DIR = "assets"
IMAGES = {
    # 背景（9:16 直式）
    "bg_title": "backgrounds/title.png",
    "bg_prologue": "backgrounds/prologue.png",
    "bg_stage1": "backgrounds/stage1.png",
    "bg_stage2": "backgrounds/stage2.png",
    "bg_stage3": "backgrounds/stage3.png",
    "bg_stage4": "backgrounds/stage4.png",
    "bg_ending_a": "backgrounds/ending_a.png",
    "bg_ending_b": "backgrounds/ending_b.png",
    # 介面
    "narration_box": "ui/narration_box.png",
    "choice_button": "ui/choice_button.png",
    "next_arrow": "ui/next_arrow.png",
    # 戰鬥（還沒換成正式素材）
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

# 角色頭像：對話裡的「角色名」對應到哪張圖
# 「師父（殘影）」這種有括號的名字，會自動找「師父」的頭像
PORTRAITS = {
    "阿燈": "portraits/adeng.png",
    "領航": "portraits/owl.png",
    "師父": "portraits/master.png",
    "迷霧鯨": "portraits/whale.png",
    "沉船船長": "portraits/captain.png",
    "倒影": "portraits/reflection.png",
    "遺忘潮": "portraits/tide.png",
}
