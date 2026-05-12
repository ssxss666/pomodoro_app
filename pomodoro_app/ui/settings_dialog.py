"""设置弹窗"""

import customtkinter as ctk
import tkinter as tk
import os
import json
from config import (
    DEFAULT_WORK_MINUTES, DEFAULT_BREAK_MINUTES,
    DEFAULT_LONG_BREAK_MINUTES, DEFAULT_LONG_BREAK_INTERVAL,
    SETTINGS_FILE, FONT_FAMILY, FONT_LABEL, FONT_STATS,
    COLOR_GRADIENT_TOP, COLOR_GRADIENT_BOTTOM,
    COLOR_PRIMARY, COLOR_PRIMARY_DIM, COLOR_PRIMARY_LIGHT,
    COLOR_TEXT_DARK, COLOR_TEXT_LIGHT, COLOR_TEXT_MUTED,
    COLOR_CARD, COLOR_SHADOW,
)


def load_settings():
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_settings(settings_dict):
    os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings_dict, f, indent=2)


class SettingsDialog(ctk.CTkToplevel):
    def __init__(self, parent, settings, on_save=None):
        super().__init__(parent)
        self._settings = dict(settings)
        self._on_save_callback = on_save

        self.title("设置")
        self.geometry("400x520")
        self.resizable(False, False)
        self.grab_set()

        self._create_gradient_background()
        self._build_ui()
        self._load_values()

    def _create_gradient_background(self):
        self._bg_canvas = tk.Canvas(self, highlightthickness=0, bd=0)
        self._bg_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._bg_canvas.bind("<Configure>", self._draw_gradient)

    def _draw_gradient(self, event=None):
        w = max(self._bg_canvas.winfo_width(), 2)
        h = max(self._bg_canvas.winfo_height(), 2)
        self._bg_canvas.delete("gradient")

        r1, g1, b1 = 0x3D, 0x1F, 0x21
        r2, g2, b2 = 0x36, 0x36, 0x36
        step = 4
        for y in range(0, h, step):
            ratio = y / max(h - 1, 1)
            r = int(r1 + (r2 - r1) * ratio)
            g = int(g1 + (g2 - g1) * ratio)
            b = int(b1 + (b2 - b1) * ratio)
            self._bg_canvas.create_rectangle(
                0, y, w, y + step, fill=f"#{r:02x}{g:02x}{b:02x}",
                outline="", tags="gradient"
            )

    def _build_ui(self):
        # 标题
        ctk.CTkLabel(
            self, text="⚙  设置", font=FONT_LABEL,
            text_color=COLOR_TEXT_LIGHT, fg_color="transparent",
        ).pack(pady=(24, 20))

        # 设置卡片
        shadow = ctk.CTkFrame(
            self, fg_color=COLOR_SHADOW, corner_radius=18,
        )
        shadow.pack(pady=4, padx=30, fill="x")
        card = ctk.CTkFrame(shadow, fg_color=COLOR_CARD, corner_radius=16)
        card.pack(padx=2, pady=(0, 3), fill="x")
        card_inner = ctk.CTkFrame(card, fg_color="transparent")
        card_inner.pack(padx=16, pady=(16, 12), fill="x")

        # 工作时长
        self.work_frame, self.work_entry = self._make_entry_row(card_inner, "工作时长（分钟）")
        self.work_frame.pack(pady=8, fill="x")

        # 短休息
        self.break_frame, self.break_entry = self._make_entry_row(card_inner, "短休息（分钟）")
        self.break_frame.pack(pady=8, fill="x")

        # 长休息
        self.long_frame, self.long_entry = self._make_entry_row(card_inner, "长休息（分钟）")
        self.long_frame.pack(pady=8, fill="x")

        # 长休息间隔
        self.interval_frame, self.interval_entry = self._make_entry_row(card_inner, "长休息间隔（次）")
        self.interval_frame.pack(pady=8, fill="x")

        ctk.CTkLabel(card_inner, text="").pack(pady=(6, 0))

        # 音效开关
        self.sound_switch = ctk.CTkSwitch(
            card_inner, text="音效提醒", font=FONT_STATS,
            text_color=COLOR_TEXT_DARK,
            progress_color=COLOR_PRIMARY,
            button_color=COLOR_PRIMARY,
        )
        self.sound_switch.pack(pady=6, anchor="w", padx=4)

        # 通知开关
        self.notification_switch = ctk.CTkSwitch(
            card_inner, text="桌面通知", font=FONT_STATS,
            text_color=COLOR_TEXT_DARK,
            progress_color=COLOR_PRIMARY,
            button_color=COLOR_PRIMARY,
        )
        self.notification_switch.pack(pady=6, anchor="w", padx=4)

        # 按钮
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=(20, 24))

        ctk.CTkButton(
            btn_frame, text="取 消", width=110, height=40,
            font=(FONT_FAMILY, 15), corner_radius=20,
            fg_color="transparent", border_width=2,
            border_color=COLOR_SHADOW, text_color=COLOR_TEXT_MUTED,
            hover_color=COLOR_PRIMARY_LIGHT,
            command=self.destroy,
        ).pack(side="left", padx=12)

        ctk.CTkButton(
            btn_frame, text="保 存", width=110, height=40,
            font=(FONT_FAMILY, 15, "bold"), corner_radius=20,
            fg_color=COLOR_PRIMARY, hover_color=COLOR_PRIMARY_DIM,
            text_color=COLOR_TEXT_LIGHT,
            command=self._on_save,
        ).pack(side="left", padx=12)

    def _make_entry_row(self, parent, label):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        ctk.CTkLabel(
            frame, text=label, font=FONT_STATS,
            text_color=COLOR_TEXT_DARK, fg_color="transparent",
        ).pack(side="left")
        entry = ctk.CTkEntry(
            frame, width=80, height=32,
            font=FONT_STATS, border_color="#B0A5A5",
            fg_color="#E5DED5",
        )
        entry.pack(side="right")
        return frame, entry

    def _load_values(self):
        self.work_entry.insert(0, str(self._settings.get("work_minutes", DEFAULT_WORK_MINUTES)))
        self.break_entry.insert(0, str(self._settings.get("break_minutes", DEFAULT_BREAK_MINUTES)))
        self.long_entry.insert(0, str(self._settings.get("long_break_minutes", DEFAULT_LONG_BREAK_MINUTES)))
        self.interval_entry.insert(0, str(self._settings.get("long_break_interval", DEFAULT_LONG_BREAK_INTERVAL)))

        if self._settings.get("sound_enabled", True):
            self.sound_switch.select()
        else:
            self.sound_switch.deselect()

        if self._settings.get("notification_enabled", True):
            self.notification_switch.select()
        else:
            self.notification_switch.deselect()

    def _on_save(self):
        try:
            work = int(self.work_entry.get())
            brk = int(self.break_entry.get())
            long_brk = int(self.long_entry.get())
            interval = int(self.interval_entry.get())
            if work < 1 or brk < 1 or long_brk < 1 or interval < 1:
                raise ValueError("数值必须为正数")
        except ValueError:
            return

        new_settings = {
            "work_minutes": work,
            "break_minutes": brk,
            "long_break_minutes": long_brk,
            "long_break_interval": interval,
            "sound_enabled": self.sound_switch.get(),
            "notification_enabled": self.notification_switch.get(),
        }
        save_settings(new_settings)
        if self._on_save_callback:
            self._on_save_callback(new_settings)
        self.destroy()
