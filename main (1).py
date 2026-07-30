"""
Simple Snake Game - Kivy
Controls: Arrow keys (keyboard) OR on-screen arrow buttons (touch/click)
Food spawns at random position with random color.

Run on desktop:
    pip install kivy
    python main.py

Build for Android:
    pip install buildozer
    buildozer init          (skip if buildozer.spec already provided)
    buildozer -v android debug
"""

import random
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.graphics import Color, Rectangle
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.properties import NumericProperty, ListProperty, BooleanProperty

GRID_SIZE = 20          # size of one cell in pixels
MOVE_INTERVAL = 0.15    # seconds between snake moves (speed)


class GameArea(Widget):
    score = NumericProperty(0)
    game_over = BooleanProperty(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.direction = (1, 0)      # moving right initially
        self.next_direction = (1, 0)
        self.snake = []
        self.food_pos = (0, 0)
        self.food_color = (1, 0, 0)
        self.cols = 1
        self.rows = 1
        self.bind(size=self.on_size_change, pos=self.on_size_change)
        Clock.schedule_once(lambda dt: self.start_game(), 0.2)

    def on_size_change(self, *args):
        self.cols = max(1, int(self.width // GRID_SIZE))
        self.rows = max(1, int(self.height // GRID_SIZE))

    def start_game(self):
        self.on_size_change()
        cx, cy = self.cols // 2, self.rows // 2
        self.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.score = 0
        self.game_over = False
        self.spawn_food()
        Clock.unschedule(self.update)
        Clock.schedule_interval(self.update, MOVE_INTERVAL)
        self.draw()

    def spawn_food(self):
        while True:
            pos = (random.randint(0, self.cols - 1), random.randint(0, self.rows - 1))
            if pos not in self.snake:
                self.food_pos = pos
                break
        # random bright color for the food
        self.food_color = (random.uniform(0.3, 1), random.uniform(0.3, 1), random.uniform(0.3, 1))

    def set_direction(self, dx, dy):
        # prevent reversing directly into itself
        cur_dx, cur_dy = self.direction
        if (dx, dy) == (-cur_dx, -cur_dy):
            return
        self.next_direction = (dx, dy)

    def update(self, dt):
        if self.game_over:
            return

        self.direction = self.next_direction
        dx, dy = self.direction
        head_x, head_y = self.snake[0]
        new_head = (head_x + dx, head_y + dy)

        # wall collision
        if not (0 <= new_head[0] < self.cols) or not (0 <= new_head[1] < self.rows):
            self.end_game()
            return

        # self collision
        if new_head in self.snake:
            self.end_game()
            return

        self.snake.insert(0, new_head)

        if new_head == self.food_pos:
            self.score += 1
            self.spawn_food()
        else:
            self.snake.pop()

        self.draw()

    def end_game(self):
        self.game_over = True
        Clock.unschedule(self.update)
        self.draw()

    def draw(self):
        self.canvas.clear()
        with self.canvas:
            # background
            Color(0.08, 0.08, 0.1, 1)
            Rectangle(pos=self.pos, size=self.size)

            # snake body
            for i, (x, y) in enumerate(self.snake):
                if i == 0:
                    Color(0.2, 0.9, 0.3, 1)  # head - bright green
                else:
                    Color(0.15, 0.65, 0.2, 1)  # body - darker green
                Rectangle(
                    pos=(self.x + x * GRID_SIZE, self.y + y * GRID_SIZE),
                    size=(GRID_SIZE - 2, GRID_SIZE - 2),
                )

            # food (random color)
            fx, fy = self.food_pos
            Color(*self.food_color, 1)
            Rectangle(
                pos=(self.x + fx * GRID_SIZE, self.y + fy * GRID_SIZE),
                size=(GRID_SIZE - 2, GRID_SIZE - 2),
            )


class RootLayout(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.game = GameArea(
            size_hint=(1, 0.85),
            pos_hint={"x": 0, "top": 1},
        )
        self.add_widget(self.game)

        # score label
        self.score_label = Label(
            text="Score: 0",
            size_hint=(1, 0.06),
            pos_hint={"x": 0, "top": 1},
            font_size="20sp",
            color=(1, 1, 1, 1),
        )
        self.add_widget(self.score_label)
        self.game.bind(score=lambda inst, val: setattr(self.score_label, "text", f"Score: {val}"))

        # game over label
        self.over_label = Label(
            text="",
            size_hint=(1, 0.1),
            pos_hint={"x": 0, "y": 0.15},
            font_size="24sp",
            bold=True,
            color=(1, 0.3, 0.3, 1),
        )
        self.add_widget(self.over_label)
        self.game.bind(game_over=self.on_game_over)

        # --- On-screen arrow controls (touch / click) ---
        btn_opts = dict(size_hint=(0.14, 0.07), font_size="22sp")

        self.btn_up = Button(text="▲", pos_hint={"center_x": 0.5, "y": 0.08}, **btn_opts)
        self.btn_down = Button(text="▼", pos_hint={"center_x": 0.5, "y": 0.0}, **btn_opts)
        self.btn_left = Button(text="◀", pos_hint={"center_x": 0.38, "y": 0.04}, **btn_opts)
        self.btn_right = Button(text="▶", pos_hint={"center_x": 0.62, "y": 0.04}, **btn_opts)
        self.btn_restart = Button(
            text="Restart",
            size_hint=(0.25, 0.06),
            pos_hint={"center_x": 0.5, "y": 0.15},
        )

        self.btn_up.bind(on_press=lambda i: self.game.set_direction(0, 1))
        self.btn_down.bind(on_press=lambda i: self.game.set_direction(0, -1))
        self.btn_left.bind(on_press=lambda i: self.game.set_direction(-1, 0))
        self.btn_right.bind(on_press=lambda i: self.game.set_direction(1, 0))
        self.btn_restart.bind(on_press=lambda i: self.restart())

        for b in (self.btn_up, self.btn_down, self.btn_left, self.btn_right, self.btn_restart):
            self.add_widget(b)

        # --- Keyboard controls ---
        self._keyboard = Window.request_keyboard(self._keyboard_closed, self)
        self._keyboard.bind(on_key_down=self._on_key_down)

    def restart(self):
        self.over_label.text = ""
        self.game.start_game()

    def on_game_over(self, instance, value):
        if value:
            self.over_label.text = "GAME OVER - tap Restart"

    def _keyboard_closed(self):
        self._keyboard.unbind(on_key_down=self._on_key_down)
        self._keyboard = None

    def _on_key_down(self, keyboard, keycode, text, modifiers):
        key = keycode[1]
        if key == "up":
            self.game.set_direction(0, 1)
        elif key == "down":
            self.game.set_direction(0, -1)
        elif key == "left":
            self.game.set_direction(-1, 0)
        elif key == "right":
            self.game.set_direction(1, 0)
        elif key == "spacebar" and self.game.game_over:
            self.restart()
        return True


class SnakeApp(App):
    def build(self):
        Window.clearcolor = (0.05, 0.05, 0.07, 1)
        return RootLayout()


if __name__ == "__main__":
    SnakeApp().run()
