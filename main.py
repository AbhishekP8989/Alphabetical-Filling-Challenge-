import tkinter as tk
import random
import time

NAMES = ["Aarav Mehta", "Aditi Sharma", "Kabir Verma", "Meera Kapoor",
         "Neha Joshi", "Rohan Gupta", "Sana Khan", "Vikram Rao"]

class AlphabeticalFilingChallenge:
    def __init__(self, root):
        self.root = root
        root.title("Alphabetical Filing Challenge")
        root.geometry("820x620")
        root.minsize(700, 540)
        root.configure(bg="#f3f5f8")

        self.timer_enabled = tk.BooleanVar(value=False)
        self.seconds = 60
        self.started_at = None
        self.timer_job = None
        self.drag_name = None
        self.placed = [None] * len(NAMES)
        self.name_order = NAMES[:]
        random.shuffle(self.name_order)

        tk.Label(root, text="Alphabetical Filing Challenge",
                 font=("Segoe UI", 20, "bold"), bg="#f3f5f8",
                 fg="#203047").pack(anchor="w", padx=24, pady=(18, 3))
        tk.Label(root, text="Drag each name card into a numbered filing slot in A–Z order.",
                 font=("Segoe UI", 10), bg="#f3f5f8", fg="#596579").pack(anchor="w", padx=24)

        card = tk.Frame(root, bg="white", highlightbackground="#dce2ea", highlightthickness=1)
        card.pack(fill="both", expand=True, padx=24, pady=16)

        top = tk.Frame(card, bg="white")
        top.pack(fill="x", padx=18, pady=(14, 8))
        tk.Checkbutton(top, text="Enable 60-second timer", variable=self.timer_enabled,
                       bg="white", fg="#42536b", activebackground="white",
                       font=("Segoe UI", 9), command=self.timer_setting_changed).pack(side="left")
        self.timer_label = tk.Label(top, text="Timer: Off", bg="white",
                                    fg="#42536b", font=("Segoe UI", 10, "bold"))
        self.timer_label.pack(side="right")

        body = tk.Frame(card, bg="white")
        body.pack(fill="both", expand=True, padx=18, pady=8)

        left = tk.Frame(body, bg="#f7f9fc", padx=12, pady=10)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        right = tk.Frame(body, bg="#f7f9fc", padx=12, pady=10)
        right.pack(side="right", fill="both", expand=True, padx=(8, 0))

        tk.Label(left, text="NAME CARDS", bg="#f7f9fc", fg="#34445b",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 8))
        self.cards_frame = tk.Frame(left, bg="#f7f9fc")
        self.cards_frame.pack(fill="both", expand=True)
        tk.Label(right, text="FILING SLOTS (A–Z)", bg="#f7f9fc", fg="#34445b",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 8))
        self.slots_frame = tk.Frame(right, bg="#f7f9fc")
        self.slots_frame.pack(fill="both", expand=True)

        self.card_labels = {}
        for name in self.name_order:
            self.make_draggable_card(name)

        self.slot_labels = []
        for i in range(len(NAMES)):
            row = tk.Frame(self.slots_frame, bg="white", highlightbackground="#dce2ea", highlightthickness=1)
            row.pack(fill="x", pady=3)
            tk.Label(row, text=str(i+1), width=3, bg="#e8eef6", fg="#42536b",
                     font=("Segoe UI", 10, "bold"), pady=7).pack(side="left")
            label = tk.Label(row, text="Drop name here", anchor="w", bg="white",
                             fg="#9aa6b5", font=("Segoe UI", 10), padx=10, pady=7)
            label.pack(side="left", fill="x", expand=True)
            self.slot_labels.append(label)

        controls = tk.Frame(card, bg="white")
        controls.pack(fill="x", padx=18, pady=(8, 12))
        tk.Button(controls, text="Check Order", command=self.check_order,
                  bg="#2375c9", fg="white", relief="flat", font=("Segoe UI", 10, "bold"),
                  padx=18, pady=9).pack(side="left")
        tk.Button(controls, text="Reset / Shuffle", command=self.reset,
                  bg="#edf1f6", fg="#33445b", relief="flat", font=("Segoe UI", 10),
                  padx=16, pady=9).pack(side="left", padx=8)
        self.feedback = tk.Label(card, text="Drag a name card and release it over a filing slot.",
                                 bg="white", fg="#596579", font=("Segoe UI", 10))
        self.feedback.pack(anchor="w", padx=18, pady=(0, 14))

    def make_draggable_card(self, name):
        label = tk.Label(self.cards_frame, text=name, bg="#dcecff", fg="#174f86",
                         font=("Segoe UI", 10, "bold"), padx=10, pady=9,
                         relief="flat", cursor="hand2")
        label.pack(fill="x", pady=4)
        label.bind("<ButtonPress-1>", lambda e, n=name: self.start_drag(n))
        label.bind("<ButtonRelease-1>", self.end_drag)
        self.card_labels[name] = label

    def start_drag(self, name):
        self.drag_name = name
        self.feedback.config(text=f"Moving {name}… release over a filing slot.", fg="#2375c9")

    def end_drag(self, event):
        if not self.drag_name:
            return
        x_root, y_root = event.widget.winfo_pointerxy()
        target = self.root.winfo_containing(x_root, y_root)
        slot_index = None
        while target is not None:
            for i, label in enumerate(self.slot_labels):
                if target == label or target == label.master:
                    slot_index = i
                    break
            if slot_index is not None:
                break
            target = getattr(target, "master", None)
        if slot_index is None:
            # Also accept release anywhere inside a slot row by checking widget coordinates.
            for i, label in enumerate(self.slot_labels):
                x1, y1 = label.winfo_rootx(), label.winfo_rooty()
                if x1 <= x_root <= x1 + label.winfo_width() and y1 <= y_root <= y1 + label.winfo_height():
                    slot_index = i
                    break
        if slot_index is not None:
            self.place_name(self.drag_name, slot_index)
        self.drag_name = None

    def place_name(self, name, index):
        for i, existing in enumerate(self.placed):
            if existing == name:
                self.placed[i] = None
                self.update_slot(i)
        displaced = self.placed[index]
        if displaced:
            self.placed[index] = None
            self.update_slot(index)
        self.placed[index] = name
        self.update_slot(index)
        self.feedback.config(text=f"Placed {name} in slot {index+1}.", fg="#2375c9")
        if self.timer_enabled.get() and self.started_at is None:
            self.started_at = time.monotonic()
            self.tick()

    def update_slot(self, index):
        name = self.placed[index]
        self.slot_labels[index].config(text=name or "Drop name here",
                                        fg="#174f86" if name else "#9aa6b5",
                                        font=("Segoe UI", 10, "bold" if name else "normal"))

    def timer_setting_changed(self):
        if not self.timer_enabled.get():
            if self.timer_job:
                self.root.after_cancel(self.timer_job)
                self.timer_job = None
            self.timer_label.config(text="Timer: Off")
            self.started_at = None
        else:
            self.timer_label.config(text="Timer: 60s")
            if any(self.placed):
                self.started_at = time.monotonic()
                self.tick()

    def tick(self):
        if not self.timer_enabled.get() or self.started_at is None:
            return
        remaining = max(0, self.seconds - int(time.monotonic() - self.started_at))
        self.timer_label.config(text=f"Time left: {remaining}s")
        if remaining == 0:
            self.started_at = None
            self.feedback.config(text="Time is up! Check your order or reset to try again.", fg="#b45e20")
            return
        self.timer_job = self.root.after(250, self.tick)

    def check_order(self):
        if self.timer_enabled.get() and self.started_at is not None:
            if time.monotonic() - self.started_at >= self.seconds:
                self.feedback.config(text="Time is up. Reset to try again.", fg="#b45e20")
                return
        if any(name is None for name in self.placed):
            self.feedback.config(text="Please fill every filing slot before checking.", fg="#b36a19")
            return
        expected = sorted(NAMES, key=lambda x: x.casefold())
        if self.placed == expected:
            self.feedback.config(text="Excellent! All names are in correct alphabetical order.", fg="#16834a")
        else:
            self.feedback.config(text="Not quite. Compare the names letter by letter and try again.", fg="#b45e20")

    def reset(self):
        if self.timer_job:
            self.root.after_cancel(self.timer_job)
            self.timer_job = None
        self.started_at = None
        self.placed = [None] * len(NAMES)
        self.name_order = NAMES[:]
        random.shuffle(self.name_order)
        for widget in self.cards_frame.winfo_children():
            widget.destroy()
        self.card_labels.clear()
        for name in self.name_order:
            self.make_draggable_card(name)
        for i in range(len(self.slot_labels)):
            self.update_slot(i)
        self.timer_label.config(text="Time left: 60s" if self.timer_enabled.get() else "Timer: Off")
        self.feedback.config(text="Cards shuffled. Drag names into the filing slots.", fg="#596579")

if __name__ == "__main__":
    window = tk.Tk()
    AlphabeticalFilingChallenge(window)
    window.mainloop()
