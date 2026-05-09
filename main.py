import datetime as dt
import json
import os
import subprocess
from pathlib import Path

from kivy.app import App
from kivy.clock import Clock
from kivy.core.audio import SoundLoader
from kivy.graphics import Color, Ellipse, Line, Triangle
from kivy.core.window import Window
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.widget import Widget

try:
    import winsound
except ImportError:
    winsound = None

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "schedule.json"
SOUND_PATH = BASE_DIR / "assets" / "water.wav"
DEFAULT_TIMES = ["07:00", "10:00", "11:45", "13:00", "14:50", "16:10", "17:45", "19:00", "20:30"]


def load_config() -> tuple[list[str], int]:
    if not CONFIG_PATH.exists():
        return DEFAULT_TIMES, 30

    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    times = data.get("times", [])
    duration = int(data.get("duration_seconds", 30))

    valid_times = []
    for t in times:
        try:
            dt.datetime.strptime(t, "%H:%M")
            valid_times.append(t)
        except ValueError:
            pass

    if not valid_times:
        valid_times = DEFAULT_TIMES

    return valid_times, max(5, duration)


class PeeTimeApp(App):
    def __init__(self, times: list[str], duration_seconds: int, **kwargs) -> None:
        super().__init__(**kwargs)
        self.times = set(times)
        self.duration_seconds = duration_seconds
        self.last_triggered: str | None = None
        self.alert_visible = False
        self.sound = None
        self.mac_sound_process = None
        self.default_bg = [0.1, 0.1, 0.1, 1]
        self.test_mode = os.getenv("PEE_TIME_TEST_NOW", "0") == "1"

    def build(self):
        self.title = "Pee Time"
        self.root_layout = FloatLayout()
        self.drop = SmilingDropWidget(size_hint=(None, None))
        self.label = Label(
            text="Pee Time\nHora de ir ao banheiro",
            font_size="44sp",
            bold=True,
            halign="center",
            valign="middle",
            color=[0, 0, 0, 1],
            size_hint=(1, None),
            height=180,
            pos_hint={"center_x": 0.5, "y": 0.06},
        )
        self.label.bind(size=self._update_text_wrap)
        self.root_layout.bind(size=self._reposition_drop)
        self.root_layout.add_widget(self.drop)
        self.root_layout.add_widget(self.label)
        Window.clearcolor = self.default_bg

        try:
            Window.fullscreen = "auto"
        except Exception:
            pass

        self._set_alert_ui(False)
        Clock.schedule_interval(self._check_schedule, 1)
        if self.test_mode:
            Clock.schedule_once(lambda _dt: self._show_alert(), 0.5)
        return self.root_layout

    def _update_text_wrap(self, *_args):
        self.label.text_size = self.label.size

    def _reposition_drop(self, *_args):
        side = min(Window.width, Window.height) * 0.42
        self.drop.size = (side, side)
        self.drop.pos = ((Window.width - side) / 2, (Window.height - side) / 2 + 40)

    def _set_alert_ui(self, is_alert: bool):
        if is_alert:
            Window.clearcolor = [1, 1, 0, 1]
            self.label.opacity = 1
            self.drop.opacity = 1
        else:
            Window.clearcolor = self.default_bg
            self.label.opacity = 0
            self.drop.opacity = 0

    def _check_schedule(self, _dt):
        now = dt.datetime.now().strftime("%H:%M")
        if now in self.times and self.last_triggered != now:
            self.last_triggered = now
            self._show_alert()
        elif now not in self.times:
            self.last_triggered = None

    def _show_alert(self):
        if self.alert_visible:
            return

        self.alert_visible = True
        self._set_alert_ui(True)
        self._play_sound()
        Clock.schedule_once(lambda _dt: self._close_alert(), self.duration_seconds)

    def _close_alert(self):
        self.alert_visible = False
        self._stop_sound()
        self._set_alert_ui(False)

    def _play_sound(self):
        if SOUND_PATH.exists():
            self.sound = SoundLoader.load(str(SOUND_PATH))
            if self.sound:
                self.sound.play()
                return

        if os.uname().sysname == "Darwin":
            try:
                self.mac_sound_process = subprocess.Popen(
                    ["afplay", "/System/Library/Sounds/Ping.aiff"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                return
            except Exception:
                pass

        if winsound is not None:
            winsound.Beep(880, 500)

    def _stop_sound(self):
        if self.sound:
            self.sound.stop()
            self.sound = None
        if self.mac_sound_process and self.mac_sound_process.poll() is None:
            self.mac_sound_process.terminate()
        self.mac_sound_process = None


def main() -> None:
    times, duration = load_config()
    PeeTimeApp(times=times, duration_seconds=duration).run()


class SmilingDropWidget(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bind(pos=self._redraw, size=self._redraw)

    def _redraw(self, *_args):
        x, y = self.pos
        w, h = self.size
        if w <= 0 or h <= 0:
            return

        self.canvas.clear()
        with self.canvas:
            # Gota: triângulo superior + elipse inferior.
            Color(0.12, 0.58, 0.95, 1)
            Triangle(points=[x + w * 0.5, y + h, x + w * 0.18, y + h * 0.56, x + w * 0.82, y + h * 0.56])
            Ellipse(pos=(x + w * 0.12, y), size=(w * 0.76, h * 0.72))

            # Olhos.
            Color(0, 0, 0, 1)
            eye_r = w * 0.035
            Ellipse(pos=(x + w * 0.34 - eye_r, y + h * 0.40 - eye_r), size=(eye_r * 2, eye_r * 2))
            Ellipse(pos=(x + w * 0.66 - eye_r, y + h * 0.40 - eye_r), size=(eye_r * 2, eye_r * 2))

            # Sorriso.
            Line(
                bezier=[
                    x + w * 0.30,
                    y + h * 0.27,
                    x + w * 0.40,
                    y + h * 0.16,
                    x + w * 0.60,
                    y + h * 0.16,
                    x + w * 0.70,
                    y + h * 0.27,
                ],
                width=max(2, w * 0.012),
                cap="round",
            )


if __name__ == "__main__":
    main()
