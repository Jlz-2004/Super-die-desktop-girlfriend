"""跳高（篮球）动作 — 帧动画 + 弹跳"""

from pet.actions.base import Action


class BasketballAction(Action):
    def __init__( self, duration: int = 8000 ):
        super().__init__("basketball", duration)
        self._tick = 0
        self._origin_x = 0
        self._origin_y = 0

    def start(self, pet):
        self._tick = 0
        self._origin_x = pet.root.winfo_x()
        self._origin_y = pet.root.winfo_y()
        pet.use_frame_set("stand")

    def update(self, pet):
        self._tick += 1
        p = (self._tick % 20) / 20.0
        oy = int(pet.config.basketball_bounce_height * (1 - (2 * p - 1) ** 2))
        pet.root.geometry(f"+{self._origin_x}+{self._origin_y - oy}")
        pet.anim_next_frame()

    def stop(self, pet):
        pet.root.geometry(f"+{self._origin_x}+{self._origin_y}")
