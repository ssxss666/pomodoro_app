"""常量、枚举、数据路径定义"""

import os
from enum import Enum, auto


class TimerState(Enum):
    IDLE = auto()
    RUNNING = auto()
    PAUSED = auto()
    BREAK = auto()


class SessionType(Enum):
    WORK = "work"
    BREAK = "break"


# 默认时长（分钟）
DEFAULT_WORK_MINUTES = 25
DEFAULT_BREAK_MINUTES = 5
DEFAULT_LONG_BREAK_MINUTES = 15
DEFAULT_LONG_BREAK_INTERVAL = 4  # 每 N 个番茄后触发长休息

# 窗口尺寸
WINDOW_WIDTH = 440
WINDOW_HEIGHT = 620

# 字体配置
FONT_FAMILY = "Microsoft YaHei"
FONT_TIMER = (FONT_FAMILY, 68, "bold")
FONT_LABEL = (FONT_FAMILY, 20, "bold")
FONT_BUTTON = (FONT_FAMILY, 17)
FONT_STATS = (FONT_FAMILY, 14)
FONT_SMALL = (FONT_FAMILY, 12)

# ── 配色方案 ──

# 渐变背景 — 深色主题
COLOR_GRADIENT_TOP = "#3D1F21"       # 深勃艮第红
COLOR_GRADIENT_BOTTOM = "#363636"    # 深灰

# 主色
COLOR_PRIMARY = "#8D3133"            # 勃艮第红 — 按钮填充、进度条、强调
COLOR_PRIMARY_DIM = "#762A2C"        # 深色变体 — hover
COLOR_PRIMARY_LIGHT = "#EADFDF"      # 浅色变体 — 标签背景

# 文字
COLOR_TEXT_DARK = "#363636"          # 深灰 — 卡片/浅色背景上文字
COLOR_TEXT_LIGHT = "#FFFFFF"         # 白色 — 深色背景上文字
COLOR_TEXT_MUTED = "#8A7E7E"         # 灰 — 次要文字

# 卡片 & 阴影
COLOR_CARD = "#D9D2C5"               # 米白卡片底色
COLOR_SHADOW = "#A09898"             # 暖灰卡片阴影

# 休息模式
COLOR_BREAK = "#8D3133"              # 勃艮第红（统一）
COLOR_BREAK_DIM = "#6B2527"

# 状态
COLOR_IDLE = "#7A7070"               # 空闲态灰色

# ── 兼容旧引用 ──
COLOR_WORK = "#8D3133"
COLOR_WORK_DIM = "#762A2C"

# 数据目录 (Windows AppData)
DATA_DIR = os.path.join(os.environ.get("APPDATA", os.path.expanduser("~")), "PomodoroApp")
STATS_FILE = os.path.join(DATA_DIR, "stats.json")
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
