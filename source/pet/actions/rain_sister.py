"""雨妹来访动作 — 弹出提示 + 待机动画"""

from pet.actions.base import Action


class RainSisterAction(Action):
    def __init__(self, duration: int = 6000):
        super().__init__("rain_sister", duration)

    def start(self, pet):
        pet._show_prompt("🌧️ 雨妹来看你了！")
        pet.use_frame_set("stand")

    def update(self, pet):
        pet.anim_next_frame()

    def stop(self, pet):
        pass
