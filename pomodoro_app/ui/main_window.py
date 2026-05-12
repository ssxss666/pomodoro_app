"""主界面窗口 — 卡片式布局 + 圆形进度环"""

import customtkinter as ctk
import tkinter as tk
import tkinter.messagebox as msgbox

from config import (
    TimerState, SessionType, WINDOW_WIDTH, WINDOW_HEIGHT,
    FONT_FAMILY, FONT_TIMER, FONT_LABEL, FONT_BUTTON, FONT_STATS, FONT_SMALL,
    COLOR_WORK, COLOR_WORK_DIM, COLOR_BREAK, COLOR_BREAK_DIM, COLOR_IDLE,
    COLOR_GRADIENT_TOP, COLOR_GRADIENT_BOTTOM,
    COLOR_PRIMARY, COLOR_PRIMARY_DIM, COLOR_PRIMARY_LIGHT,
    COLOR_TEXT_DARK, COLOR_TEXT_LIGHT, COLOR_TEXT_MUTED,
    COLOR_CARD, COLOR_SHADOW,
)
from timer_engine import TimerEngine
from notification import NotificationManager
from stats_manager import StatsManager
from ui.settings_dialog import SettingsDialog
from ui.stats_view import StatsView


class MainWindow(ctk.CTk):
    def __init__(self, timer: TimerEngine, notifier: NotificationManager,
                 stats: StatsManager, settings: dict):
        super().__init__()

        self._timer = timer
        self._notifier = notifier
        self._stats = stats
        self._settings = settings
        self._after_id = None

        self._setup_window()
        self._create_gradient_background()
        self._build_ui()
        self._bind_events()
        self._update_display()
        self._draw_ring()

    # ═══════════════════════════════════════════
    #  窗口配置
    # ═══════════════════════════════════════════

    def _setup_window(self):
        self.title("番茄时钟")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.minsize(400, 580)
        self.resizable(True, True)
        self.protocol("WM_DELETE_WINDOW", self._on_closing)

    # ═══════════════════════════════════════════
    #  渐变背景
    # ═══════════════════════════════════════════

    def _create_gradient_background(self):
        self._bg_canvas = tk.Canvas(self, highlightthickness=0, bd=0)
        self._bg_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._bg_canvas.bind("<Configure>", self._draw_gradient)

    def _draw_gradient(self, event=None):
        w = max(self._bg_canvas.winfo_width(), 2)
        h = max(self._bg_canvas.winfo_height(), 2)
        self._bg_canvas.delete("gradient")

        r1, g1, b1 = 0x3D, 0x1F, 0x21   # 深勃艮第红
        r2, g2, b2 = 0x36, 0x36, 0x36   # 深灰

        # 4px 色条，兼顾平滑度和性能
        step = 4
        for y in range(0, h, step):
            ratio = y / max(h - 1, 1)
            r = int(r1 + (r2 - r1) * ratio)
            g = int(g1 + (g2 - g1) * ratio)
            b = int(b1 + (b2 - b1) * ratio)
            self._bg_canvas.create_rectangle(
                0, y, w, y + step,
                fill=f"#{r:02x}{g:02x}{b:02x}",
                outline="", tags="gradient"
            )

    # ═══════════════════════════════════════════
    #  UI 构建
    # ═══════════════════════════════════════════

    def _build_ui(self):
        # ── 顶部：图标 + 标题 ──
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.pack(pady=(28, 0))

        self.icon_label = ctk.CTkLabel(
            top_frame, text="🍅", font=(FONT_LABEL[0], 34),
            fg_color="transparent",
        )
        self.icon_label.pack()

        self.title_label = ctk.CTkLabel(
            top_frame, text="番茄时钟", font=FONT_LABEL,
            text_color=COLOR_TEXT_LIGHT, fg_color="transparent",
        )
        self.title_label.pack(pady=(4, 0))

        # ── 状态胶囊 ──
        self.status_badge = ctk.CTkFrame(
            self, fg_color=COLOR_PRIMARY_LIGHT, corner_radius=14,
        )
        self.status_badge.pack(pady=(14, 10))

        self.status_dot = ctk.CTkLabel(
            self.status_badge, text="●", font=(FONT_FAMILY, 10),
            text_color=COLOR_PRIMARY, fg_color="transparent",
        )
        self.status_dot.pack(side="left", padx=(14, 2))

        self.status_label = ctk.CTkLabel(
            self.status_badge, text="就绪",
            font=(FONT_FAMILY, 13),
            text_color=COLOR_PRIMARY, fg_color="transparent",
        )
        self.status_label.pack(side="left", padx=(0, 14))

        # ── 计时器卡片 ──
        self._build_timer_card()

        # ── 番茄计数行 ──
        self._build_pomodoro_dots()

        # ── 控制按钮 ──
        self._build_control_buttons()

        # ── 底部工具栏 ──
        self._build_toolbar()

    def _build_timer_card(self):
        """创建带阴影的计时器卡片（含圆形进度环）"""

        # 阴影容器
        self._card_shadow = ctk.CTkFrame(
            self, fg_color=COLOR_SHADOW, corner_radius=24,
        )
        self._card_shadow.pack(pady=(18, 0), padx=38, fill="x")

        # 白色卡片主体
        self.card = ctk.CTkFrame(
            self._card_shadow, fg_color=COLOR_CARD, corner_radius=22,
        )
        self.card.pack(padx=3, pady=(0, 4), fill="x")

        # 卡片内边距容器
        card_inner = ctk.CTkFrame(self.card, fg_color="transparent")
        card_inner.pack(padx=20, pady=(20, 16), fill="both", expand=True)

        # 圆形进度环 Canvas
        ring_size = 240
        self._ring_canvas = tk.Canvas(
            card_inner, width=ring_size, height=ring_size,
            highlightthickness=0, bd=0, bg=COLOR_CARD,
        )
        self._ring_canvas.pack()
        self._ring_canvas.bind("<Configure>", lambda e: self._draw_ring())

        # 进度条
        bar_frame = ctk.CTkFrame(card_inner, fg_color="transparent")
        bar_frame.pack(pady=(8, 0), fill="x")

        self.progress_bar = ctk.CTkProgressBar(
            bar_frame, height=6, corner_radius=3,
            progress_color=COLOR_PRIMARY,
            fg_color="#C5BDB0",
        )
        self.progress_bar.pack(side="left", padx=(4, 0), fill="x", expand=True)
        self.progress_bar.set(0)

        self.progress_pct = ctk.CTkLabel(
            bar_frame, text="0%", font=FONT_SMALL,
            text_color=COLOR_TEXT_MUTED, fg_color="transparent",
            width=36,
        )
        self.progress_pct.pack(side="right", padx=(6, 4))

    def _build_pomodoro_dots(self):
        """今日番茄进度点"""
        dot_frame = ctk.CTkFrame(self, fg_color="transparent")
        dot_frame.pack(pady=(16, 6))

        today = self._stats.get_today_stats()
        count = today["pomodoros"]
        max_show = 8  # 最多显示 8 个

        self._dot_labels = []
        for i in range(max_show):
            filled = i < count
            dot = ctk.CTkLabel(
                dot_frame,
                text="🍅" if filled else "○",
                font=(FONT_FAMILY, 18),
                text_color=COLOR_PRIMARY if filled else "#A09898",
                fg_color="transparent",
            )
            dot.pack(side="left", padx=4)
            self._dot_labels.append(dot)

        self.pomodoro_count_label = ctk.CTkLabel(
            dot_frame, text=f"  {count} 个",
            font=FONT_SMALL, text_color=COLOR_TEXT_MUTED,
            fg_color="transparent",
        )
        self.pomodoro_count_label.pack(side="left", padx=(4, 0))

    def _build_control_buttons(self):
        """开始/暂停 + 重置按钮"""
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(pady=(16, 4))

        self.btn_primary = ctk.CTkButton(
            btn_frame, text="开 始", width=160, height=46,
            font=(FONT_FAMILY, 18, "bold"),
            corner_radius=23,
            fg_color=COLOR_PRIMARY, hover_color=COLOR_PRIMARY_DIM,
            text_color=COLOR_TEXT_LIGHT,
            command=self._on_primary_click,
        )
        self.btn_primary.pack(side="left", padx=8)

        self.btn_secondary = ctk.CTkButton(
            btn_frame, text="重 置", width=100, height=46,
            font=FONT_BUTTON, corner_radius=23,
            fg_color="transparent", border_width=2,
            border_color=COLOR_PRIMARY, text_color=COLOR_PRIMARY,
            hover_color=COLOR_PRIMARY_LIGHT,
            state="disabled", command=self._on_reset_click,
        )
        self.btn_secondary.pack(side="left", padx=8)

    def _build_toolbar(self):
        """底部设置 / 统计"""
        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.pack(pady=(20, 24))

        for text, cmd in [("设  置", self._open_settings),
                           ("统  计", self._open_stats)]:
            btn = ctk.CTkButton(
                toolbar, text=text, width=90, height=34,
                font=FONT_SMALL, corner_radius=17,
                fg_color="transparent", border_width=1,
                border_color="#B0A5A5", text_color=COLOR_TEXT_MUTED,
                hover_color=COLOR_PRIMARY_LIGHT,
                command=cmd,
            )
            btn.pack(side="left", padx=10)

    # ═══════════════════════════════════════════
    #  圆形进度环
    # ═══════════════════════════════════════════

    def _draw_ring(self):
        """在卡片 canvas 上绘制圆形进度环"""
        self._ring_canvas.delete("ring")
        self._ring_canvas.delete("timer_text")

        w = self._ring_canvas.winfo_width()
        h = self._ring_canvas.winfo_height()
        if w < 10 or h < 10:
            return

        cx, cy = w // 2, h // 2
        r = 92          # 外半径
        lw = 13         # 环宽

        # 背景环
        self._ring_canvas.create_arc(
            cx - r, cy - r, cx + r, cy + r,
            start=90, extent=-359.9,
            width=lw, outline="#C5BDB0",
            style="arc", tags="ring",
        )

        # 进度弧
        elapsed, total = self._timer.get_progress()
        if total > 0 and elapsed > 0:
            extent = -(elapsed / total) * 360
            session = self._timer.session_type
            color = COLOR_PRIMARY if session == SessionType.WORK else COLOR_BREAK
            self._ring_canvas.create_arc(
                cx - r, cy - r, cx + r, cy + r,
                start=90, extent=extent,
                width=lw, outline=color,
                style="arc", tags="ring",
                capstyle="round",
            )

        # 计时文字叠在环中央
        remaining = self._timer.remaining
        minutes = remaining // 60
        seconds = remaining % 60
        time_str = f"{minutes:02d}:{seconds:02d}"

        self._ring_canvas.create_text(
            cx, cy, text=time_str,
            font=(FONT_FAMILY, 56, "bold"),
            fill=COLOR_TEXT_DARK,
            tags="timer_text",
        )

    # ═══════════════════════════════════════════
    #  事件绑定
    # ═══════════════════════════════════════════

    def _bind_events(self):
        self._timer.on("tick", self._on_tick)
        self._timer.on("state_changed", self._on_state_changed)
        self._timer.on("session_complete", self._on_session_complete)
        self._timer.on("pomodoro_done", self._on_pomodoro_done)
        self._timer.on("session_end_data", self._on_session_end_data)

    # ═══════════════════════════════════════════
    #  计时循环
    # ═══════════════════════════════════════════

    def _start_timer_loop(self):
        self._schedule_next_tick()

    def _stop_timer_loop(self):
        if self._after_id is not None:
            self.after_cancel(self._after_id)
            self._after_id = None

    def _schedule_next_tick(self):
        if self._timer.state == TimerState.RUNNING:
            self._after_id = self.after(1000, self._do_tick)

    def _do_tick(self):
        if self._timer.tick():
            self._update_display()
            self._schedule_next_tick()
        else:
            self._after_id = None

    # ═══════════════════════════════════════════
    #  回调
    # ═══════════════════════════════════════════

    def _on_tick(self, remaining, session_type):
        self._update_display()

    def _on_state_changed(self, old, new):
        self._update_buttons()
        self._update_status()

        if new == TimerState.RUNNING:
            self._start_timer_loop()
        elif new == TimerState.PAUSED:
            self._stop_timer_loop()
        elif new == TimerState.IDLE:
            self._stop_timer_loop()
            self._update_display()

    def _on_session_complete(self, session_type):
        if session_type == SessionType.WORK:
            self._notifier.notify("时间到！", "专注时间结束，休息一下吧！")
            self._notifier.play_sound("work_done")
        else:
            self._notifier.notify("休息结束", "休息结束，准备好开始专注吧！")
            self._notifier.play_sound("break_done")

    def _on_session_end_data(self, session_type, duration_seconds):
        type_str = "work" if session_type == SessionType.WORK else "break"
        self._stats.add_session(type_str, duration_seconds)
        self._update_pomodoro_dots()

    def _on_pomodoro_done(self, total_count):
        pass

    # ═══════════════════════════════════════════
    #  按钮事件
    # ═══════════════════════════════════════════

    def _on_primary_click(self):
        state = self._timer.state
        if state == TimerState.IDLE:
            self._timer.start()
        elif state == TimerState.RUNNING:
            self._timer.pause()
        elif state == TimerState.PAUSED:
            self._timer.resume()

    def _on_reset_click(self):
        if self._timer.state == TimerState.IDLE:
            return
        if msgbox.askyesno("重置", "确定要重置当前会话吗？"):
            self._stop_timer_loop()
            self._timer.reset()
            self._update_display()
            self._update_buttons()
            self._update_status()

    # ═══════════════════════════════════════════
    #  界面更新
    # ═══════════════════════════════════════════

    def _update_display(self):
        self._draw_ring()

        elapsed, total = self._timer.get_progress()
        if total > 0:
            pct = int(elapsed / total * 100)
            self.progress_bar.set(elapsed / total)
            self.progress_pct.configure(text=f"{pct}%")

        session = self._timer.session_type
        if session == SessionType.WORK:
            self.progress_bar.configure(progress_color=COLOR_PRIMARY)
        else:
            self.progress_bar.configure(progress_color=COLOR_BREAK)

    def _update_buttons(self):
        state = self._timer.state
        if state == TimerState.IDLE:
            self.btn_primary.configure(text="开 始", state="normal")
            self.btn_secondary.configure(text="重 置", state="disabled")
        elif state == TimerState.RUNNING:
            self.btn_primary.configure(text="暂 停", state="normal")
            self.btn_secondary.configure(text="重 置", state="normal")
        elif state == TimerState.PAUSED:
            self.btn_primary.configure(text="继 续", state="normal")

    def _update_status(self):
        state = self._timer.state
        session = self._timer.session_type

        if state == TimerState.IDLE:
            self.status_label.configure(text="就绪")
            self.status_dot.configure(text_color=COLOR_TEXT_MUTED)
            self.status_badge.configure(fg_color="#514343")
            self.status_label.configure(text_color=COLOR_TEXT_MUTED)
        elif state == TimerState.PAUSED:
            text = "专注已暂停" if session == SessionType.WORK else "休息已暂停"
            self.status_label.configure(text=text)
            self.status_dot.configure(text_color=COLOR_PRIMARY_DIM)
            self.status_badge.configure(fg_color="#543D3D")
            self.status_label.configure(text_color=COLOR_PRIMARY_DIM)
        elif state == TimerState.RUNNING:
            if session == SessionType.WORK:
                self.status_label.configure(text="专注中")
                self.status_dot.configure(text_color=COLOR_PRIMARY)
                self.status_badge.configure(fg_color=COLOR_PRIMARY_LIGHT)
                self.status_label.configure(text_color=COLOR_PRIMARY)
            else:
                self.status_label.configure(text="休息中")
                self.status_dot.configure(text_color=COLOR_BREAK)
                self.status_badge.configure(fg_color="#543D38")
                self.status_label.configure(text_color=COLOR_BREAK)

    def _update_pomodoro_dots(self):
        today = self._stats.get_today_stats()
        count = today["pomodoros"]
        for i, dot in enumerate(self._dot_labels):
            if i < count:
                dot.configure(text="🍅", text_color=COLOR_PRIMARY)
            else:
                dot.configure(text="○", text_color="#A09898")
        self.pomodoro_count_label.configure(text=f"  {count} 个")

    # ═══════════════════════════════════════════
    #  设置 & 统计
    # ═══════════════════════════════════════════

    def _open_settings(self):
        SettingsDialog(self, settings=self._settings, on_save=self._on_settings_saved)

    def _on_settings_saved(self, new_settings):
        self._settings = new_settings
        self._timer.update_durations(
            new_settings["work_minutes"],
            new_settings["break_minutes"],
            new_settings["long_break_minutes"],
        )
        self._notifier.set_sound_enabled(new_settings["sound_enabled"])
        self._notifier.set_notification_enabled(new_settings["notification_enabled"])
        self._update_display()

    def _open_stats(self):
        StatsView(self, self._stats)

    # ═══════════════════════════════════════════
    #  关闭
    # ═══════════════════════════════════════════

    def _on_closing(self):
        if self._timer.state in (TimerState.RUNNING, TimerState.PAUSED):
            if not msgbox.askyesno("退出", "有会话正在进行中，确定退出吗？"):
                return
        self.destroy()
