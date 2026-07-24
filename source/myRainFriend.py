"""雨妹妹互动桌宠 — 入口文件"""

import os
import sys
import tkinter as tk

from pet.config import PetConfig
from pet.pet import MatchManPet
from build_config import APP_NAME


def _icon_path() -> str:
    """获取图标路径（兼容 PyInstaller 打包）"""
    try:
        base = sys._MEIPASS
    except AttributeError:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "icon.ico")


def main():
    root = tk.Tk()
    # 设置窗口图标
    try:
        ico = _icon_path()
        if os.path.exists(ico):
            root.iconbitmap(ico)
    except Exception:
        pass

    root.title(APP_NAME)

    config = PetConfig(
        window_width=220, window_height=320,
        walk_speed=3, basketball_bounce_height=80,
        image_path="Private photos/RS.png",
    )
    pet = MatchManPet(root, config)
    root.mainloop()


if __name__ == "__main__":
    main()
