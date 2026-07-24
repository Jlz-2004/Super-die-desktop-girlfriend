"""挥手打招呼动作 — 使用 RS_hi 帧 + 问候弹窗"""

import random

from pet.actions.base import Action


class WaveAction(Action):
    def __init__(self, duration: int = 4000):
        super().__init__("waving", duration)
        self._origin_x = 0
        self._origin_y = 0

    def start(self, pet):
        self._origin_x = pet.root.winfo_x()
        self._origin_y = pet.root.winfo_y()
        pet.use_frame_set("hi")
        messages = [
            "Hi~ 雨妹妹在此！👋",
            "蒯！今天过得怎么样？😊",
            "雨妹妹向你打招呼！🌸",
            "上你麻痹的班cnmd",
            "带派不老铁！🌸",
        ]
        pet._show_prompt(random.choice(messages))

    def update(self, pet):
        pet.anim_next_frame()

    def stop(self, pet):
        pet.root.geometry(f"+{self._origin_x}+{self._origin_y}")
