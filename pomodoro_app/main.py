"""Pomodoro Timer 入口"""

import sys
import os
import ctypes

# Windows: 设置 AppUserModelID 使通知正确显示
if sys.platform == "win32":
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("TomatoClock.Timer")
    except Exception:
        pass

import customtkinter as ctk

from config import (
    DATA_DIR, SETTINGS_FILE,
    DEFAULT_WORK_MINUTES, DEFAULT_BREAK_MINUTES,
    DEFAULT_LONG_BREAK_MINUTES, DEFAULT_LONG_BREAK_INTERVAL,
)
from timer_engine import TimerEngine
from notification import NotificationManager
from stats_manager import StatsManager
from ui.main_window import MainWindow
from ui.settings_dialog import load_settings


def main():
    # 外观设置
    ctk.set_appearance_mode("System")
    ctk.set_default_color_theme("blue")

    # 确保数据目录存在
    os.makedirs(DATA_DIR, exist_ok=True)

    # 加载设置
    settings = load_settings()

    # 创建各层实例
    stats = StatsManager()
    notifier = NotificationManager()
    notifier.set_sound_enabled(settings.get("sound_enabled", True))
    notifier.set_notification_enabled(settings.get("notification_enabled", True))

    timer = TimerEngine(
        work_min=settings.get("work_minutes", DEFAULT_WORK_MINUTES),
        break_min=settings.get("break_minutes", DEFAULT_BREAK_MINUTES),
        long_break_min=settings.get("long_break_minutes", DEFAULT_LONG_BREAK_MINUTES),
        long_break_interval=settings.get("long_break_interval", DEFAULT_LONG_BREAK_INTERVAL),
    )

    # 创建主窗口，注入依赖
    app = MainWindow(
        timer=timer,
        notifier=notifier,
        stats=stats,
        settings=settings,
    )

    app.mainloop()


if __name__ == "__main__":
    main()
