"""Главное окно GUI — Tkinter + тёмная тема."""
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog
import threading, asyncio, datetime
from core.logger import get_logger
from core.events import bus
from core import security

log = get_logger("lyuba.gui")

BG        = "#1a1a2e"
BG2       = "#16213e"
BG3       = "#0f3460"
ACCENT    = "#7f77dd"
ACCENT2   = "#5dcaa5"
TEXT      = "#e0e0e0"
TEXT2     = "#a0a0b0"
RED       = "#e24b4a"
GREEN     = "#97c459"
FONT      = ("Segoe UI", 10)
FONT_BOLD = ("Segoe UI", 10, "bold")
FONT_BIG  = ("Segoe UI", 13, "bold")

class LyubaGUI:
    def __init__(self, assistant):
        self.assistant = assistant
        self.name = assistant.name
        self._loop = asyncio.new_event_loop()
        self._voice_active = False

        self.root = tk.Tk()
        self.root.title(f"{self.name} — AI Ассистент")
        self.root.configure(bg=BG)
        w = assistant.config.get("gui", "width") or 960
        h = assistant.config.get("gui", "height") or 680
        self.root.geometry(f"{w}x{h}")
        self.root.minsize(800, 500)

        security.set_confirm_callback(self._confirm_dialog)
        bus.on("response_ready", self._on_response)
        bus.on("stats_updated", self._on_stats)

        self._build_ui()
        self._start_async_loop()
        log.info("GUI запущен")

    def _build_ui(self):
        # Заголовок
        header = tk.Frame(self.root, bg=BG3, height=54)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(header, text=f"✦ {self.name}", font=("Segoe UI", 16, "bold"),
                 bg=BG3, fg=ACCENT).pack(side="left", padx=18, pady=10)
        tk.Label(header, text="AI Ассистент для Windows",
                 font=FONT, bg=BG3, fg=TEXT2).pack(side="left", padx=4)

        # Статусная строка справа
        self.status_var = tk.StringVar(value="● Готова")
        tk.Label(header, textvariable=self.status_var, font=FONT,
                 bg=BG3, fg=ACCENT2).pack(side="right", padx=18)

        # Кнопки режима
        modes_frame = tk.Frame(header, bg=BG3)
        modes_frame.pack(side="right", padx=10)
        for mode in ["assistant", "silent", "auto"]:
            tk.Button(modes_frame, text=mode, font=("Segoe UI", 8),
                      bg=BG2, fg=TEXT2, relief="flat", bd=0, padx=6,
                      command=lambda m=mode: self._set_mode(m)).pack(side="left", padx=2)

        # Основная область
        paned = tk.PanedWindow(self.root, orient="horizontal", bg=BG, sashwidth=4, sashrelief="flat")
        paned.pack(fill="both", expand=True, padx=0, pady=0)

        # Левая панель — чат
        left = tk.Frame(paned, bg=BG)
        paned.add(left, minsize=500)

        # Область чата
        self.chat = scrolledtext.ScrolledText(
            left, wrap="word", font=FONT,
            bg=BG2, fg=TEXT, insertbackground=TEXT,
            selectbackground=BG3, relief="flat", bd=0,
            state="disabled", padx=12, pady=8
        )
        self.chat.pack(fill="both", expand=True, padx=8, pady=(8, 4))
        self.chat.tag_config("user",    foreground=ACCENT2, font=FONT_BOLD)
        self.chat.tag_config("lyuba",   foreground=ACCENT,  font=FONT_BOLD)
        self.chat.tag_config("system",  foreground=TEXT2,   font=("Segoe UI", 9))
        self.chat.tag_config("error",   foreground=RED,     font=FONT)

        # Поле ввода
        input_frame = tk.Frame(left, bg=BG, pady=6)
        input_frame.pack(fill="x", padx=8, pady=(0, 8))

        self.input_var = tk.StringVar()
        self.input_entry = tk.Entry(
            input_frame, textvariable=self.input_var,
            font=FONT, bg=BG2, fg=TEXT, insertbackground=TEXT,
            relief="flat", bd=0
        )
        self.input_entry.pack(side="left", fill="x", expand=True,
                              ipady=8, ipadx=10)
        self.input_entry.bind("<Return>", self._send_text)

        self.btn_send = tk.Button(
            input_frame, text="Отправить", font=FONT_BOLD,
            bg=ACCENT, fg="#fff", relief="flat", bd=0,
            padx=16, pady=6, cursor="hand2",
            command=self._send_text
        )
        self.btn_send.pack(side="left", padx=(6, 0))

        self.btn_voice = tk.Button(
            input_frame, text="🎤", font=("Segoe UI", 14),
            bg=BG3, fg=TEXT, relief="flat", bd=0,
            padx=10, pady=4, cursor="hand2",
            command=self._toggle_voice
        )
        self.btn_voice.pack(side="left", padx=(4, 0))

        # Правая панель — инфо
        right = tk.Frame(paned, bg=BG, width=260)
        paned.add(right, minsize=220)

        # Мониторинг
        mon_frame = tk.LabelFrame(right, text=" Система ", font=FONT,
                                   bg=BG, fg=TEXT2, bd=1, relief="groove")
        mon_frame.pack(fill="x", padx=8, pady=8)
        self.cpu_var  = tk.StringVar(value="CPU: —")
        self.ram_var  = tk.StringVar(value="RAM: —")
        self.disk_var = tk.StringVar(value="Диск: —")
        for var in [self.cpu_var, self.ram_var, self.disk_var]:
            tk.Label(mon_frame, textvariable=var, font=FONT, bg=BG, fg=TEXT2).pack(anchor="w", padx=8, pady=2)

        # Быстрые команды
        quick_frame = tk.LabelFrame(right, text=" Быстрые команды ", font=FONT,
                                     bg=BG, fg=TEXT2, bd=1, relief="groove")
        quick_frame.pack(fill="x", padx=8, pady=4)
        quick_cmds = [
            ("Статус системы",      "покажи систему"),
            ("Скриншот",            "сделай скриншот"),
            ("История действий",    "история действий"),
            ("Список плагинов",     "покажи плагины"),
        ]
        for label, cmd in quick_cmds:
            tk.Button(quick_frame, text=label, font=("Segoe UI", 9),
                      bg=BG2, fg=TEXT, relief="flat", bd=0,
                      anchor="w", padx=8, pady=3, cursor="hand2",
                      command=lambda c=cmd: self._quick_cmd(c)).pack(fill="x", padx=4, pady=1)

        # История
        hist_frame = tk.LabelFrame(right, text=" Последние действия ", font=FONT,
                                    bg=BG, fg=TEXT2, bd=1, relief="groove")
        hist_frame.pack(fill="both", expand=True, padx=8, pady=4)
        self.history_list = tk.Listbox(
            hist_frame, font=("Segoe UI", 8),
            bg=BG2, fg=TEXT2, relief="flat", bd=0,
            selectbackground=BG3, activestyle="none"
        )
        self.history_list.pack(fill="both", expand=True, padx=4, pady=4)

        # Нижняя строка
        bottom = tk.Frame(self.root, bg=BG3, height=26)
        bottom.pack(fill="x", side="bottom")
        bottom.pack_propagate(False)
        self.bottom_var = tk.StringVar(value="Готова к работе")
        tk.Label(bottom, textvariable=self.bottom_var, font=("Segoe UI", 8),
                 bg=BG3, fg=TEXT2).pack(side="left", padx=12)

        self._add_chat_message("system", f"Привет! Я {self.name}. Как могу помочь?")

    def _add_chat_message(self, role: str, text: str):
        self.chat.configure(state="normal")
        ts = datetime.datetime.now().strftime("%H:%M")
        if role == "user":
            self.chat.insert("end", f"\n[{ts}] Вы: ", "user")
        elif role == "lyuba":
            self.chat.insert("end", f"\n[{ts}] {self.name}: ", "lyuba")
        else:
            self.chat.insert("end", f"\n[{ts}] ", "system")
        self.chat.insert("end", text + "\n")
        self.chat.configure(state="disabled")
        self.chat.see("end")
        self.history_list.insert("end", f"{ts} {text[:45]}")
        if self.history_list.size() > 50:
            self.history_list.delete(0)

    def _send_text(self, event=None):
        text = self.input_var.get().strip()
        if not text:
            return
        self.input_var.set("")
        self._add_chat_message("user", text)
        self.status_var.set("● Думаю...")
        threading.Thread(target=self._process, args=(text,), daemon=True).start()

    def _process(self, text: str):
        future = asyncio.run_coroutine_threadsafe(
            self.assistant.process_text(text), self._loop
        )
        try:
            response = future.result(timeout=60)
            self.root.after(0, self._add_chat_message, "lyuba", response)
            self.root.after(0, self.status_var.set, "● Готова")
            # TTS
            threading.Thread(target=self.assistant.get("tts").speak,
                             args=(response,), daemon=True).start()
        except Exception as e:
            self.root.after(0, self._add_chat_message, "error", f"Ошибка: {e}")
            self.root.after(0, self.status_var.set, "● Ошибка")

    def _toggle_voice(self):
        if not self._voice_active:
            self._voice_active = True
            self.btn_voice.configure(bg=RED)
            self.status_var.set("● Слушаю...")
            threading.Thread(target=self._listen_voice, daemon=True).start()
        else:
            self._voice_active = False
            self.btn_voice.configure(bg=BG3)
            self.status_var.set("● Готова")

    def _listen_voice(self):
        text = self.assistant.get("stt").listen_once()
        self._voice_active = False
        self.root.after(0, self.btn_voice.configure, {"bg": BG3})
        if text:
            self.root.after(0, self.input_var.set, text)
            self.root.after(0, self._send_text)
        else:
            self.root.after(0, self.status_var.set, "● Не услышала")

    def _quick_cmd(self, cmd: str):
        self.input_var.set(cmd)
        self._send_text()

    def _set_mode(self, mode: str):
        self.assistant.config.set(mode, "modes", "current")
        self._add_chat_message("system", f"Режим: {mode}")
        self.bottom_var.set(f"Режим: {mode}")

    def _on_response(self, **kwargs):
        pass  # уже обработано в _process

    def _on_stats(self, stats: dict = None, **kwargs):
        if stats:
            self.root.after(0, self.cpu_var.set,  f"CPU: {stats.get('cpu', 0)}%")
            self.root.after(0, self.ram_var.set,  f"RAM: {stats.get('ram_pct', 0)}%")
            self.root.after(0, self.disk_var.set, f"Диск: {stats.get('disk_pct', 0)}%")

    def _confirm_dialog(self, message: str) -> bool:
        return messagebox.askyesno("Подтверждение", message, parent=self.root)

    def _start_async_loop(self):
        def run():
            asyncio.set_event_loop(self._loop)
            self._loop.run_forever()
        threading.Thread(target=run, daemon=True).start()

    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.mainloop()

    def _on_close(self):
        self.assistant.stop()
        self._loop.call_soon_threadsafe(self._loop.stop)
        self.root.destroy()
