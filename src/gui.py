import tkinter as tk
from tkinter import ttk

COLORS = {
    "bg_main": "#ffffff",
    "bg_secondary": "#f8fafc",
    "bg_card": "#f1f5f9",
    "bg_hover": "#e2e8f0",
    "accent": "#3b82f6",
    "accent_hover": "#2563eb",
    "accent_light": "#dbeafe",
    "text_primary": "#1e293b",
    "text_secondary": "#64748b",
    "text_muted": "#94a3b8",
    "border": "#e2e8f0",
    "success": "#10b981",
    "error": "#ef4444"
}

class ModernStyle:
    @staticmethod
    def setup(root):
        style = ttk.Style()
        style.theme_use("clam")
        
        default_font = ("Segoe UI Variable", 10)
        bold_font = ("Segoe UI Variable", 10, "bold")
        title_font = ("Segoe UI Variable", 28, "bold")
        label_font = ("Segoe UI Variable", 11, "bold")
        
        style.configure("TFrame", background=COLORS["bg_main"])
        style.configure("Card.TFrame", background=COLORS["bg_card"], relief="flat")
        
        style.configure("TLabel", background=COLORS["bg_main"], foreground=COLORS["text_primary"], font=default_font)
        style.configure("Title.TLabel", background=COLORS["bg_main"], foreground=COLORS["text_primary"], font=title_font)
        style.configure("Card.TLabel", background=COLORS["bg_card"], foreground=COLORS["text_primary"], font=label_font)
        style.configure("Secondary.TLabel", background=COLORS["bg_main"], foreground=COLORS["text_secondary"], font=default_font)
        
        style.configure("Modern.TButton",
                        background=COLORS["accent"],
                        foreground="white",
                        borderwidth=0,
                        focusthickness=0,
                        padding=10,
                        font=bold_font,
                        relief="flat")
        
        style.map("Modern.TButton",
                  background=[("active", COLORS["accent_hover"]), ("pressed", COLORS["accent_hover"])],
                  foreground=[("active", "white")])
        
        style.configure("Modern.TEntry",
                        fieldbackground=COLORS["bg_secondary"],
                        foreground=COLORS["text_primary"],
                        borderwidth=1,
                        relief="solid",
                        padding=10,
                        font=default_font,
                        lightcolor=COLORS["border"],
                        darkcolor=COLORS["border"])
        
        style.configure("Modern.TCombobox",
                        fieldbackground=COLORS["bg_secondary"],
                        foreground=COLORS["text_primary"],
                        padding=8,
                        arrowcolor=COLORS["accent"])


class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command=None, width=120, height=40, radius=8, **kwargs):
        super().__init__(parent, width=width, height=height, bg=COLORS["bg_main"], 
                        highlightthickness=0, bd=0)
        self.command = command
        self.text = text
        self.radius = radius
        self.bg_color = COLORS["accent"]
        self.hover_color = COLORS["accent_hover"]
        self.current_color = self.bg_color
        
        self.bind("<Button-1>", self._on_click)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        
        self.draw()
    
    def draw(self):
        self.delete("all")
        self.create_rounded_rectangle(0, 0, self.winfo_width(), self.winfo_height(),
                                     radius=self.radius, fill=self.current_color, outline=self.current_color)
        self.create_text(self.winfo_width()//2, self.winfo_height()//2, text=self.text,
                        fill="white", font=("Segoe UI Variable", 10, "bold"))
    
    def create_rounded_rectangle(self, x1, y1, x2, y2, radius=20, **kwargs):
        points = [
            x1+radius, y1,
            x1+radius, y1,
            x2-radius, y1,
            x2-radius, y1,
            x2, y1,
            x2, y1+radius,
            x2, y1+radius,
            x2, y2-radius,
            x2, y2-radius,
            x2, y2,
            x2-radius, y2,
            x2-radius, y2,
            x1+radius, y2,
            x1+radius, y2,
            x1, y2,
            x1, y2-radius,
            x1, y2-radius,
            x1, y1+radius,
            x1, y1+radius,
            x1, y1
        ]
        return self.create_polygon(points, **kwargs, smooth=True)
    
    def _on_enter(self, event):
        self.current_color = self.hover_color
        self.draw()
    
    def _on_leave(self, event):
        self.current_color = self.bg_color
        self.draw()
    
    def _on_click(self, event):
        if self.command:
            self.command()


class ModernCard(tk.Frame):
    def __init__(self, parent, **kwargs):
        super().__init__(parent, bg=COLORS["bg_card"], highlightbackground=COLORS["border"],
                        highlightthickness=1, bd=0, **kwargs)
        self.config(relief="flat")


def create_section_label(parent, text):
    label = ttk.Label(parent, text=text, style="Card.TLabel")
    label.pack(anchor="w", pady=(15, 8))
    return label


def create_input_field(parent, label_text):
    frame = tk.Frame(parent, bg=COLORS["bg_card"])
    frame.pack(fill="x", pady=8)
    
    label = ttk.Label(frame, text=label_text, style="Card.TLabel")
    label.pack(anchor="w", pady=(0, 5))
    
    entry = ttk.Entry(frame, style="Modern.TEntry")
    entry.pack(fill="x")
    
    return entry


