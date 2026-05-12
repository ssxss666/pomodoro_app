"""系统通知 + 声音提醒"""

import winsound
import sys
import os


def _notify_plyer(title, message):
    """使用 plyer 发送系统通知，失败时静默"""
    try:
        from plyer import notification
        notification.notify(
            title=title,
            message=message,
            app_name="番茄时钟",
            timeout=8,
        )
    except Exception:
        # plyer 在某些环境可能失败，尝试使用 win10toast
        try:
            from win10toast import ToastNotifier
            toaster = ToastNotifier()
            toaster.show_toast(title, message, duration=8, threaded=True)
        except Exception:
            pass


class NotificationManager:
    def __init__(self):
        self.sound_enabled = True
        self.notification_enabled = True

    def notify(self, title, message):
        if not self.notification_enabled:
            return
        _notify_plyer(title, message)

    def play_sound(self, sound_type="work_done"):
        if not self.sound_enabled:
            return
        try:
            if sound_type == "work_done":
                # 连续响两声，更明显的提醒
                winsound.MessageBeep(winsound.MB_ICONINFORMATION)
            elif sound_type == "break_done":
                winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
        except Exception:
            pass

    def set_sound_enabled(self, enabled):
        self.sound_enabled = enabled

    def set_notification_enabled(self, enabled):
        self.notification_enabled = enabled
