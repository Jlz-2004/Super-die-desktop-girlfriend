"""跳舞动作 — 使用 RS_hi 帧 + 窗口晃动"""

import random

from pet.actions.base import Action


class DanceAction(Action):
    def __init__(self, shake_range: int = 15):
        super().__init__("dancing", duration=None)
        self.shake_range = shake_range

    def start(self, pet):
        self._origin_x = pet.root.winfo_x()
        self._origin_y = pet.root.winfo_y()
        pet.use_frame_set("hi")

    def update(self, pet):
        ox = random.randint(-self.shake_range, self.shake_range)
        oy = random.randint(-self.shake_range, self.shake_range)
        pet.root.geometry(f"+{self._origin_x + ox}+{self._origin_y + oy}")
        pet.anim_next_frame()