class AppUI:
    def __init__(self, root, app):
        self.root = root
        self.app = app
        self.listen_btn = None
        self.live_text = None
        self.log_text = None
        self.keyword_entry = None
        self.action_entry = None
        self.commands_listbox = None
        self.lang_var = tk.StringVar(value="ru")
        
        self._build_menu()
        self._build_ui()
    
    def _build_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Hide to Tray", command=self.app.hide_to_tray)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
    
    def _build_ui(self):
        container = tk.Frame(self.root, bg=COLORS["bg_main"])
        container.pack(fill="both", expand=True, padx=30, pady=30)
        
        header = tk.Frame(container, bg=COLORS["bg_main"])
        header.pack(fill="x", pady=(0, 20))
        
        title = ttk.Label(header, text="Voice Assistant", style="Title.TLabel")
        title.pack(anchor="w")
        
        subtitle = ttk.Label(header, text="Voice assistant made by GitHub/Nierochron (demo)", style="Secondary.TLabel")
        subtitle.pack(anchor="w", pady=(5, 0))
        
        content = tk.Frame(container, bg=COLORS["bg_main"])
        content.pack(fill="both", expand=True)
        
        top_section = tk.Frame(content, bg=COLORS["bg_main"])
        top_section.pack(fill="x", pady=(0, 20))
        
        self._build_settings_card(top_section)
        
        middle_section = tk.Frame(content, bg=COLORS["bg_main"])
        middle_section.pack(fill="both", expand=True)
        
        left_panel = tk.Frame(middle_section, bg=COLORS["bg_main"])
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 20))
        
        self._build_live_speech_card(left_panel)
        
        right_panel = tk.Frame(middle_section, bg=COLORS["bg_main"])
        right_panel.pack(side="right", fill="both", expand=True)
        
        self._build_commands_card(right_panel)
        
        self._build_log_card(container) 
    
    def _build_settings_card(self, parent):
        settings_card = ModernCard(parent)
        settings_card.pack(fill="x")
        
        settings_inner = tk.Frame(settings_card, bg=COLORS["bg_card"])
        settings_inner.pack(fill="x", padx=20, pady=20)
        
        ttk.Label(settings_inner, text="Settings", style="Card.TLabel").pack(anchor="w", pady=(0, 15))
        
        lang_frame = tk.Frame(settings_inner, bg=COLORS["bg_card"])
        lang_frame.pack(fill="x", pady=8)
        ttk.Label(lang_frame, text="Language", style="Card.TLabel").pack(anchor="w", pady=(0, 5))
        ttk.Combobox(lang_frame, textvariable=self.lang_var, values=["ru", "en", "uk", "de"],
                     state="readonly", width=15, style="Modern.TCombobox").pack(fill="x")
        
        btn_frame = tk.Frame(settings_inner, bg=COLORS["bg_card"])
        btn_frame.pack(fill="x", pady=(15, 0))
        
        init_btn = ttk.Button(btn_frame, text="Initialize", style="Modern.TButton",
                   command=self.app.initialize_assistant)
        init_btn.pack(side="left", padx=5)
        
        self.listen_btn = ttk.Button(btn_frame, text="Start Listening", style="Modern.TButton",
                   command=self.app.toggle_listening)
        self.listen_btn.pack(side="left", padx=5)
    
    def _build_live_speech_card(self, parent):
        live_card = ModernCard(parent)
        live_card.pack(fill="both", expand=True)
        
        live_inner = tk.Frame(live_card, bg=COLORS["bg_card"])
        live_inner.pack(fill="both", expand=True, padx=20, pady=20)
        
        create_section_label(live_inner, "Live Speech Recognition")
        
        self.live_text = tk.Text(live_inner, height=12, bg=COLORS["bg_secondary"],
                                fg=COLORS["text_primary"], insertbackground=COLORS["accent"],
                                relief="solid", bd=1, font=("Consolas", 11), wrap="word")
        self.live_text.pack(fill="both", expand=True)
    
    def _build_commands_card(self, parent):
        commands_card = ModernCard(parent)
        commands_card.pack(fill="both", expand=True)
        
        commands_inner = tk.Frame(commands_card, bg=COLORS["bg_card"])
        commands_inner.pack(fill="both", expand=True, padx=20, pady=20)
        
        create_section_label(commands_inner, "Voice Commands")
        
        self.keyword_entry = create_input_field(commands_inner, "Keyword")
        self.action_entry = create_input_field(commands_inner, "Action")
        
        btn_frame_cmd = tk.Frame(commands_inner, bg=COLORS["bg_card"])
        btn_frame_cmd.pack(fill="x", pady=10)
        
        ttk.Button(btn_frame_cmd, text="Add Command", style="Modern.TButton",
                   command=self.app.add_command).pack(fill="x")
        
        self.commands_listbox = tk.Listbox(commands_inner, bg=COLORS["bg_secondary"],
                                          fg=COLORS["text_primary"], relief="solid", bd=1,
                                          highlightthickness=0, font=("Segoe UI Variable", 10),
                                          height=12)
        self.commands_listbox.pack(fill="both", expand=True, pady=(10, 10))
        
        ttk.Button(btn_frame_cmd, text="Delete Selected", style="Modern.TButton",
                   command=self.app.delete_command).pack(fill="x", pady=(0, 0))
    
    def _build_log_card(self, parent):
        log_card = ModernCard(parent)
        log_card.pack(fill="x", pady=(20, 0))
        
        log_inner = tk.Frame(log_card, bg=COLORS["bg_card"])
        log_inner.pack(fill="both", padx=20, pady=20)
        
        create_section_label(log_inner, "System Log")
        
        self.log_text = tk.Text(log_inner, height=6, bg=COLORS["bg_secondary"], fg=COLORS["text_secondary"],
                               insertbackground=COLORS["accent"], relief="solid", bd=1,
                               font=("Consolas", 9), wrap="word")
        self.log_text.pack(fill="both")