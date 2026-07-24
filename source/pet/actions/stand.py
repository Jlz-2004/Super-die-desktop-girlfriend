"""站立待机动作 — 使用 RS_stand 帧序列"""

from typing import Optional

from pet.actions.base import Action


class StandAction(Action):
    def __init__(self, duration: Optional[int] = None):
        super().__init__("standing", duration)

    def start(self, pet):
        pet.use_frame_set("stand")

    def update(self, pet):
        pet.anim_next_frame()
