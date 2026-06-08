import tkinter as tk
import ctypes
import os
import sys
import threading
import random
import shutil

os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"
import pygame

def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def add_to_startup():
    if getattr(sys, 'frozen', False):
        current_path = sys.executable
    else:
        current_path = os.path.abspath(__file__)
        
    startup_folder = os.path.join(os.getenv('APPDATA'), r"Microsoft\Windows\Start Menu\Programs\Startup")
    file_name = os.path.basename(current_path)
    target_path = os.path.join(startup_folder, file_name)
    
    if not os.path.exists(target_path):
        try:
            shutil.copy2(current_path, target_path)
        except Exception:
            pass

class PrankOverlay:
    def __init__(self, root):
        self.root = root
        
        self.root.attributes('-fullscreen', True)
        self.root.attributes('-topmost', True)
        self.root.config(bg='black')
        self.root.attributes('-transparentcolor', 'black')
        self.root.overrideredirect(True)
        
        hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
        WS_EX_TRANSPARENT = 0x00000020
        WS_EX_LAYERED = 0x00080000
        GWL_EXSTYLE = -20
        style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
        ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, style | WS_EX_LAYERED | WS_EX_TRANSPARENT)

        self.gif_path = resource_path('cat.gif')
        self.frames = []
        self.load_gif_frames()
        
        self.x = random.randint(100, 800)
        self.y = random.randint(100, 500)
        self.dx = 5
        self.dy = 5
        
        self.label = tk.Label(self.root, bg='black')
        self.label.place(x=self.x, y=self.y)
        
        self.current_frame = 0
        self.animate_gif()
        self.move_gif()
        self.check_kill_switch()

    def load_gif_frames(self):
        try:
            img = tk.PhotoImage(file=self.gif_path)
            self.frames.append(img)
            while True:
                img = tk.PhotoImage(file=self.gif_path, format=f"gif -index {len(self.frames)}")
                self.frames.append(img)
        except tk.TclError:
            pass

    def animate_gif(self):
        if self.frames:
            self.label.config(image=self.frames[self.current_frame])
            self.current_frame = (self.current_frame + 1) % len(self.frames)
        self.root.after(50, self.animate_gif)

    def move_gif(self):
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        self.x += self.dx
        self.y += self.dy
        
        if self.x <= 0 or self.x >= screen_width - 150:
            self.dx *= -1
        if self.y <= 0 or self.y >= screen_height - 150:
            self.dy *= -1
            
        self.label.place(x=self.x, y=self.y)
        self.root.after(20, self.move_gif)

    def check_kill_switch(self):
        if ctypes.windll.user32.GetAsyncKeyState(0x7B) != 0:
            self.uninstall_and_exit()
        self.root.after(100, self.check_kill_switch)

    def uninstall_and_exit(self):
        if getattr(sys, 'frozen', False):
            current_path = sys.executable
        else:
            current_path = os.path.abspath(__file__)
            
        startup_folder = os.path.join(os.getenv('APPDATA'), r"Microsoft\Windows\Start Menu\Programs\Startup")
        file_name = os.path.basename(current_path)
        target_path = os.path.join(startup_folder, file_name)
        
        if os.path.exists(target_path):
            try:
                os.remove(target_path)
            except Exception:
                pass
        
        ctypes.windll.user32.MessageBoxW(0, "Sistem telah dibersihkan secara permanen.", "System Cleaner", 0x40 | 0x0)
        os._exit(0)

def play_music():
    pygame.mixer.init()
    music_path = resource_path('audio.mp3')
    pygame.mixer.music.load(music_path)
    pygame.mixer.music.play(-1)

if __name__ == '__main__':
    add_to_startup()
    threading.Thread(target=play_music, daemon=True).start()
    
    root = tk.Tk()
    app = PrankOverlay(root)
    root.mainloop()