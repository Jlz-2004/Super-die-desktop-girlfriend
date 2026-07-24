"""吃饭动作 — 使用 RS_eat 帧序列"""

from pet.actions.base import Action


class EatAction(Action):
    def __init__(self, duration: int = 8000):
        super().__init__("eating", duration)

    def start(self, pet):
        pet.use_frame_set("eat")
        pet._show_prompt("🍚 雨妹妹开始吃饭了！")

    def update(self, pet):
        pet.anim_next_frame()

    def stop(self, pet):
        pass
