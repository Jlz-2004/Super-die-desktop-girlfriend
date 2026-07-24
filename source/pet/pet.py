"""MatchManPet — 互动桌宠主类"""

import datetime
import os
import random
import tkinter as tk
from typing import Dict, Optional

from PIL import Image, ImageTk

from pet.config import PetConfig
from pet.image_utils import (
    FrameAnim,
    draw_fallback_image,
    load_frame,
    load_frame_set,
    resource_path,
)
from pet.actions import (
    WalkAction,
    StandAction,
    DanceAction,
    WaveAction,
    BasketballAction,
    SleepAction,
    RainSisterAction,
    EatAction,
)


class MatchManPet:
    def __init__(self, root: tk.Tk, config: Optional[PetConfig] = None):
        self.root = root
        self.config = config or PetConfig()
        self.current_action = None
        self._job: Optional[str] = None
        self.current_image: Optional[ImageTk.PhotoImage] = None
        self.screen_w = root.winfo_screenwidth()
        self.screen_h = root.winfo_screenheight()

        # 帧动画系统
        self.frame_sets: Dict[str, FrameAnim] = {}
        self._current_frames: Optional[FrameAnim] = None
        self._pil_frames: Dict[str, Image.Image] = {}

        self._setup_window()
        self._load_all_frames()
        self._setup_canvas()
        self._setup_drag()
        self._setup_menu()
        self._set_initial_position()
        self._start_idle()
        self._start_time_reporter()
        self._start_random_event()
        self.root.after(500, lambda: self._show_prompt("🚀 雨妹妹启动！！！"))

    # ---------- 窗口 ----------

    def _setup_window(self):
        self.root.overrideredirect(True)
        if self.config.topmost:
            self.root.attributes("-topmost", True)
        self.root.attributes("-transparentcolor", self.config.transparent_color)
        self.root.config(bg=self.config.transparent_color)
        self.root.geometry(f"{self.config.window_width}x{self.config.window_height}")

    # ---------- 图片加载 ----------

    def _load_pil_frame(self, path: str) -> Optional[Image.Image]:
        """加载并处理 PIL 原图（保留用于旋转等操作）"""
        full = resource_path(path)
        if not os.path.exists(full):
            return None

        img = Image.open(full)
        if img.mode != "RGBA":
            img = img.convert("RGBA")
        bbox = img.getbbox()
        if bbox:
            img = img.crop(bbox)
        img.thumbnail(self.config.image_size, Image.LANCZOS)
        return img

    def _load_all_frames(self):
        """加载所有帧动画集"""
        fd = self.config.frame_dir
        frame_map = {
            "stand": ["RS_stand1.png", "RS_stand2.png",
                      "RS_stand3.png", "RS_stand4.png"],
            "run":   ["RS_run1.png", "RS_run2.png",
                      "RS_run3.png", "RS_run4.png"],
            "hi":    ["RS_hi1.png", "RS_hi2.png",
                      "RS_hi3.png", "RS_hi4.png"],
            "eat":   ["RS_eat1.png", "RS_eat2.png",
                      "RS_eat3.png", "RS_eat4.png",
                      "RS_eat5.png", "RS_eat6.png"],
        }
        target = (self.config.window_width, self.config.window_height)

        # 主图 RS.png
        main_path = resource_path(os.path.join(fd, "RS.png"))
        if os.path.exists(main_path):
            self.photo = load_frame(main_path, target)
            pil_img = self._load_pil_frame(os.path.join(fd, "RS.png"))
            if pil_img:
                self._pil_frames["main"] = pil_img
        else:
            self.photo = draw_fallback_image(target)

        # 各帧动画集
        for key, names in frame_map.items():
            frames = load_frame_set(fd, names, target)
            if frames:
                self.frame_sets[key] = FrameAnim(frames)

        # 雨妹图片
        rs_path = resource_path(os.path.join(fd, "rainSister1.png"))
        if os.path.exists(rs_path):
            self.frame_sets["rain_sister"] = FrameAnim(
                [load_frame(rs_path, target)]
            )
            pil_rs = self._load_pil_frame(os.path.join(fd, "rainSister1.png"))
            if pil_rs:
                self._pil_frames["rain_sister"] = pil_rs

        if not self.frame_sets:
            self.photo = draw_fallback_image(target)

        self._current_frames = None

    def _get_rotated_stand(self) -> Image.Image:
        """获取旋转90°的站立图（用于睡觉）"""
        if "stand" in self._pil_frames:
            return self._pil_frames["stand"].rotate(90, expand=True)
        img = Image.new("RGBA", self.config.image_size, (0, 0, 0, 0))
        return img.rotate(90, expand=True)

    # ---------- 画布 ----------

    def _setup_canvas(self):
        self.canvas = tk.Canvas(
            self.root,
            bg=self.config.transparent_color,
            width=self.config.window_width,
            height=self.config.window_height,
            highlightthickness=0,
        )
        self._image_id = self.canvas.create_image(
            0, 0, anchor="nw", image=self.photo
        )
        self.canvas.pack()

    def _show_frame(self, photo: ImageTk.PhotoImage):
        self.canvas.itemconfig(self._image_id, image=photo)
        self.current_image = photo

    # ---------- 帧动画控制 ----------

    def use_frame_set(self, key: str):
        anim = self.frame_sets.get(key)
        if anim and anim.frames:
            self._current_frames = anim
            anim.reset()
            self._show_frame(anim.current)
        else:
            self._current_frames = None
            self._show_frame(self.photo)

    def anim_next_frame(self):
        if self._current_frames and self._current_frames.frames:
            self._show_frame(self._current_frames.next())

    # ---------- 拖拽 ----------

    def _setup_drag(self):
        self._dx = 0
        self._dy = 0
        self.canvas.bind("<ButtonPress-1>", self._on_drag_start)
        self.canvas.bind("<B1-Motion>", self._on_drag_move)
        self.canvas.bind("<ButtonRelease-1>", self._on_drag_end)

    def _on_drag_start(self, event):
        self.stop_action()
        self._dx = event.x
        self._dy = event.y

    def _on_drag_move(self, event):
        x = self.root.winfo_x() + event.x - self._dx
        y = self.root.winfo_y() + event.y - self._dy
        self.root.geometry(f"+{x}+{y}")

    def _on_drag_end(self, event):
        self.root.after(500, self._start_idle)

    # ---------- 菜单 ----------

    def _setup_menu(self):
        self.menu = tk.Menu(self.root, tearoff=0)
        self.menu.add_command(
            label="🚶摆头跑路", command=lambda: self.switch_action(WalkAction())
        )
        self.menu.add_command(
            label="🧍小勤旋转", command=lambda: self.switch_action(StandAction())
        )
        self.menu.add_command(
            label="💃抽搐", command=lambda: self.switch_action(DanceAction())
        )
        self.menu.add_command(
            label="👋哦哈呦", command=lambda: self.switch_action(WaveAction())
        )
        self.menu.add_command(
            label="🏀螺旋起飞", command=lambda: self.switch_action(BasketballAction())
        )
        self.menu.add_command(
            label="😴睡了蒯", command=lambda: self.switch_action(SleepAction(5000))
        )
        self.menu.add_command(
            label="🌧️召唤雨妹", command=lambda: self.switch_action(RainSisterAction())
        )
        self.menu.add_command(
            label="🍚干就完了", command=lambda: self.switch_action(EatAction())
        )
        self.menu.add_separator()
        self.menu.add_command(label="😶别造了", command=self.stop_action)
        self.menu.add_separator()
        self.menu.add_command(label="⚙️ 设置", command=self._show_settings)
        self.menu.add_separator()
        self.menu.add_command(label="❌ 退出", command=self.quit)
        self.canvas.bind("<Button-3>", self._show_menu)

    def _show_menu(self, event):
        self.menu.post(event.x_root, event.y_root)

    # ---------- 位置 ----------

    def _set_initial_position(self):
        if self.config.default_x is not None and self.config.default_y is not None:
            x, y = self.config.default_x, self.config.default_y
        else:
            x = random.randint(100, self.screen_w - self.config.window_width - 100)
            y = random.randint(100, self.screen_h - self.config.window_height - 100)
        self.root.geometry(f"+{x}+{y}")

    # ---------- 动作调度 ----------

    def switch_action(self, action):
        self.stop_action()
        self.current_action = action
        action.start(self)
        self._run_action_loop()

    def _run_action_loop(self):
        if not self.current_action:
            return
        if self.current_action.duration is not None:
            self._job = self.root.after(
                self.current_action.duration, self._finish_action
            )
        self._action_update_loop()

    def _action_update_loop(self):
        if not self.current_action:
            return
        self.current_action.update(self)

        interval = self.config.anim_interval
        if isinstance(self.current_action, WalkAction):
            interval = self.config.walk_interval
        elif isinstance(self.current_action, DanceAction):
            interval = self.config.dance_interval
        elif isinstance(self.current_action, BasketballAction):
            interval = self.config.basketball_interval
        elif isinstance(self.current_action, (StandAction, WaveAction, RainSisterAction, EatAction)):
            interval = self.config.anim_interval
        elif isinstance(self.current_action, SleepAction):
            interval = 100

        self._job = self.root.after(interval, self._action_update_loop)

    def _finish_action(self):
        if self.current_action:
            self.current_action.stop(self)
        self.stop_action()
        self._start_idle()

    def stop_action(self):
        if self._job:
            self.root.after_cancel(self._job)
            self._job = None
        if self.current_action:
            self.current_action.stop(self)
            self.current_action = None
        self._reset_canvas()

    def _reset_canvas(self):
        self._current_frames = None
        self.canvas.delete("all")
        self._image_id = self.canvas.create_image(
            0, 0, anchor="nw", image=self.photo
        )
        self.current_image = self.photo

    def _start_idle(self):
        """空闲时自动走路或站着"""
        r = random.random()
        if r < 0.6:
            self.switch_action(WalkAction(self.config.walk_speed))
        elif r < 0.85:
            self.switch_action(StandAction())
        else:
            self.switch_action(WaveAction(3000))

    # ---------- 提示弹窗 ----------

    def _show_prompt(self, text: str):
        win = tk.Toplevel(self.root)
        win.title("💬 雨妹妹说")
        win.geometry("320x160")
        win.attributes("-topmost", True)
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        win.geometry(f"+{sw//2-160}+{sh//2-80}")
        tk.Label(
            win, text=text, font=("微软雅黑", 14, "bold"),
            fg="#FF4500", wraplength=280
        ).pack(pady=25)
        tk.Button(win, text="OK", command=win.destroy, width=8).pack()

    # ---------- 随机事件 ----------

    def _start_random_event(self):
        delay = random.randint(30000, 120000)
        self.root.after(delay, self._show_random_event)

    def _show_random_event(self):
        win = tk.Toplevel(self.root)
        win.title("💥 随机事件")
        win.attributes("-topmost", True)
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        win.geometry(f"320x160+{sw//2-160}+{sh//2-80}")

        texts = [
            "雨妹妹正在看着你 👀",
            "注意！！雨妹妹要搞事情了！！",
            "你被雨妹妹盯上了 🔥",
            "雨妹妹说：今天是个好日子！",
            "你上你麻痹的班呢cnm",
            "雨妹妹：来和我一起玩吧！",
            "系统提示：雨妹妹很开心 🎉",
            "雨妹妹正在思考人生 🤔",
            "🌧️ 雨妹说：有没有想我呀？",
            "雨妹妹想表演后空翻给你看！🤸",
        ]
        msg = random.choice(texts)

        tk.Label(
            win, text=msg, font=("微软雅黑", 20, "bold"),
            fg="#FF4500", wraplength=280
        ).pack(pady=25)
        tk.Button(
            win, text="知道了", font=("微软雅黑", 12),
            command=win.destroy, width=12, height=2
        ).pack()
        self._start_random_event()

    # ---------- 设置 ----------

    def _show_settings(self):
        win = tk.Toplevel(self.root)
        win.title("⚙️ 雨妹妹设置")
        win.geometry("300x250")
        win.attributes("-topmost", True)
        tk.Label(win, text="移动速度", font=("微软雅黑", 10)).pack(pady=(15, 5))
        speed_slider = tk.Scale(
            win, from_=1, to_=10, orient=tk.HORIZONTAL, length=200
        )
        speed_slider.set(self.config.walk_speed)
        speed_slider.pack()
        tk.Label(win, text="动画速度", font=("微软雅黑", 10)).pack(pady=(10, 5))
        anim_slider = tk.Scale(
            win, from_=50, to_=400, orient=tk.HORIZONTAL, length=200
        )
        anim_slider.set(self.config.anim_interval)
        anim_slider.pack()
        tk.Button(
            win, text="应用", font=("微软雅黑", 10),
            command=lambda: self._apply_settings(
                speed_slider.get(), anim_slider.get()
            )
        ).pack(pady=15)

    def _apply_settings(self, speed: int, anim_interval: int):
        self.config.walk_speed = speed
        self.config.anim_interval = anim_interval

    # ---------- 时间播报 ----------

    def _start_time_reporter(self):
        self._schedule_next_report()

    def _schedule_next_report(self):
        now = datetime.datetime.now()
        tm = now.hour * 60 + now.minute
        nh = ((tm // 30) + 1) * 30
        if nh >= 1440:
            nh = 1440
        nt = now.replace(hour=0, minute=0, second=0, microsecond=0)
        nt += datetime.timedelta(minutes=nh)
        ms = int((nt - now).total_seconds() * 1000)
        self.root.after(ms, self._report_time)

    def _report_time(self):
        now = datetime.datetime.now()
        ts = now.strftime("%H:%M")
        win = tk.Toplevel(self.root)
        win.title("⏰ 时间播报")
        win.geometry("320x160")
        win.attributes("-topmost", True)
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        win.geometry(f"+{sw//2-160}+{sh//2-80}")
        tk.Label(
            win, text="🕐 雨妹妹提醒您",
            font=("微软雅黑", 14, "bold")
        ).pack(pady=15)
        tk.Label(
            win, text=f"现在是北京时间 {ts}",
            font=("微软雅黑", 12)
        ).pack(pady=10)
        tk.Button(win, text="知道了", command=win.destroy, width=10).pack(pady=10)
        self._schedule_next_report()

    # ---------- 退出动画 ----------

    def quit(self):
        self.stop_action()
        x, y = self.root.winfo_x(), self.root.winfo_y()
        self._ex, self._ey = x, y
        self._ew = self.config.window_width
        self._eh = self.config.window_height
        self._shrink(0)

    def _shrink(self, step: int):
        if step < self.config.exit_shrink_steps:
            sc = 1.0 - step * 0.09
            w = max(int(self._ew * sc), 10)
            h = max(int(self._eh * sc), 10)
            cx = self._ex + (self._ew - w) // 2
            cy = self._ey + (self._eh - h) // 2
            self.root.geometry(f"{w}x{h}+{cx}+{cy}")
            self.root.update_idletasks()
            self.root.after(
                self.config.exit_shrink_interval,
                lambda: self._shrink(step + 1),
            )
        else:
            self.root.after(10, self._explode)

    def _explode(self):
        sc = self.config.exit_explode_scale
        bw = self._ew * sc
        bh = self._eh * sc
        cx = self._ex - (bw - self._ew) // 2
        cy = self._ey - (bh - self._eh) // 2
        self.root.geometry(f"{bw}x{bh}+{cx}+{cy}")
        self.root.update_idletasks()
        self.root.after(self.config.exit_fade_delay, self.root.destroy)
