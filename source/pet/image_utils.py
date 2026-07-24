"""图片加载/处理工具 + 帧动画管理"""

import os
import sys
from typing import List, Optional, Tuple

from PIL import Image, ImageTk


def resource_path(relative_path: str) -> str:
    """获取打包后的资源路径（兼容 PyInstaller）"""
    try:
        base = sys._MEIPASS
    except AttributeError:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, relative_path)


def load_frame(path: str, target_size: Tuple[int, int]) -> ImageTk.PhotoImage:
    """加载单帧图片：转RGBA → 裁剪内容边界 → 等比缩放 → 居中合成"""
    img = Image.open(path)
    if img.mode != "RGBA":
        img = img.convert("RGBA")

    # 裁剪内容边界
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)

    # 等比缩放
    img.thumbnail(target_size, Image.LANCZOS)

    # 居中粘贴到透明画布
    canvas = Image.new("RGBA", target_size, (0, 0, 0, 0))
    x = (target_size[0] - img.width) // 2
    y = (target_size[1] - img.height) // 2
    canvas.paste(img, (x, y), img)
    return ImageTk.PhotoImage(canvas)


def load_frame_set(
    dir_path: str, filenames: List[str], target_size: Tuple[int, int]
) -> List[ImageTk.PhotoImage]:
    """批量加载一组动画帧"""
    frames = []
    for name in filenames:
        path = resource_path(os.path.join(dir_path, name))
        if os.path.exists(path):
            frames.append(load_frame(path, target_size))
        else:
            print(f"帧文件不存在: {path}")
    return frames


def draw_fallback_image(size: Tuple[int, int]) -> ImageTk.PhotoImage:
    """当图片全部加载失败时画一个简单小人"""
    from PIL import ImageDraw
    img = Image.new("RGBA", size, (255, 255, 255, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([80, 20, 140, 80], fill=(0, 0, 0, 255))
    d.line([110, 80, 110, 180], fill=(0, 0, 0, 255), width=4)
    d.line([70, 120, 150, 120], fill=(0, 0, 0, 255), width=4)
    d.line([110, 180, 80, 250], fill=(0, 0, 0, 255), width=4)
    d.line([110, 180, 140, 250], fill=(0, 0, 0, 255), width=4)
    return ImageTk.PhotoImage(img)


class FrameAnim:
    """管理一组动画帧的循环播放"""

    def __init__(self, frames: List[ImageTk.PhotoImage]):
        self.frames = frames
        self._idx = 0

    @property
    def current(self) -> Optional[ImageTk.PhotoImage]:
        if not self.frames:
            return None
        return self.frames[self._idx]

    def next(self) -> Optional[ImageTk.PhotoImage]:
        if not self.frames:
            return None
        self._idx = (self._idx + 1) % len(self.frames)
        return self.frames[self._idx]

    def reset(self):
        self._idx = 0

    @property
    def frame_count(self) -> int:
        return len(self.frames)
