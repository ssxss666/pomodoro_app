"""核心倒计时逻辑 + 状态机 + 回调机制（零 GUI 依赖）"""

from config import TimerState, SessionType


class TimerEngine:
    def __init__(self, work_min=25, break_min=5, long_break_min=15, long_break_interval=4):
        self.work_seconds = work_min * 60
        self.break_seconds = break_min * 60
        self.long_break_seconds = long_break_min * 60
        self.long_break_interval = long_break_interval

        self.state = TimerState.IDLE
        self.session_type = SessionType.WORK
        self.remaining = self.work_seconds
        self.pomodoro_count = 0  # 已完成的工作番茄数（用于判断长休息）
        self.total_pomodoros_today = 0

        self._callbacks = {}

    # ── 公共控制方法 ──

    def start(self):
        """从 IDLE 启动工作计时"""
        if self.state != TimerState.IDLE:
            return
        self.session_type = SessionType.WORK
        self.remaining = self.work_seconds
        self._set_state(TimerState.RUNNING)

    def pause(self):
        """暂停当前计时"""
        if self.state != TimerState.RUNNING:
            return
        self._set_state(TimerState.PAUSED)

    def resume(self):
        """恢复暂停的计时"""
        if self.state != TimerState.PAUSED:
            return
        self._set_state(TimerState.RUNNING)

    def reset(self):
        """回到 IDLE，保留已完成统计"""
        old = self.state
        self.state = TimerState.IDLE
        self.session_type = SessionType.WORK
        self.remaining = self.work_seconds
        self._emit("state_changed", old, TimerState.IDLE)

    def skip(self):
        """跳过当前阶段，提前进入下一阶段"""
        if self.state not in (TimerState.RUNNING, TimerState.PAUSED):
            return
        self.remaining = 0
        self._complete_current_session()

    # ── 计时驱动（由 UI 层调用）──

    def tick(self):
        """每秒调用一次。返回 False 表示计时已停止。"""
        if self.state != TimerState.RUNNING:
            return False
        self.remaining -= 1
        self._emit("tick", self.remaining, self.session_type)
        if self.remaining <= 0:
            self._complete_current_session()
            return False
        return True

    # ── 内部方法 ──

    def _complete_current_session(self):
        """当前阶段结束，写入统计，切换到下一阶段"""
        session_just_completed = self.session_type
        self._emit("session_complete", session_just_completed)
        self._emit("session_end_data", session_just_completed, self._get_total_seconds())

        if session_just_completed == SessionType.WORK:
            self.pomodoro_count += 1
            self.total_pomodoros_today += 1
            self._emit("pomodoro_done", self.total_pomodoros_today)
            self._transition_to_break()
        else:
            self._transition_to_work()

    def _transition_to_break(self):
        is_long_break = (
            self.long_break_interval > 0 and
            self.pomodoro_count % self.long_break_interval == 0
        )
        self.session_type = SessionType.BREAK
        self.remaining = self.long_break_seconds if is_long_break else self.break_seconds
        old = self.state
        self.state = TimerState.RUNNING  # BREAK 复用 RUNNING 状态
        self._emit("state_changed", old, TimerState.RUNNING)
        self._emit("break_started", is_long_break)

    def _transition_to_work(self):
        self.session_type = SessionType.WORK
        self.remaining = self.work_seconds
        old = self.state
        self.state = TimerState.RUNNING
        self._emit("state_changed", old, TimerState.RUNNING)

    def _set_state(self, new_state):
        old = self.state
        self.state = new_state
        self._emit("state_changed", old, new_state)

    def _get_total_seconds(self):
        """返回当前 session 的总时长（秒）"""
        if self.session_type == SessionType.WORK:
            return self.work_seconds
        return self.break_seconds

    # ── 回调系统 ──

    def on(self, event, callback):
        """注册事件回调"""
        if event not in self._callbacks:
            self._callbacks[event] = []
        self._callbacks[event].append(callback)

    def _emit(self, event, *args):
        """触发事件回调"""
        for cb in self._callbacks.get(event, []):
            cb(*args)

    # ── 设置更新 ──

    def update_durations(self, work_min, break_min, long_break_min):
        self.work_seconds = work_min * 60
        self.break_seconds = break_min * 60
        self.long_break_seconds = long_break_min * 60
        # 如果当前空闲，同步更新 remaining
        if self.state == TimerState.IDLE:
            self.remaining = self.work_seconds

    def get_progress(self):
        """返回 (elapsed, total) 用于进度条"""
        total = self.work_seconds if self.session_type == SessionType.WORK else self.break_seconds
        return total - self.remaining, total
