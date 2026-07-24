"""配置数据类与状态枚举"""

from dataclasses import dataclass
from enum import Enum
from typing import Optional, Tuple


@dataclass
class PetConfig:
    window_width: int = 220
    window_height: int = 320
    transparent_color: str = "#010101"
    topmost: bool = True
    walk_speed: int = 3
    walk_interval: int = 40
    edge_margin: int = 10
    dance_interval: int = 40
    basketball_interval: int = 60
    basketball_bounce_height: int = 80
    default_x: Optional[int] = None
    default_y: Optional[int] = None
    image_path: str = "Private photos/RS.png"
    image_size: Tuple[int, int] = (220, 320)
    exit_shrink_steps: int = 10
    exit_shrink_interval: int = 30
    exit_explode_scale: int = 8
    exit_fade_delay: int = 200
    frame_dir: str = "Private photos"
    anim_interval: int = 180  # 帧动画切换间隔(ms)


class PetState(Enum):
    IDLE = "idle"
    WALKING = "walking"
    DANCING = "dancing"
    BASKETBALL = "basketball"
    SLEEPING = "sleeping"
    WAVING = "waving"
    STAND = "stand"
    RAIN_SISTER = "rain_sister"
