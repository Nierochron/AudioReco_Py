import tkinter as tk
from tkinter import messagebox
import speech_recognition as sr
import subprocess
import threading
import queue
import shlex
import json
import os
from gui import ModernStyle, AppUI, COLORS


CONFIG_FILE = "assistant_config.json"


class SpeechRecognizer:
    def __init__(self):
        self.recorder = sr.Recognizer()
        self.language = "ru-RU"
        self.languages = {
            "ru": "ru-RU",
            "en": "en-US",
            "uk": "uk-UA",
            "de": "de-DE"
        }

    def set_language(self, language):
        lang_code = language.lower()
        if lang_code in self.languages:
            self.language = self.languages[lang_code]

    def recognize_speech(self, audio_data):
        try:
            text = self.recorder.recognize_google(audio_data, language=self.language)
            return text
        except sr.UnknownValueError:
            return ""
        except sr.RequestError:
            return ""


class SpeechRecognitionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Voice Assistant")
        self.root.geometry("1200x800")
        self.root.configure(bg=COLORS["bg_main"])
        
        ModernStyle.setup(root)
        
        self.recognizer = SpeechRecognizer()
        self.commands = {}
        self.listening = False
        self.initialized = False
        self.log_queue = queue.Queue()
        self.mic_name = None
        
        self.ui = AppUI(root, self)
        self._load_config()
        self._process_log_queue()

    def _save_config(self):
        data = {"commands": self.commands, "mic_name": self.mic_name}
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def _load_config(self):
        if not os.path.exists(CONFIG_FILE):
            return
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.commands = data.get("commands", {})
        self.mic_name = data.get("mic_name")
        for keyword, action in self.commands.items():
            self.ui.commands_listbox.insert(tk.END, f"{keyword} → {action}")

    def initialize_assistant(self):
        try:
            devices = sr.Microphone.list_microphone_names()
            if not devices:
                messagebox.showerror("Error", "No microphones found")
                return
            self.initialized = True
            messagebox.showinfo("Success", "Assistant initialized successfully")
            self.log("Assistant initialized successfully")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to initialize: {str(e)}")
            self.log(f"Initialization error: {str(e)}")

    def add_command(self):
        keyword = self.ui.keyword_entry.get().strip().lower()
        action = self.ui.action_entry.get().strip()
        if not keyword or not action:
            messagebox.showwarning("Warning", "Please fill in both fields")
            return
        self.commands[keyword] = action
        self.ui.commands_listbox.insert(tk.END, f"{keyword} → {action}")
        self.ui.keyword_entry.delete(0, tk.END)
        self.ui.action_entry.delete(0, tk.END)
        self._save_config()
        self.log(f"Command added: {keyword}")

    def delete_command(self):
        sel = self.ui.commands_listbox.curselection()
        if not sel:
            return
        item = self.ui.commands_listbox.get(sel)
        keyword = item.split(" → ")[0]
        if keyword in self.commands:
            del self.commands[keyword]
            self.ui.commands_listbox.delete(sel)
            self._save_config()
            self.log(f"Command deleted: {keyword}")

    def toggle_listening(self):
        if not self.initialized:
            messagebox.showwarning("Warning", "Initialize assistant first")
            return
        self.listening = not self.listening
        if self.listening:
            self.ui.listen_btn.config(text="Stop Listening")
            threading.Thread(target=self.listen_loop, daemon=True).start()
            self.log("Listening started")
        else:
            self.ui.listen_btn.config(text="Start Listening")
            self.log("Listening stopped")

    def listen_loop(self):
        self.recognizer.set_language(self.ui.lang_var.get())
        while self.listening:
            try:
                with sr.Microphone() as source:
                    audio = self.recognizer.recorder.listen(source, timeout=5)
                text = self.recognizer.recognize_speech(audio)
                if text:
                    self._append_live_text(text)
                    self.execute_command(text.lower())
            except Exception:
                pass

    def execute_command(self, text):
        for keyword, action in self.commands.items():
            if all(word in text for word in keyword.split()):
                subprocess.Popen(shlex.split(action))
                self.log(f"Executing: {action}")
                return

    def _append_live_text(self, text):
        self.ui.live_text.insert(tk.END, text + "\n")
        self.ui.live_text.see(tk.END)

    def log(self, message):
        self.log_queue.put(message)

    def _process_log_queue(self):
        try:
            while True:
                message = self.log_queue.get_nowait()
                self.ui.log_text.insert(tk.END, message + "\n")
                self.ui.log_text.see(tk.END)
        except queue.Empty:
            pass
        self.root.after(100, self._process_log_queue)


if __name__ == "__main__":
    root = tk.Tk()
    app = SpeechRecognitionApp(root)
    root.mainloop()