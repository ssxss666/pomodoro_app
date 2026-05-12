"""统计查看窗口"""

import customtkinter as ctk
import tkinter as tk
from config import (
    FONT_FAMILY, FONT_LABEL, FONT_STATS,
    COLOR_GRADIENT_TOP, COLOR_GRADIENT_BOTTOM,
    COLOR_PRIMARY, COLOR_PRIMARY_DIM, COLOR_PRIMARY_LIGHT,
    COLOR_TEXT_DARK, COLOR_TEXT_LIGHT, COLOR_TEXT_MUTED,
    COLOR_CARD, COLOR_SHADOW,
)


class StatsView(ctk.CTkToplevel):
    def __init__(self, parent, stats_manager):
        super().__init__(parent)
        self._stats = stats_manager

        self.title("统计数据")
        self.geometry("450x560")
        self.resizable(True, True)
        self.minsize(380, 420)

        self._create_gradient_background()
        self._build_ui()
        self._load_data()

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
            self, text="📊  统计数据", font=FONT_LABEL,
            text_color=COLOR_TEXT_LIGHT, fg_color="transparent",
        ).pack(pady=(22, 16))

        # ── 今日 ──
        self._make_stat_card("今 日", "today_label")

        # ── 本周 ──
        self._make_stat_card("本 周", "week_label")

        # ── 总计 ──
        self._make_stat_card("总 计", "all_label")

        # ── 最近记录 ──
        shadow = ctk.CTkFrame(self, fg_color=COLOR_SHADOW, corner_radius=14)
        shadow.pack(pady=(6, 8), padx=24, fill="both", expand=True)
        card = ctk.CTkFrame(shadow, fg_color=COLOR_CARD, corner_radius=12)
        card.pack(padx=2, pady=(0, 3), fill="both", expand=True)

        ctk.CTkLabel(
            card, text="最近记录",
            font=(FONT_FAMILY, 14, "bold"), text_color=COLOR_PRIMARY,
            fg_color="transparent",
        ).pack(pady=(12, 6))

        self.history_frame = ctk.CTkScrollableFrame(
            card, fg_color="transparent", height=140,
        )
        self.history_frame.pack(padx=12, pady=(0, 10), fill="both", expand=True)

        self.history_container = ctk.CTkFrame(
            self.history_frame, fg_color="transparent",
        )
        self.history_container.pack(fill="x")

        # 关闭按钮
        ctk.CTkButton(
            self, text="关 闭", width=100, height=36,
            font=(FONT_FAMILY, 14), corner_radius=18,
            fg_color="transparent", border_width=2,
            border_color=COLOR_SHADOW, text_color=COLOR_TEXT_MUTED,
            hover_color=COLOR_PRIMARY_LIGHT,
            command=self.destroy,
        ).pack(pady=(0, 22))

    def _make_stat_card(self, title, label_attr):
        shadow = ctk.CTkFrame(self, fg_color=COLOR_SHADOW, corner_radius=14)
        shadow.pack(pady=6, padx=24, fill="x")
        card = ctk.CTkFrame(shadow, fg_color=COLOR_CARD, corner_radius=12)
        card.pack(padx=2, pady=(0, 3), fill="x")

        ctk.CTkLabel(
            card, text=title,
            font=(FONT_FAMILY, 14, "bold"), text_color=COLOR_PRIMARY,
            fg_color="transparent",
        ).pack(pady=(12, 2))

        label = ctk.CTkLabel(
            card, text="", font=FONT_STATS,
            text_color=COLOR_TEXT_DARK, fg_color="transparent",
            wraplength=360,
        )
        label.pack(pady=(0, 12))
        setattr(self, label_attr, label)

    def _load_data(self):
        # 今日
        today = self._stats.get_today_stats()
        self.today_label.configure(
            text=(
                f"番茄数：{today['pomodoros']} 个\n"
                f"专注时间：{today['work_minutes']} 分钟\n"
                f"休息时间：{today['break_minutes']} 分钟"
            )
        )

        # 本周
        week_data = self._stats.get_week_stats()
        total_week = sum(d["pomodoros"] for d in week_data)
        weekday_abbr = ["一", "二", "三", "四", "五", "六", "日"]
        week_parts = []
        for i, d in enumerate(week_data):
            abbr = weekday_abbr[i]
            bar = "█" * min(d["pomodoros"], 8)
            week_parts.append(f"周{abbr}：{bar} {d['pomodoros']} 个")
        self.week_label.configure(
            text=f"合计：{total_week} 个番茄\n" + "\n".join(week_parts)
        )

        # 全部
        all_time = self._stats.get_all_time_stats()
        self.all_label.configure(
            text=(
                f"总番茄数：{all_time['total_pomodoros']} 个\n"
                f"总时长：{all_time['total_hours']} 小时\n"
                f"活跃天数：{all_time['days_used']} 天"
            )
        )

        # 最近记录
        for w in self.history_container.winfo_children():
            w.destroy()

        recent = self._stats.get_recent_sessions(15)
        if not recent:
            ctk.CTkLabel(
                self.history_container, text="暂无记录",
                font=FONT_STATS, text_color=COLOR_TEXT_MUTED,
                fg_color="transparent",
            ).pack()
        else:
            for s in recent:
                type_icon = "🍅" if s["type"] == "work" else "☕"
                text = (
                    f"{type_icon}  {s['date']}  {s['start_time']}-{s['end_time']}"
                    f"    {s['duration_minutes']} 分钟"
                )
                row = ctk.CTkFrame(self.history_container, fg_color="transparent")
                row.pack(fill="x", pady=3)
                ctk.CTkLabel(
                    row, text=text, font=FONT_STATS, anchor="w",
                    text_color=COLOR_TEXT_DARK, fg_color="transparent",
                ).pack(anchor="w", padx=4)
