"""睡觉动作 — 图片旋转 + 半透明 + Zzz"""

import tkinter as tk
from PIL import Image, ImageTk

from pet.actions.base import Action


class SleepAction(Action):
    def __init__(self, duration: int = 5000):
        super().__init__("sleeping", duration)

    def start(self, pet):
        # 用第一帧 stand 图片旋转90°作为躺倒效果
        rotated = pet._get_rotated_stand()
        rw, rh = rotated.size
        x, y = pet.root.winfo_x(), pet.root.winfo_y()
        pet.root.geometry(f"{rw}x{rh}+{x}+{y}")
        pet.canvas.config(width=rw, height=rh)
        sp = ImageTk.PhotoImage(rotated)
        pet.canvas.delete("all")
        pet.canvas.create_image(0, 0, anchor="nw", image=sp)
        pet.current_image = sp

        pet.root.attributes("-alpha", 0.3)

        self._sleep_label = tk.Label(
            pet.canvas, text="💤 Zzz...", font=("微软雅黑", 18, "bold"),
            fg="#9370DB", bg=pet.config.transparent_color
        )
        self._sleep_label.place(x=60, y=10)

    def update(self, pet):
        pass  # 不需要帧切换

    def stop(self, pet):
        pet.root.attributes("-alpha", 1.0)
        if hasattr(self, "_sleep_label"):
            self._sleep_label.destroy()
        x, y = pet.root.winfo_x(), pet.root.winfo_y()
        cw, ch = pet.config.window_width, pet.config.window_height
        pet.root.geometry(f"{cw}x{ch}+{x}+{y}")
        pet.canvas.config(width=cw, height=ch)
        pet.canvas.delete("all")
        pet.canvas.create_image(0, 0, anchor="nw", image=pet.photo)
        pet.current_image = pet.photo
        pet.root.after(200, lambda: pet._show_prompt("💢 雨妹妹苏醒了！！！"))
