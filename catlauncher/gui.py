from __future__ import annotations

import os
import queue
import threading
import tkinter as tk
from tkinter import messagebox, ttk
from pathlib import Path

try:
    import minecraft_launcher_lib
except ImportError:
    minecraft_launcher_lib = None


BG = "#0a0f18"
PANEL = "#111a27"
PANEL_ALT = "#1a2838"
TEXT = "#edf4fb"
MUTED = "#91a2b5"
ACCENT = "#38bdf8"
ACCENT_HOVER = "#7dd3fc"
GREEN = "#4ade80"
BORDER = "#243548"


class CatLauncherApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("CatLauncher")
        self.geometry("1240x780")
        self.minsize(1020, 680)
        self.configure(bg=BG)

        self.minecraft_dir = Path(minecraft_launcher_lib.utils.get_minecraft_directory()) if minecraft_launcher_lib else (Path.home() / ".minecraft")
        self.versions: list[dict] = []
        self.filtered_versions: list[dict] = []
        self.installed_ids: set[str] = set()
        self.selected_version: dict | None = None
        self.category = "all"
        self.events: queue.Queue = queue.Queue()
        self.busy = False

        self.search_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Готов к работе")
        self.version_count_var = tk.StringVar(value="Загрузка каталога…")

        self._setup_style()
        self._build_ui()
        self.after(120, self._poll_events)
        self._load_catalog()

    def _setup_style(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "Cat.Vertical.TScrollbar",
            background=PANEL_ALT,
            troughcolor=BG,
            bordercolor=BG,
            arrowcolor=MUTED,
        )
        style.configure(
            "Cat.Horizontal.TProgressbar",
            troughcolor="#202d45",
            background=ACCENT,
            bordercolor="#202d45",
            lightcolor=ACCENT,
            darkcolor=ACCENT,
        )

    def _label(self, parent, text, size=10, color=TEXT, weight="normal"):
        return tk.Label(
            parent, text=text, bg=parent.cget("bg"), fg=color,
            font=("Segoe UI", size, weight), anchor="w"
        )

    def _button(self, parent, text, command, primary=False, width=None):
        bg = ACCENT if primary else PANEL_ALT
        active = ACCENT_HOVER if primary else "#22314d"
        return tk.Button(
            parent, text=text, command=command, width=width,
            bg=bg, fg="white" if primary else TEXT,
            activebackground=active, activeforeground="white",
            relief="flat", bd=0, cursor="hand2",
            font=("Segoe UI", 10, "bold"), padx=16, pady=10,
        )

    def _build_ui(self) -> None:
        root = tk.Frame(self, bg=BG)
        root.pack(fill="both", expand=True)

        sidebar = tk.Frame(root, bg="#0d1622", width=210, padx=20, pady=24)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        brand = tk.Frame(sidebar, bg="#0d1622")
        brand.pack(fill="x", pady=(0, 42))
        tk.Label(brand, text="CAT", bg="#0d1622", fg=ACCENT,
                 font=("Segoe UI", 24, "bold")).pack(side="left")
        tk.Label(brand, text="LAUNCHER", bg="#0d1622", fg=TEXT,
                 font=("Segoe UI", 14, "bold")).pack(side="left", padx=(6, 0))

        self._label(sidebar, "БИБЛИОТЕКА", 9, MUTED, "bold").pack(fill="x", pady=(0, 12))
        self._nav_item(sidebar, "▦", "Версии Minecraft", True)

        bottom = tk.Frame(sidebar, bg="#0d1622")
        bottom.pack(side="bottom", fill="x")
        tk.Frame(bottom, bg=BORDER, height=1).pack(fill="x", pady=(0, 14))
        self._label(bottom, "CATLAUNCHER", 9, MUTED, "bold").pack(anchor="w")
        self._label(bottom, "Windows • Java Edition", 9, MUTED).pack(anchor="w", pady=(4, 0))

        content = tk.Frame(root, bg=BG, padx=34, pady=30)
        content.pack(side="left", fill="both", expand=True)

        top = tk.Frame(content, bg=BG)
        top.pack(fill="x")
        title_area = tk.Frame(top, bg=BG)
        title_area.pack(side="left", fill="x", expand=True)
        self._label(title_area, "Minecraft", 28, TEXT, "bold").pack(anchor="w")
        self._label(title_area, "Управляй версиями игры в одном месте.", 11, MUTED).pack(anchor="w", pady=(6, 0))
        self._button(top, "↻  Обновить каталог", self._load_catalog).pack(side="right", anchor="center")

        hero = tk.Frame(content, bg=PANEL, padx=26, pady=22,
                        highlightthickness=1, highlightbackground=BORDER)
        hero.pack(fill="x", pady=(22, 18))
        hero_left = tk.Frame(hero, bg=PANEL)
        hero_left.pack(side="left", fill="x", expand=True)
        self._label(hero_left, "ОФИЦИАЛЬНЫЙ КАТАЛОГ MOJANG", 9, ACCENT, "bold").pack(anchor="w")
        self._label(hero_left, "Любая версия. В пару кликов.", 19, TEXT, "bold").pack(anchor="w", pady=(8, 5))
        self._label(hero_left, "Находи релизы, снапшоты и архивные версии Minecraft.", 10, MUTED).pack(anchor="w")
        self._label(hero, "MINECRAFT", 17, ACCENT, "bold").pack(side="right", padx=12)

        toolbar = tk.Frame(content, bg=BG)
        toolbar.pack(fill="x", pady=(0, 16))
        search = tk.Entry(
            toolbar, textvariable=self.search_var, bg=PANEL, fg=TEXT,
            insertbackground=TEXT, relief="flat", bd=0,
            font=("Segoe UI", 11), highlightthickness=1,
            highlightbackground=BORDER, highlightcolor=ACCENT,
        )
        search.pack(side="left", fill="x", expand=True, ipady=11, padx=(0, 14))
        search.insert(0, "Поиск версии: например 1.20.4")
        search.bind("<FocusIn>", self._clear_search_hint)
        search.bind("<KeyRelease>", lambda _event: self._apply_filter())

        filters = tk.Frame(toolbar, bg=BG)
        filters.pack(side="right")
        for key, label in (("all", "Все"), ("release", "Релизы"), ("snapshot", "Снапшоты"), ("beta", "Beta"), ("alpha", "Alpha")):
            self._filter_button(filters, key, label)

        body = tk.Frame(content, bg=BG)
        body.pack(fill="both", expand=True)

        list_panel = tk.Frame(body, bg=PANEL, padx=18, pady=18,
                              highlightthickness=1, highlightbackground=BORDER)
        list_panel.pack(side="left", fill="both", expand=True)
        list_header = tk.Frame(list_panel, bg=PANEL)
        list_header.pack(fill="x", pady=(0, 10))
        self._label(list_header, "ДОСТУПНЫЕ ВЕРСИИ", 9, MUTED, "bold").pack(side="left")
        tk.Label(list_header, textvariable=self.version_count_var, bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="right")

        list_wrap = tk.Frame(list_panel, bg=PANEL)
        list_wrap.pack(fill="both", expand=True)
        self.version_list = tk.Listbox(
            list_wrap, bg=PANEL, fg=TEXT, selectbackground="#16445c",
            selectforeground="white", activestyle="none", relief="flat",
            bd=0, font=("Segoe UI", 11), highlightthickness=0,
            exportselection=False,
        )
        scroll = ttk.Scrollbar(list_wrap, orient="vertical", command=self.version_list.yview,
                               style="Cat.Vertical.TScrollbar")
        self.version_list.configure(yscrollcommand=scroll.set)
        self.version_list.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.version_list.bind("<<ListboxSelect>>", self._on_select)

        details = tk.Frame(body, bg=PANEL, width=310, padx=22, pady=22,
                           highlightthickness=1, highlightbackground=BORDER)
        details.pack(side="right", fill="y", padx=(16, 0))
        details.pack_propagate(False)
        self._label(details, "ВЫБРАННАЯ ВЕРСИЯ", 9, MUTED, "bold").pack(anchor="w")
        self.detail_version = self._label(details, "Выбери версию", 25, TEXT, "bold")
        self.detail_version.pack(anchor="w", pady=(14, 4))
        self.detail_type = self._label(details, "Каталог ещё загружается", 10, MUTED)
        self.detail_type.pack(anchor="w")
        tk.Frame(details, bg=BORDER, height=1).pack(fill="x", pady=18)
        self.detail_state = self._label(details, "Статус: —", 10, MUTED)
        self.detail_state.pack(anchor="w")
        self._label(details, "ПАПКА ИГРЫ", 9, MUTED, "bold").pack(anchor="w", pady=(24, 7))
        self._label(details, str(self.minecraft_dir), 9, MUTED).pack(anchor="w")
        self.install_button = self._button(details, "Установить версию", self._install_selected, True)
        self.install_button.pack(fill="x", pady=(24, 8))
        self.launch_button = self._button(details, "Запустить", self._launch_info)
        self.launch_button.pack(fill="x")
        self.launch_button.configure(state="disabled")
        self._label(details, "Запуск станет доступен после подключения безопасной авторизации Microsoft.", 9, MUTED).pack(anchor="w", pady=(14, 0))

        footer = tk.Frame(content, bg=BG)
        footer.pack(fill="x", pady=(14, 0))
        self._label(footer, "●", 9, GREEN, "bold").pack(side="left")
        tk.Label(footer, textvariable=self.status_var, bg=BG, fg=MUTED,
                 font=("Segoe UI", 9)).pack(side="left", padx=(7, 0))
        self.progress = ttk.Progressbar(footer, style="Cat.Horizontal.TProgressbar",
                                        mode="determinate", length=190, maximum=100)
        self.progress.pack(side="right")

    def _nav_item(self, parent, icon, text, active):
        bg = "#123047" if active else "#0d1622"
        fg = ACCENT if active else MUTED
        item = tk.Frame(parent, bg=bg, padx=12, pady=12)
        item.pack(fill="x", pady=3)
        tk.Label(item, text=icon, bg=bg, fg=fg, font=("Segoe UI", 12)).pack(side="left")
        tk.Label(item, text=text, bg=bg, fg=TEXT if active else MUTED,
                 font=("Segoe UI", 10, "bold" if active else "normal")).pack(side="left", padx=(10, 0))

    def _filter_button(self, parent, key, label):
        button = tk.Button(parent, text=label, command=lambda: self._set_category(key),
                           bg=ACCENT if key == self.category else PANEL,
                           fg="white" if key == self.category else MUTED,
                           activebackground=ACCENT_HOVER, activeforeground="white",
                           relief="flat", bd=0, padx=10, pady=9,
                           font=("Segoe UI", 9, "bold"), cursor="hand2")
        button.pack(side="left", padx=(5, 0))
        if not hasattr(self, "filter_buttons"):
            self.filter_buttons = {}
        self.filter_buttons[key] = button

    def _set_category(self, category):
        self.category = category
        for key, button in self.filter_buttons.items():
            button.configure(bg=ACCENT if key == category else PANEL,
                             fg="white" if key == category else MUTED)
        self._apply_filter()

    def _clear_search_hint(self, _event):
        if self.search_var.get().startswith("Поиск версии:"):
            self.search_var.set("")

    def _load_catalog(self):
        if minecraft_launcher_lib is None:
            messagebox.showerror(
                "Не установлена библиотека",
                "Не найдена minecraft-launcher-lib. Переустанови CatLauncher или собери EXE из актуального workflow."
            )
            return
        if self.busy:
            return
        self.busy = True
        self.status_var.set("Получаем каталог Mojang…")
        self.version_count_var.set("Загрузка…")

        def worker():
            try:
                versions = minecraft_launcher_lib.utils.get_version_list()
                installed = minecraft_launcher_lib.utils.get_installed_versions(str(self.minecraft_dir))
                self.events.put(("catalog", versions, {item["id"] for item in installed}))
            except Exception as exc:
                self.events.put(("error", f"Не удалось получить каталог версий: {exc}"))
        threading.Thread(target=worker, daemon=True).start()

    def _apply_filter(self):
        query = self.search_var.get().strip().lower()
        if query.startswith("поиск версии:"):
            query = ""
        self.filtered_versions = [
            version for version in self.versions
            if (self.category == "all" or version.get("type") == self.category
                or (self.category == "beta" and version.get("type") == "old_beta")
                or (self.category == "alpha" and version.get("type") == "old_alpha"))
            and (not query or query in version.get("id", "").lower())
        ]
        self.version_list.delete(0, tk.END)
        for version in self.filtered_versions:
            version_id = version.get("id", "Unknown")
            kind = version.get("type", "custom")
            marker = "  ✓" if version_id in self.installed_ids else ""
            self.version_list.insert(tk.END, f"  {version_id}     {kind.upper()}{marker}")
        self.version_count_var.set(f"{len(self.filtered_versions)} версий")
        if not self.filtered_versions:
            self._clear_details()

    def _clear_details(self):
        self.selected_version = None
        self.detail_version.configure(text="Ничего не найдено")
        self.detail_type.configure(text="Измени поиск или фильтр")
        self.detail_state.configure(text="Статус: —")
        self.install_button.configure(state="disabled")

    def _on_select(self, _event=None):
        selection = self.version_list.curselection()
        if not selection:
            return
        self.selected_version = self.filtered_versions[selection[0]]
        version_id = self.selected_version.get("id", "—")
        kind = self.selected_version.get("type", "unknown")
        installed = version_id in self.installed_ids
        labels = {
            "release": "Стабильный релиз",
            "snapshot": "Тестовая версия (Snapshot)",
            "old_beta": "Старая Beta",
            "old_alpha": "Старая Alpha",
            "beta": "Beta",
            "alpha": "Alpha",
        }
        self.detail_version.configure(text=version_id)
        self.detail_type.configure(text=labels.get(kind, kind.title()))
        self.detail_state.configure(text="Статус: Установлена" if installed else "Статус: Не установлена",
                                    fg=GREEN if installed else MUTED)
        self.install_button.configure(text="Переустановить" if installed else "Установить версию",
                                      state="normal" if not self.busy else "disabled")

    def _install_selected(self):
        if not self.selected_version or self.busy:
            return
        version_id = self.selected_version["id"]
        self.busy = True
        self.install_button.configure(state="disabled")
        self.status_var.set(f"Подготовка Minecraft {version_id}…")
        self.progress.configure(value=0)

        def set_status(value):
            self.events.put(("status", str(value)))

        def set_progress(value):
            self.events.put(("progress", float(value)))

        def set_max(value):
            self.events.put(("maximum", float(value)))

        callback = {"setStatus": set_status, "setProgress": set_progress, "setMax": set_max}

        def worker():
            try:
                minecraft_launcher_lib.install.install_minecraft_version(
                    version_id, str(self.minecraft_dir), callback=callback
                )
                self.events.put(("installed", version_id))
            except Exception as exc:
                self.events.put(("error", f"Ошибка установки {version_id}: {exc}"))
        threading.Thread(target=worker, daemon=True).start()

    def _launch_info(self):
        messagebox.showinfo("CatLauncher", "Для безопасного запуска официальной версии нужно подключить вход через Microsoft и проверить владение Minecraft.")

    def _poll_events(self):
        try:
            while True:
                event = self.events.get_nowait()
                kind = event[0]
                if kind == "catalog":
                    self.versions = event[1]
                    self.installed_ids = event[2]
                    self.busy = False
                    self.status_var.set("Каталог Mojang загружен")
                    self._apply_filter()
                elif kind == "status":
                    self.status_var.set(event[1])
                elif kind == "progress":
                    self.progress.configure(value=max(0, min(100, event[1])))
                elif kind == "maximum":
                    self.progress.configure(maximum=max(1, event[1]))
                elif kind == "installed":
                    version_id = event[1]
                    self.installed_ids.add(version_id)
                    self.busy = False
                    self.status_var.set(f"Minecraft {version_id} установлен")
                    self._apply_filter()
                    self._on_select()
                    messagebox.showinfo("Готово", f"Minecraft {version_id} успешно установлен.")
                elif kind == "error":
                    self.busy = False
                    self.status_var.set("Возникла ошибка")
                    if self.selected_version:
                        self.install_button.configure(state="normal")
                    messagebox.showerror("CatLauncher", event[1])
        except queue.Empty:
            pass
        self.after(120, self._poll_events)


def main() -> None:
    app = CatLauncherApp()
    app.mainloop()
