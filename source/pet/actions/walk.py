"""走路动作 — 使用 RS_run 帧序列"""

import random

from pet.actions.base import Action


class WalkAction(Action):
    def __init__(self, speed: int = 3):
        super().__init__("walking", duration=None)
        self.speed = speed
        self.direction = 1

    def start(self, pet):
        self.direction = random.choice([-1, 1])
        pet.use_frame_set("run")

    def update(self, pet):
        x = pet.root.winfo_x()
        y = pet.root.winfo_y()
        if x < pet.config.edge_margin:
            self.direction = 1
        elif x > pet.screen_w - pet.config.window_width - pet.config.edge_margin:
            self.direction = -1
        pet.root.geometry(f"+{x + self.direction * self.speed}+{y}")
        if random.random() < 0.02:
            self.direction *= -1
        pet.anim_next_frame()
