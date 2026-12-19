import random
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label

Window.clearcolor = (0.06, 0.06, 0.06, 1)


class ShadowBunkerGame(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.score = 0
        self.best = 0
        self.game_over = False
        self.player_x = 0.5
        self.hazards = []

        self.hud = Label(
            text="SHADOW BUNKER  |  SCORE: 0  |  BEST: 0",
            size_hint=(1, None),
            height=48,
            pos_hint={"top": 1},
            font_size="18sp",
            color=(1, 1, 1, 1),
        )
        self.add_widget(self.hud)

        self.msg = Label(
            text="",
            size_hint=(1, None),
            height=80,
            pos_hint={"center_y": 0.5},
            font_size="22sp",
            color=(1, 1, 1, 1),
        )
        self.add_widget(self.msg)

        with self.canvas:
            Color(1, 1, 1, 1)
            self.player_rect = Rectangle(pos=(0, 30), size=(70, 26))

        self.bind(size=self._sync_player, pos=self._sync_player)
        self.spawn_timer = Clock.schedule_interval(self.spawn_hazard, 0.85)
        self.loop_timer = Clock.schedule_interval(self.update, 1 / 60)

    def _sync_player(self, *_args):
        w = max(56, self.width * 0.16)
        h = max(22, self.height * 0.035)
        x = self.player_x * (self.width - w)
        self.player_rect.size = (w, h)
        self.player_rect.pos = (x, max(24, self.height * 0.05))

    def on_touch_move(self, touch):
        if self.game_over:
            return super().on_touch_move(touch)
        self.player_x = max(0.0, min(1.0, touch.x / max(1, self.width)))
        self._sync_player()
        return True

    def on_touch_down(self, touch):
        if self.game_over:
            self.reset_game()
            return True
        self.player_x = max(0.0, min(1.0, touch.x / max(1, self.width)))
        self._sync_player()
        return True

    def spawn_hazard(self, _dt):
        if self.game_over or self.width <= 0 or self.height <= 0:
            return
        size = max(28, self.width * 0.08)
        x = random.uniform(0, max(1, self.width - size))
        y = self.height - 60
        speed = random.uniform(220, 410) + min(260, self.score * 6)

        with self.canvas:
            Color(0.82, 0.82, 0.82, 1)
            rect = Rectangle(pos=(x, y), size=(size, size))

        self.hazards.append({"rect": rect, "x": x, "y": y, "size": size, "speed": speed})

    def update(self, dt):
        if self.game_over:
            return

        px, py = self.player_rect.pos
        pw, ph = self.player_rect.size
        remaining = []

        for h in self.hazards:
            h["y"] -= h["speed"] * dt
            h["rect"].pos = (h["x"], h["y"])

            overlap = (
                h["x"] < px + pw
                and h["x"] + h["size"] > px
                and h["y"] < py + ph
                and h["y"] + h["size"] > py
            )
            if overlap:
                self.game_over = True
                self.best = max(self.best, self.score)
                self.msg.text = "GAME OVER\nTap to restart"
                break

            if h["y"] + h["size"] < 0:
                self.canvas.remove(h["rect"])
                self.score += 1
                self.best = max(self.best, self.score)
            else:
                remaining.append(h)

        if not self.game_over:
            self.hazards = remaining
        self.hud.text = f"SHADOW BUNKER  |  SCORE: {self.score}  |  BEST: {self.best}"

    def reset_game(self):
        for h in self.hazards:
            self.canvas.remove(h["rect"])
        self.hazards.clear()
        self.score = 0
        self.game_over = False
        self.player_x = 0.5
        self.msg.text = ""
        self._sync_player()


class ShadowBunkerApp(App):
    def build(self):
        return ShadowBunkerGame()


if __name__ == "__main__":
    ShadowBunkerApp().run()
    
