import tkinter as tk
from tkinter import messagebox, simpledialog
import json
import os
import threading
import time
from datetime import datetime

TASKS_FILE = "tasks.json"

# ------------------------------
# Load & Save Functions
# ------------------------------
def load_tasks():
    if os.path.exists(TASKS_FILE):
        with open(TASKS_FILE, "r") as f:
            return json.load(f)
    return []

def save_tasks(tasks):
    with open(TASKS_FILE, "w") as f:
        json.dump(tasks, f, indent=4)

# ------------------------------
# Reminder Thread
# ------------------------------
def set_reminder_thread(task, remind_time):
    def reminder():
        while True:
            if datetime.now().strftime("%H:%M") == remind_time:
                messagebox.showinfo("⏰ Reminder", f"Time to do: {task}")
                break
            time.sleep(30)  # check every 30 seconds
    threading.Thread(target=reminder, daemon=True).start()

# ------------------------------
# App Class
# ------------------------------
class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("To-Do List App")
        self.root.geometry("450x450")
        self.root.resizable(False, False)
        self.root.configure(bg="#f7f2e7")  # Soft cream background

        # Task List
        self.tasks = load_tasks()

        # Title
        title = tk.Label(root, text="📝 To-Do List", font=("Arial", 16, "bold"), bg="#f7f2e7", fg="#3b3b3b")
        title.pack(pady=10)

        # Listbox with Scrollbar
        frame = tk.Frame(root, bg="#f7f2e7")
        frame.pack()

        self.task_listbox = tk.Listbox(frame, width=50, height=12, selectmode=tk.SINGLE, bg="#ffffff", fg="#000000", font=("Arial", 11))
        self.task_listbox.pack(side=tk.LEFT, fill=tk.BOTH, padx=5)

        scrollbar = tk.Scrollbar(frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.BOTH)
        self.task_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.task_listbox.yview)

        # Entry for new task
        self.entry = tk.Entry(root, width=40, font=("Arial", 11))
        self.entry.pack(pady=5)

        # Buttons with Color Theme
        btn_frame = tk.Frame(root, bg="#f7f2e7")
        btn_frame.pack(pady=10)

        blue_btn_style = {"bg": "#3a86ff", "fg": "white", "activebackground": "#2a5dab", "activeforeground": "white", "font": ("Arial", 10, "bold")}
        brown_btn_style = {"bg": "#8b5e3c", "fg": "white", "activebackground": "#5c3b25", "activeforeground": "white", "font": ("Arial", 10, "bold")}

        tk.Button(btn_frame, text="Add Task", command=self.add_task, width=15, **blue_btn_style).grid(row=0, column=0, padx=5, pady=5)
        tk.Button(btn_frame, text="Mark as Done", command=self.mark_completed, width=15, **brown_btn_style).grid(row=0, column=1, padx=5, pady=5)
        tk.Button(btn_frame, text="Delete Task", command=self.delete_task, width=15, **brown_btn_style).grid(row=1, column=0, padx=5, pady=5)
        tk.Button(btn_frame, text="Set Reminder", command=self.set_reminder, width=15, **blue_btn_style).grid(row=1, column=1, padx=5, pady=5)

        # Load tasks into Listbox
        self.load_into_listbox()

    # ------------------------------
    # Functions
    # ------------------------------
    def load_into_listbox(self):
        self.task_listbox.delete(0, tk.END)
        for task in self.tasks:
            status = "✔️" if task["completed"] else "❌"
            self.task_listbox.insert(tk.END, f"{task['task']} [{status}]")

    def add_task(self):
        task_text = self.entry.get().strip()
        if task_text:
            self.tasks.append({"task": task_text, "completed": False})
            save_tasks(self.tasks)
            self.entry.delete(0, tk.END)
            self.load_into_listbox()
        else:
            messagebox.showwarning("Warning", "Task cannot be empty!")

    def mark_completed(self):
        selected = self.task_listbox.curselection()
        if selected:
            index = selected[0]
            self.tasks[index]["completed"] = True
            save_tasks(self.tasks)
            self.load_into_listbox()
            messagebox.showinfo("Done", "✅ Task marked as done!")
        else:
            messagebox.showwarning("Warning", "Select a task to mark as done.")

    def delete_task(self):
        selected = self.task_listbox.curselection()
        if selected:
            index = selected[0]
            del self.tasks[index]
            save_tasks(self.tasks)
            self.load_into_listbox()
        else:
            messagebox.showwarning("Warning", "Select a task to delete.")

    def set_reminder(self):
        selected = self.task_listbox.curselection()
        if selected:
            index = selected[0]
            task = self.tasks[index]["task"]
            remind_time = simpledialog.askstring("Set Reminder", "Enter time (HH:MM, 24-hour):")
            if remind_time:
                try:
                    datetime.strptime(remind_time, "%H:%M")  # validate time
                    set_reminder_thread(task, remind_time)
                    messagebox.showinfo("Reminder Set", f"⏰ Reminder set for {remind_time}")
                except ValueError:
                    messagebox.showerror("Error", "Invalid time format. Use HH:MM (24-hour).")
        else:
            messagebox.showwarning("Warning", "Select a task to set a reminder.")

# ------------------------------
# Run App
# ------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = TodoApp(root)
    root.mainloop()
