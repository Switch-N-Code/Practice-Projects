import tkinter as tk
from datetime import datetime, timedelta
import os
import random
import math

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

WINDOW_TITLE = "Moth Companion"
BG_IMAGE_PATH = os.path.join(SCRIPT_DIR, "SM_bg.png" ) 
WING_DOWN_PATH = os.path.join(SCRIPT_DIR, "moth_1.png")
WING_UP_PATH = os.path.join(SCRIPT_DIR, "moth_2.png")
HEART_BURST_PATH = os.path.join(SCRIPT_DIR, "heart_burst.png")
DATA_FILE = os.path.join(SCRIPT_DIR, "companion_data.txt")

class MothCompanion:
    def __init__(self, root):
        self.root = root
        self.root.title(WINDOW_TITLE)
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)

        # Load Images
        self.bg_img = tk.PhotoImage(file=BG_IMAGE_PATH)
        self.wing_down = tk.PhotoImage(file=WING_DOWN_PATH)
        self.wing_up = tk.PhotoImage(file=WING_UP_PATH)
        try:
            self.heart_burst_img = tk.PhotoImage(file=HEART_BURST_PATH)
        except:
            print(f"Error: Could not load heart asset at {HEART_BURST_PATH}")

        # Keep widths store in the object securely
        self.width = self.bg_img.width()
        self.height = self.bg_img.height()
        self.root.geometry(f"{self.width}x{self.height}+200+200")

        # Canvas set up
        self.canvas = tk.Canvas(root, width=self.width, height=self.height, bd=0, highlightthickness=0)
        self.canvas.pack()
        self.canvas.create_image(0, 0, image=self.bg_img, anchor="nw")

        # Game State Variables
        self.affection = 50
        self.last_interacted_date = datetime.now().date()
        self.load_data()
        self.check_daily_decay()

        # Flight & Movement Variables (Start Sugar in the center)
        self.moth_x = self.width // 2
        self.moth_y = self.height // 2
        self.target_x = self.moth_x
        self.target_y = self.moth_y
        self.is_moving = False

        # Spawn Moth
        self.moth_sprite = self.canvas.create_image(self.width // 2, self.height // 2 - 10, image=self.wing_down)

        self.canvas.tag_bind(self.moth_sprite, "<Button-1>", lambda e: self.pet_moth())

        # Affection Label
        self.affection_label = tk.Label(
            root, text= f"affection: {self.affection}",
            bg="#b4a7f5", font=("Courier", 12, "bold")
        )
        self.canvas.create_window(self.width // 2, 115, window=self.affection_label)

        # Popup Text Tracker
        self.popup_text = None
        self.popup_alpha = 0

        # Heart burst Tracker
        self.heart_sprite = None
        self.heart_fade_timer = None

        # Buttons
        self.feed_btn = tk.Button(root, text="Feed", command=self.feed_moth, bg="#8f7ce6", fg="white", font=("Courier", 10, "bold"))
        self.pet_btn = tk.Button(root, text="Pet", command=self.pet_moth, bg="#8f7ce6", fg="white", font=("Courier", 10, "bold"))
        self.canvas.create_window(self.width //2 - 45, self.height - 35, window=self.feed_btn)
        self.canvas.create_window(self.width // 2 + 45, self.height - 35, window=self.pet_btn)

        # Close Button *fixed
        self.close_btn = tk.Button(
            root, text="✕", command=self.quit_app, 
            bg="#1a2b3c", fg="#ffffff", activebackground="#ff4d4d", activeforeground="white",
            bd=0, font=("Arial", 10, "bold"), cursor="hand2"
        )
        self.close_btn_window = self.canvas.create_window(self.width - 20, 20, window=self.close_btn)

        # drag bindings
        self.canvas.bind("<Button-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.drag_window)

        # Global Escape Key Escape hatch
        self.root.bind("<Escape>", lambda e: self.quit_app())

        # Start animations
        self.is_wing_up = False
        self.animate_wings()
        self.movement_ai_loop()
        self.update_flight_physics()

    def start_drag(self, event):
        if self.canvas.find_withtag(tk.CURRENT) == (self.moth_sprite,):
            self.drag_start_ok = False
            return
        
        self.drag_start_ok = True
        self.x = event.x
        self.y = event.y

    def drag_window(self, event):
        if not self.drag_start_ok: return

        deltax = event.x - self.x
        deltay = event.y - self.y
        x = self.root.winfo_x() + deltax
        y = self.root.winfo_y() + deltay
        self.root.geometry(f"+{x}+{y}")

    def feed_moth(self):
        self.affection = min(100, self.affection + 5)
        self.trigger_popup("+5 points")
        self.trigger_heart()
        self.update_interaction_time()

    def pet_moth(self):
        self.affection = min(100, self.affection + 3)
        self.trigger_popup("+3 points")
        self.trigger_heart()
        self.update_interaction_time()

    def trigger_popup(self, text):
        if self.popup_text:
            self.canvas.delete(self.popup_text)

        px = self.moth_x
        py = self.moth_y - 60

        self.popup_text = self.canvas.create_text(
            px, py, text=text, fill="#ffffff", font=("Courier", 12, "bold")
        )
        self.popup_alpha = 1.0
        self.animate_popup()

    def animate_popup(self):
        if self.popup_text and self.popup_alpha > 0:
            self.popup_alpha -= 0.05
            self.canvas.move(self.popup_text, 0, -1)

            if self.popup_alpha < 0.3:
                self.canvas.itemconfig(self.popup_text, fill="#b4a7f5")
            elif self.popup_alpha < 0.6:
                self.canvas.itemconfig(self.popup_text, fill="#cbd5e1")

            if self.popup_alpha <= 0:
                self.canvas.delete(self.popup_text)
                self.popup_text = None
            else:
                self.root.after(40, self.animate_popup)

    def trigger_heart(self):
        if not self.heart_burst_img: return
        if self.heart_fade_timer:
            self.root.after_cancel(self.heart_fade_timer)
            self.heart_fade_timer = None

        if self.heart_sprite:
            self.canvas.delete(self.heart_sprite)

        px = self.moth_x
        py = self.moth_y - 35

        self.heart_sprite = self.canvas.create_image(
            px, py, image=self.heart_burst_img
        )

        self.heart_fade_timer = self.root.after(350, self.clear_heart)

    def clear_heart(self):
        if self.heart_sprite:
            self.canvas.delete(self.heart_sprite)
            self.heart_sprite = None
        self.heart_fade_timer = None

    def update_interaction_time(self):
        self.last_interacted_date = datetime.now().date()
        self.update_ui()
        self.save_data()

    def check_daily_decay(self):
        current_date = datetime.now().date()
        days_passed = (current_date - self.last_interacted_date).days
        if days_passed >= 1:
            self.affection = max(0, self.affection - (10 * days_passed))
            self.last_interacted_date = current_date
            self.save_data()
    
    def update_ui(self):
        self.affection_label.config(text=f"Affection: {self.affection}")

    # Animation loops 
    def animate_wings(self):
        if self.is_wing_up:
            self.canvas.itemconfig(self.moth_sprite, image=self.wing_down)
        else:
            self.canvas.itemconfig(self.moth_sprite, image=self.wing_up)

        self.is_wing_up = not self.is_wing_up
        flap_speed = 160 if self.is_moving else 450
        self.root.after(flap_speed, self.animate_wings)

    # moth flight ai
    def movement_ai_loop(self):
        if not self.is_moving:
            self.target_x = random.randint(60, self.width - 60)
            self.target_y = random.randint(160, self.height - 100)
            self.is_moving = True
        
        self.root.after(random.randint(3000, 8000), self.movement_ai_loop)

    def update_flight_physics(self):
        if self.is_moving:
            dx = self.target_x - self.moth_x
            dy = self.target_y - self.moth_y
            distance = math.hypot(dx, dy)

            if distance > 3:
                self.moth_x += dx * 0.05
                self.moth_y += dy * 0.05

                self.moth_x += random.choice([-1, 0, 1])
                self.moth_y += random.choice([-1, 0, 1])
            else:
                self.is_moving = False

            self.canvas.coords(self.moth_sprite, self.moth_x, self.moth_y)

            if self.heart_sprite:
                self.canvas.coords(self.heart_sprite, self.moth_x, self.moth_y - 35)
        self.root.after(16, self.update_flight_physics)
   
    def save_data(self):
        with open(DATA_FILE, "w") as f:
            f.write(f"{self.affection}\n{self.last_interacted_date}")

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    lines = f.read().splitlines()
                    self.affection = int(lines[0])
                    self.last_interacted_date = datetime.strptime(lines[1], "%Y-%m-%d").date()
            except:
                self.affection = 50
                self.last_interacted_date = datetime.now().date()
            
    def quit_app(self):
        self.save_data()
        self.root.destroy()

if __name__=="__main__":
    root = tk.Tk()
    app = MothCompanion(root)
    root.mainloop()

    