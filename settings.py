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
# 時間單位都是「秒」
PLAYER_SPEED = 5          # 移動速度
PLAYER_HEARTS = 3         # 燈芯心（被打中扣 1 顆，歸零就從這一關開頭重來）
PLAYER_HITBOX = 9         # 被打中的判定半徑（比圖小，比較好躲）
INVINCIBLE_TIME = 1.5     # 被打中後無敵幾秒

# ---------- 射擊物 ----------
SHOT_SPEED = {"光球": 9, "紙飛機": 6, "種子": 8}           # 飛行速度
SHOT_COOLDOWN = {"光球": 0.22, "紙飛機": 0.35, "種子": 0.26}  # 兩發之間隔幾秒，越小射越快
PLANE_TURN = 0.6          # 紙飛機轉彎追蹤的力道
FLOWER_TIME = 5           # 光之花存在幾秒
FLOWER_COOLDOWN = 1.5     # 種花的間隔（秒）
FLOWER_MAX = 2            # 畫面上最多幾朵花

# ---------- 分數 ----------
SCORE_BOAT = 100          # 救出小船
SCORE_ENEMY = 10          # 擊敗敵人
SCORE_HIT_BOAT = -50      # 打到已救出的船

# ---------- 小怪段 ----------
ENEMY_SPAWN_TIME = 1.1    # 每隔幾秒出一隻小怪
BOAT_SHELL_HP = 3         # 霧殼要打幾下才會破
BOAT_SPEED = 1.2          # 小船漂下來的速度
BOTTLE_SPAWN_TIME = 12    # 關卡二：每隔幾秒漂來一個信瓶（撿到補 1 顆心）
MIRROR_DELAY = 2          # 關卡三：鏡中的阿燈模仿玩家幾秒前的動作

# ---------- Boss ----------
BOSS_HP = {"迷霧鯨": 1, "沉船船長": 1, "完美的倒影": 1}
TIDE_IMAGES = 15          # 遺忘潮：要打破幾個回憶影像
# 關卡四「放下武器」後的彈幕：從四面八方飛來，但都會避開玩家站的位置，不亂動就不會被打中
SURVIVE_INTRO = 0.5         # 開頭顯示「不要亂動」提示幾秒，這段時間還不會有子彈
SURVIVE_BULLET_TIME = 0.1    # 每隔幾秒來一波
SURVIVE_BULLETS_PER_WAVE = 8 # 每一波幾顆
SURVIVE_SAFE_DISTANCE = 30  # 子彈的路線離玩家至少幾像素（越小越驚險）

# 零件圖片（過關時顯示）
PART_IMAGES = {"燈芯": "part1", "燈油": "part2", "透鏡": "part3", "火種": "part4"}

# ---------- 結局 ----------
GOOD_ENDING_SAVE_RATIO = 0.7   # 救出小船的比例要達到多少才能走結局 A（0.7 = 70%）

# ---------- 標題畫面 ----------
START_BUTTON = (138, 533, 156, 44)      # 標題圖上「開始」按鈕的位置 (x, y, 寬, 高)，可以用滑鼠點
CONTINUE_BUTTON = (138, 601, 156, 44)   # 標題圖上「繼續」按鈕的位置

# ---------- 大地圖 ----------
# 每一關在大地圖上的位置：button = 可以點的範圍 (x, y, 寬, 高)，label = 關卡名稱的中心點 (x, y)
MAP_SPOTS = [
    {"button": (78, 115, 100, 80), "label": (128, 190)},    # 關卡一：迷霧港
    {"button": (190, 295, 192, 72), "label": (286, 345)},   # 關卡二：沉船墓場
    {"button": (21, 433, 192, 72), "label": (117, 483)},    # 關卡三：鏡之群島
    {"button": (175, 643, 192, 72), "label": (271, 693)},   # 關卡四：風暴之眼
]

# ---------- 素材 ----------
# 把圖片 / 音效放進 assets/ 資料夾，檔名照下面填，遊戲就會自動換上。
# 找不到檔案時會用簡單的圖形代替，所以沒有素材也能玩。
ASSET_DIR = "assets"
IMAGES = {
    # 背景（9:16 直式）
    "bg_title": "backgrounds/title.png",
    "sea_map": "backgrounds/sea_map.png",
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
}
# 戰鬥素材都在 assets/battle/，檔名 = 下面的名字 + .png
for _name in ["player", "player_down", "orb", "plane", "seed", "flower",
              "fog_spirit1", "fog_spirit2", "ghost1", "ghost2", "shard",
              "boat1_gray", "boat2_gray", "boat3_gray", "boat4_gray",
              "boat1_color", "boat2_color", "boat3_color", "boat4_color",
              "memory1", "memory2", "memory3", "memory4",
              "fog_ball", "bubble", "letter_shot", "mirror_shot",
              "whale1", "whale2", "captain1", "captain2", "reflection1", "reflection2", "tide1", "tide2",
              "heart_full", "heart_empty", "bossbar_frame", "bossbar_fill",
              "part1", "part2", "part3", "part4", "bottle"]:
    IMAGES[_name] = "battle/" + _name + ".png"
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
