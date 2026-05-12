"""JSON 文件读写、会话记录存储、统计查询"""

import json
import os
from datetime import datetime, date, timedelta
from config import DATA_DIR, STATS_FILE


class StatsManager:
    def __init__(self, stats_file=STATS_FILE):
        self.stats_file = stats_file
        os.makedirs(DATA_DIR, exist_ok=True)
        self._ensure_file()

    def _ensure_file(self):
        if not os.path.exists(self.stats_file):
            self._write({"sessions": []})

    def _read(self):
        try:
            with open(self.stats_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {"sessions": []}

    def _write(self, data):
        with open(self.stats_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def add_session(self, session_type, duration_seconds, completed=True):
        """添加一条会话记录"""
        now = datetime.now()
        end_time = now
        start_time = end_time - timedelta(seconds=duration_seconds)

        record = {
            "date": now.strftime("%Y-%m-%d"),
            "start_time": start_time.strftime("%H:%M:%S"),
            "end_time": end_time.strftime("%H:%M:%S"),
            "type": session_type,
            "duration_minutes": round(duration_seconds / 60, 1),
            "completed": completed,
        }

        data = self._read()
        data["sessions"].append(record)
        self._write(data)

    def get_today_stats(self):
        """返回今日统计 {'pomodoros': N, 'work_minutes': M, 'break_minutes': B}"""
        today = date.today().isoformat()
        sessions = [s for s in self._read()["sessions"] if s["date"] == today]

        pomodoros = sum(1 for s in sessions if s["type"] == "work" and s["completed"])
        work_minutes = sum(s["duration_minutes"] for s in sessions if s["type"] == "work")
        break_minutes = sum(s["duration_minutes"] for s in sessions if s["type"] == "break")

        return {"pomodoros": pomodoros, "work_minutes": round(work_minutes), "break_minutes": round(break_minutes)}

    def get_week_stats(self):
        """返回最近 7 天每天的番茄数"""
        result = []
        today = date.today()
        sessions = self._read()["sessions"]

        for i in range(6, -1, -1):
            d = today - timedelta(days=i)
            day_str = d.isoformat()
            day_sessions = [s for s in sessions if s["date"] == day_str]
            count = sum(1 for s in day_sessions if s["type"] == "work" and s["completed"])
            result.append({"date": day_str, "pomodoros": count})

        return result

    def get_all_time_stats(self):
        """返回总统计"""
        sessions = self._read()["sessions"]
        total_pomodoros = sum(1 for s in sessions if s["type"] == "work" and s["completed"])
        total_minutes = sum(s["duration_minutes"] for s in sessions if s["type"] == "work")
        days_used = len(set(s["date"] for s in sessions))

        return {
            "total_pomodoros": total_pomodoros,
            "total_hours": round(total_minutes / 60, 1),
            "days_used": days_used,
        }

    def get_recent_sessions(self, limit=20):
        """返回最近 N 条记录"""
        sessions = self._read()["sessions"]
        return sessions[-limit:][::-1]  # 最新的在前
