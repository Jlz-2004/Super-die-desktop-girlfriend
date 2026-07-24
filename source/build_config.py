"""雨妹妹互动桌宠 — 打包构建配置
供 PyInstaller 打包脚本和入口文件引用
"""

import os

# ===== 应用信息 =====
APP_NAME = "我亲爱的雨"
APP_NAME_EN = "myDearRainFriend"
VERSION = "0.0.9"
AUTHOR = "Jlz_2004"
DESCRIPTION = "你不知道你是我最亲爱的雨"

# ===== 路径 =====
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
ICON_PATH = os.path.join(ROOT_DIR, "icon.ico")

# ===== 资源目录 =====
DATA_DIRS = [
    ("Private photos", "Private photos"),  # (源路径, 打包后路径)
]

# ===== PyInstaller 打包参数 =====
PYINSTALLER_OPTIONS = {
    "name": APP_NAME_EN,
    "version": VERSION,
    "icon": ICON_PATH,
    "console": False,               # 不显示控制台窗口
    "noconfirm": True,
    "clean": True,
    "add_data": DATA_DIRS,
    "hidden_imports": [
        "PIL",
        "PIL._tkinter_finder",
    ],
    "collect_submodules": ["pet"],
}
