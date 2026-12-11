import json
import math
import os
import sys
import threading
import time
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

import pyautogui
from pynput import keyboard

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0


def resource_path(filename):
    base_path = getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)
    return Path(base_path) / filename


class AutoClicker:
    def __init__(self, root):
        self.root = root
        self.app_title = "ELITE Autoclicker"
        self.running = False
        self.click_thread = None
        self.stop_event = None
        self.hotkey = None
        self.waiting_for_hotkey = False
        self.hotkey_is_down = False
        self.pending_hotkey = None
        self.hotkey_lock = threading.Lock()
        self.closing = False
        app_data = Path(os.environ.get("LOCALAPPDATA", Path.home()))
        self.settings_path = (
            app_data / "Elite Autoclicker" / "settings.json"
        )
        self.legacy_settings_path = Path(__file__).with_name("settings.json")

        background = "#171923"
        surface = "#252a38"
        foreground = "#f2f4f8"
        muted = "#a0a6b5"

        root.title(self.app_title)
        root.iconbitmap(str(resource_path("elite_autoclicker.ico")))
        root.configure(bg=background)

        title = tk.Label(
            root,
            text="ELITE Autoclicker",
            font=("Segoe UI", 15, "bold"),
            bg=background,
            fg="#d4af37"
        )
        title.pack(pady=(10, 12))

        tk.Label(
            root,
            text="Click interval",
            font=("Segoe UI", 12, "bold"),
            bg=background,
            fg=foreground
        ).pack(anchor="w", padx=42)

        interval_frame = tk.Frame(root, bg=background)
        interval_frame.pack(pady=(8, 18))

        self.interval_fields = {
            "Hours": tk.StringVar(value="0"),
            "Minutes": tk.StringVar(value="0"),
            "Seconds": tk.StringVar(value="1"),
            "Milliseconds": tk.StringVar(value="0")
        }
        self.interval_entries = {}
        for column, (unit, value) in enumerate(self.interval_fields.items()):
            section = tk.Frame(interval_frame, bg=surface, padx=12, pady=10)
            section.grid(row=0, column=column, padx=9)

            entry = tk.Entry(
                section,
                textvariable=value,
                width=7,
                justify="center",
                bg=background,
                fg=foreground,
                insertbackground=foreground,
                relief=tk.FLAT
            )
            entry.pack()
            self.interval_entries[unit] = entry

            tk.Label(
                section,
                text=unit,
                font=("Segoe UI", 9),
                bg=surface,
                fg=muted
            ).pack(pady=(6, 0))

        repeat_frame = tk.Frame(root, bg=background)
        repeat_frame.pack(pady=(0, 16))

        self.repeat_mode = tk.StringVar(value="infinite")
        tk.Label(
            repeat_frame,
            text="Repeat clicks:",
            font=("Segoe UI", 11, "bold"),
            bg=background,
            fg=foreground
        ).pack(side=tk.LEFT, padx=(0, 10))

        count_mode_button = tk.Radiobutton(
            repeat_frame,
            text="Count",
            variable=self.repeat_mode,
            value="count",
            bg=background,
            fg=foreground,
            selectcolor=surface,
            activebackground=background,
            activeforeground=foreground
        )
        count_mode_button.pack(side=tk.LEFT)

        self.repeat_count = tk.StringVar(value="100")
        self.repeat_count_entry = tk.Entry(
            repeat_frame,
            textvariable=self.repeat_count,
            width=6,
            justify="center",
            bg=surface,
            fg=foreground,
            insertbackground=foreground,
            relief=tk.FLAT
        )
        self.repeat_count_entry.pack(side=tk.LEFT, padx=(2, 4))

        tk.Label(
            repeat_frame,
            text="times",
            bg=background,
            fg=muted
        ).pack(side=tk.LEFT)

        infinite_mode_button = tk.Radiobutton(
            repeat_frame,
            text="Until stopped",
            variable=self.repeat_mode,
            value="infinite",
            bg=background,
            fg=foreground,
            selectcolor=surface,
            activebackground=background,
            activeforeground=foreground
        )
        infinite_mode_button.pack(side=tk.LEFT, padx=(8, 0))
        self.repeat_mode_buttons = [
            count_mode_button,
            infinite_mode_button
        ]

        self.repeat_count_entry.config(state=tk.DISABLED)
        self.repeat_mode.trace_add(
            "write",
            self.update_repeat_count_state
        )

        button_frame = tk.Frame(root, bg=background)
        button_frame.pack(pady=15)

        self.start_button = tk.Button(
            button_frame,
            text="Start",
            command=self.start,
            width=12,
            height=2,
            bg="#22c55e",
            fg="#102016",
            activebackground="#16a34a",
            activeforeground="#ffffff",
            disabledforeground="#d1d5db",
            relief=tk.FLAT,
            borderwidth=0
        )
        self.start_button.pack(side=tk.LEFT, padx=8)

        self.hotkey_preview = tk.Label(
            button_frame,
            text="[Not set]",
            font=("Segoe UI", 11, "bold"),
            bg=surface,
            fg=foreground,
            padx=10,
            pady=8
        )
        self.hotkey_preview.pack(side=tk.LEFT, padx=(0, 8))

        self.stop_button = tk.Button(
            button_frame,
            text="Stop",
            command=self.stop,
            width=12,
            height=2,
            state=tk.DISABLED,
            bg=surface,
            fg=foreground,
            activebackground="#343b4d",
            activeforeground=foreground,
            disabledforeground="#687083",
            relief=tk.FLAT,
            borderwidth=0
        )
        self.stop_button.pack(side=tk.LEFT, padx=8)

        self.hotkey_button = tk.Button(
            root,
            text="Hotkey setting",
            command=self.begin_hotkey_capture,
            bg=surface,
            fg=foreground,
            activebackground="#343b4d",
            activeforeground=foreground,
            relief=tk.FLAT,
            borderwidth=0,
            padx=14,
            pady=8
        )
        self.hotkey_button.pack(pady=(0, 8))

        self.status = tk.Label(
            root,
            text="Ready",
            font=("Segoe UI", 11),
            bg=background,
            fg="#cbd5e1"
        )
        self.status.pack(pady=10)

        root.update_idletasks()
        width = max(760, root.winfo_reqwidth() + 32)
        height = max(440, root.winfo_reqheight() + 24)
        root.geometry(f"{width}x{height}")
        root.resizable(False, False)

        root.protocol("WM_DELETE_WINDOW", self.close_app)
        self.load_saved_hotkey()
        self.hotkey_listener = keyboard.Listener(
            on_press=self.on_global_key_press,
            on_release=self.on_global_key_release
        )
        self.hotkey_listener.start()

    def start(self):
        try:
            hours = int(self.interval_fields["Hours"].get())
            minutes = int(self.interval_fields["Minutes"].get())
            seconds_part = int(self.interval_fields["Seconds"].get())
            milliseconds = int(
                self.interval_fields["Milliseconds"].get()
            )
            if min(hours, minutes, seconds_part, milliseconds) < 0:
                raise ValueError
            total_milliseconds = (
                hours * 3_600_000
                + minutes * 60_000
                + seconds_part * 1_000
                + milliseconds
            )
            if total_milliseconds == 0:
                raise ValueError
            seconds = total_milliseconds / 1_000
            if not math.isfinite(seconds):
                raise OverflowError
        except ValueError:
            messagebox.showerror(
                "Invalid interval",
                "Enter whole numbers of 0 or more in each interval field. "
                "The total interval must be greater than 0."
            )
            return
        except OverflowError:
            messagebox.showerror(
                "Invalid interval",
                "That interval is too large. Enter a smaller value."
            )
            return

        click_limit = None
        if self.repeat_mode.get() == "count":
            try:
                click_limit = int(self.repeat_count.get())
                if click_limit <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror(
                    "Invalid click count",
                    "Enter a positive whole number of clicks."
                )
                return

        stop_event = threading.Event()
        self.stop_event = stop_event
        self.running = True
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.root.title(f"{self.app_title} - Clicking")
        self.status.config(text="Clicking...", fg="#4ade80")

        self.click_thread = threading.Thread(
            target=self.click_loop,
            args=(seconds, click_limit, stop_event),
            daemon=True
        )
        self.click_thread.start()

    def update_repeat_count_state(self, *_):
        state = (
            tk.NORMAL
            if (
                self.repeat_mode.get() == "count"
                and not self.waiting_for_hotkey
            )
            else tk.DISABLED
        )
        self.repeat_count_entry.config(state=state)

    def begin_hotkey_capture(self):
        with self.hotkey_lock:
            self.waiting_for_hotkey = True
            self.hotkey_is_down = False
            self.pending_hotkey = None
        self.set_parameter_controls_enabled(False)
        self.hotkey_button.focus_set()
        self.hotkey_button.config(text="Press any key...")
        self.status.config(
            text="Press the key you want to use as the hotkey.",
            fg="#fbbf24"
        )

    def set_parameter_controls_enabled(self, enabled):
        state = tk.NORMAL if enabled else tk.DISABLED
        for entry in self.interval_entries.values():
            entry.config(state=state)
        for button in self.repeat_mode_buttons:
            button.config(state=state)
        self.update_repeat_count_state()

    def on_global_key_press(self, key):
        capture_key = False
        toggle_clicking = False
        with self.hotkey_lock:
            if self.closing:
                return
            if self.waiting_for_hotkey:
                if self.pending_hotkey is None:
                    self.hotkey_is_down = True
                    self.pending_hotkey = key
                    capture_key = True
            elif key == self.hotkey and not self.hotkey_is_down:
                self.hotkey_is_down = True
                toggle_clicking = True

        if capture_key:
            self.root.after(0, self.set_hotkey, key)
        elif toggle_clicking:
            self.root.after(0, self.toggle_clicking)

    def on_global_key_release(self, key):
        with self.hotkey_lock:
            if key == self.hotkey or key == self.pending_hotkey:
                self.hotkey_is_down = False
                if key == self.pending_hotkey and not self.waiting_for_hotkey:
                    self.pending_hotkey = None

    def set_hotkey(self, key):
        try:
            self.save_hotkey(key)
        except (OSError, ValueError) as error:
            messagebox.showerror(
                "Could not save hotkey",
                f"The hotkey could not be saved:\n{error}"
            )
            self.finish_hotkey_capture()
            return

        with self.hotkey_lock:
            self.hotkey = key
            self.waiting_for_hotkey = False
            if not self.hotkey_is_down:
                self.pending_hotkey = None
        label = self.format_hotkey(key)
        self.hotkey_preview.config(text=f"[{label}]")
        self.hotkey_button.config(text="Hotkey setting")
        self.set_parameter_controls_enabled(True)
        self.status.config(
            text=f"Hotkey set to [{label}]",
            fg="#4ade80"
        )

    def finish_hotkey_capture(self):
        with self.hotkey_lock:
            self.waiting_for_hotkey = False
            self.hotkey_is_down = False
            self.pending_hotkey = None
        self.hotkey_button.config(text="Hotkey setting")
        self.set_parameter_controls_enabled(True)

    def save_hotkey(self, key):
        self.settings_path.parent.mkdir(parents=True, exist_ok=True)

        if isinstance(key, keyboard.KeyCode):
            if key.char is not None:
                saved_key = {"kind": "char", "value": key.char}
            elif key.vk is not None:
                saved_key = {"kind": "vk", "value": key.vk}
            else:
                raise ValueError("This key cannot be saved.")
        else:
            saved_key = {"kind": "special", "value": key.name}

        with self.settings_path.open("w", encoding="utf-8") as settings_file:
            json.dump({"hotkey": saved_key}, settings_file)

    def load_saved_hotkey(self):
        migrated_from_legacy = False
        try:
            with self.settings_path.open("r", encoding="utf-8") as settings_file:
                settings = json.load(settings_file)
        except FileNotFoundError:
            try:
                with self.legacy_settings_path.open(
                    "r",
                    encoding="utf-8"
                ) as settings_file:
                    settings = json.load(settings_file)
                migrated_from_legacy = True
            except FileNotFoundError:
                return
            except (OSError, json.JSONDecodeError) as error:
                messagebox.showwarning(
                    "Could not load hotkey",
                    f"The saved hotkey could not be loaded:\n{error}"
                )
                return
        except (OSError, json.JSONDecodeError) as error:
            messagebox.showwarning(
                "Could not load hotkey",
                f"The saved hotkey could not be loaded:\n{error}"
            )
            return

        try:
            saved_key = settings["hotkey"]
            kind = saved_key["kind"]
            value = saved_key["value"]
            if kind == "char" and isinstance(value, str) and len(value) == 1:
                key = keyboard.KeyCode.from_char(value)
            elif kind == "vk" and isinstance(value, int):
                key = keyboard.KeyCode.from_vk(value)
            elif kind == "special" and isinstance(value, str):
                key = keyboard.Key[value]
            else:
                raise ValueError("Invalid saved hotkey.")
        except (KeyError, TypeError, ValueError) as error:
            messagebox.showwarning(
                "Could not load hotkey",
                f"The saved hotkey is invalid:\n{error}"
            )
            return

        if migrated_from_legacy:
            try:
                self.save_hotkey(key)
            except OSError as error:
                messagebox.showwarning(
                    "Could not save hotkey",
                    f"The saved hotkey could not be moved to your user "
                    f"settings folder:\n{error}"
                )

        self.hotkey = key
        self.hotkey_preview.config(text=f"[{self.format_hotkey(key)}]")

    @staticmethod
    def format_hotkey(key):
        if isinstance(key, keyboard.KeyCode):
            if key.char:
                return key.char.upper() if key.char.isalpha() else key.char
            return f"VK {key.vk}"
        return key.name.replace("_", " ").title()

    def toggle_clicking(self):
        if self.running:
            self.stop()
        else:
            self.start()

    def click_loop(self, seconds, click_limit, stop_event):
        try:
            clicks = 0
            while not stop_event.is_set() and (
                click_limit is None or clicks < click_limit
            ):
                pyautogui.click()
                clicks += 1
                if click_limit is not None and clicks >= click_limit:
                    break
                if not self.wait_while_running(seconds, stop_event):
                    return

            if (
                click_limit is not None
                and not stop_event.is_set()
                and self.stop_event is stop_event
            ):
                self.running = False
                self.root.after(
                    0,
                    self.finish_clicking,
                    clicks,
                    stop_event
                )
        except pyautogui.FailSafeException:
            if self.stop_event is stop_event and not stop_event.is_set():
                self.running = False
                stop_event.set()
                self.root.after(0, self.handle_clicking_error, stop_event)

    def wait_while_running(self, seconds, stop_event):
        end_time = time.monotonic() + seconds
        while not stop_event.is_set():
            remaining = end_time - time.monotonic()
            if remaining <= 0:
                return True
            if stop_event.wait(min(remaining, 0.1)):
                return False
        return False

    def handle_clicking_error(self, stop_event):
        if self.stop_event is not stop_event:
            return
        self.status.config(text="Clicking stopped", fg="#f87171")
        self.root.title(self.app_title)
        self.reset_buttons()

    def finish_clicking(self, clicks, stop_event):
        if self.stop_event is not stop_event or stop_event.is_set():
            return
        self.status.config(
            text=f"Completed {clicks} clicks",
            fg="#4ade80"
        )
        self.root.title(self.app_title)
        self.reset_buttons()

    def stop(self):
        self.running = False
        if self.stop_event is not None:
            self.stop_event.set()
        self.status.config(text="Stopped", fg="#cbd5e1")
        self.root.title(self.app_title)
        self.reset_buttons()

    def reset_buttons(self):
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)

    def close_app(self):
        with self.hotkey_lock:
            self.closing = True
        self.running = False
        if self.stop_event is not None:
            self.stop_event.set()
        self.hotkey_listener.stop()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = AutoClicker(root)
    root.mainloop()