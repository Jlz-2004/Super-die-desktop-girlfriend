"""动作基类"""

from typing import Optional


class Action:
    """所有动作的基类"""

    def __init__(self, name: str, duration: Optional[int] = None):
        self.name = name
        self.duration = duration

    def start(self, pet: "MatchManPet"):
        pass

    def update(self, pet: "MatchManPet"):
        pass

    def stop(self, pet: "MatchManPet"):
        pass
