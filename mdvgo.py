#!/usr/bin/env python3
"""MD Viewer Go (MDVGO) — a light, fast, no-bullshit Markdown viewer for Linux.

Author: Sh-AI-ny (ShAInyXYZ / Shiny Studio)
License: MIT
"""

import sys, os

try:
    import markdown
except ImportError:
    print("ERROR: 'markdown' module not found. Run: pip3 install --user markdown")
    sys.exit(1)

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("WebKit2", "4.0")
from gi.repository import Gtk, WebKit2, GLib, Gio, Gdk

APP_ID = "xyz.shainy.mdvgo"
APP_NAME = "MD Viewer Go"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

CSS = """
:root {
    --bg: #1a1b1e;
    --fg: #d6d6d6;
    --muted: #9aa0a6;
    --border: #2a2c30;
    --code-bg: #24262b;
    --pre-bg: #1f2024;
    --brand: #ac4156;
    --accent: #c8556c;
    --accent-hover: #e07a90;
    --table-head: #24262b;
    --hr: #2a2c30;
}
html, body { background: var(--bg); }
body {
    font-family: -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif;
    max-width: 820px; margin: 40px auto; padding: 0 20px;
    color: var(--fg); line-height: 1.7; font-size: 16px;
}
h1, h2, h3, h4, h5, h6 { color: #f1f1f1; }
h1 { font-size: 2em; border-bottom: 1px solid var(--border); padding-bottom: .3em; }
h2 { font-size: 1.5em; border-bottom: 1px solid var(--border); padding-bottom: .3em; }
h3 { font-size: 1.25em; }
h1, h2, h3 { margin-top: 1.4em; }
code {
    background: var(--code-bg); padding: 2px 6px; border-radius: 3px;
    font-size: 90%; color: #e6e6e6;
}
pre {
    background: var(--pre-bg); padding: 16px; border-radius: 6px;
    overflow-x: auto; border: 1px solid var(--border);
}
pre code { background: none; padding: 0; color: #e6e6e6; }
blockquote {
    border-left: 4px solid var(--brand); margin: 0;
    padding-left: 16px; color: var(--muted);
}
a { color: var(--accent); text-decoration: none; }
a:hover { color: var(--accent-hover); text-decoration: underline; }
table { border-collapse: collapse; margin: 1em 0; }
th, td { border: 1px solid var(--border); padding: 8px 12px; }
th { background: var(--table-head); }
img { max-width: 100%; }
hr { border: none; border-top: 1px solid var(--hr); margin: 2em 0; }
li { margin: 0.3em 0; }
::selection { background: rgba(172, 65, 86, 0.45); }
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-track { background: var(--bg); }
::-webkit-scrollbar-thumb { background: #3a3d42; border-radius: 5px; }
::-webkit-scrollbar-thumb:hover { background: #4a4d52; }
"""

MD_EXTENSIONS = ["fenced_code", "tables", "toc", "nl2br", "sane_lists"]

WELCOME_HTML = (
    "<!DOCTYPE html><html><head><style>" + CSS + """
    .welcome {
        display:flex; justify-content:center; align-items:center;
        height:90vh; margin:0; max-width:none; padding:0;
        flex-direction:column; gap:18px;
    }
    .welcome img { width: min(420px, 70vw); height: auto; opacity: .95; }
    .welcome p { color: var(--muted); margin: 0; }
    .welcome .hint { font-size: 13px; }
    </style></head>
    <body class="welcome">
        <img src="Assets/MDVG_Logo/MDVG_Logo.svg" alt="MD Viewer Go" onerror="this.style.display='none'">
        <p>Open a Markdown file or drag one here</p>
        <p class="hint">Ctrl+O open &middot; Ctrl+T new tab &middot; Ctrl+W close tab &middot; Ctrl+Q quit</p>
    </body></html>"""
)


def force_dark():
    settings = Gtk.Settings.get_default()
    if settings:
        settings.set_property("gtk-application-prefer-dark-theme", True)


class MDVGOTab(Gtk.Box):
    def __init__(self, window, filepath=None):
        super().__init__(orientation=Gtk.Orientation.VERTICAL)
        self.window = window
        self.filepath = None
        self.monitor = None

        self.webview = WebKit2.WebView()
        s = self.webview.get_settings()
        s.set_property("enable-javascript", False)
        s.set_property("default-charset", "utf-8")
        self.webview.set_background_color(Gdk.RGBA(0.10, 0.105, 0.117, 1.0))

        sw = Gtk.ScrolledWindow()
        sw.add(self.webview)
        self.pack_start(sw, True, True, 0)

        if filepath:
            self.load_file(filepath)
        else:
            self.webview.load_html(WELCOME_HTML, "file://" + SCRIPT_DIR + "/")

    @property
    def display_name(self):
        return os.path.basename(self.filepath) if self.filepath else "Welcome"

    def load_file(self, path):
        path = os.path.abspath(path)
        if not os.path.isfile(path):
            return
        self.filepath = path
        self.render()
        self.watch_file()
        self.window.refresh_tab_label(self)
        self.window.refresh_title()

    def render(self):
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                md_text = f.read()
        except Exception as e:
            self.webview.load_html(
                "<html><body style='background:#1a1b1e;color:#ff7676;font-family:sans-serif;padding:40px'>"
                "Error reading file: " + str(e) + "</body></html>", None)
            return
        try:
            html_body = markdown.markdown(md_text, extensions=MD_EXTENSIONS)
        except Exception as e:
            self.webview.load_html(
                "<html><body style='background:#1a1b1e;color:#ff7676;font-family:sans-serif;padding:40px'>"
                "Markdown render error: " + str(e) + "</body></html>", None)
            return
        page = (
            "<!DOCTYPE html><html><head><meta charset='utf-8'>"
            "<style>" + CSS + "</style></head><body>"
            + html_body + "</body></html>"
        )
        base_uri = "file://" + os.path.dirname(self.filepath) + "/"
        self.webview.load_html(page, base_uri)

    def watch_file(self):
        if self.monitor:
            self.monitor.cancel()
        gfile = Gio.File.new_for_path(self.filepath)
        self.monitor = gfile.monitor_file(Gio.FileMonitorFlags.NONE, None)
        self.monitor.connect("changed", self._on_changed)

    def _on_changed(self, monitor, file, other, event):
        if event in (Gio.FileMonitorEvent.CHANGED, Gio.FileMonitorEvent.CHANGES_DONE_HINT):
            GLib.idle_add(self.render)

    def cleanup(self):
        if self.monitor:
            self.monitor.cancel()
            self.monitor = None


class MDVGOWindow(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title=APP_NAME)
        force_dark()

        icon_path = os.path.join(SCRIPT_DIR, "Assets", "MDVG_Logo", "MDVG_Logo.svg")
        if os.path.isfile(icon_path):
            try:
                self.set_icon_from_file(icon_path)
            except Exception:
                pass

        display = Gdk.Display.get_default()
        monitor = (display.get_primary_monitor() if display else None) \
                  or (display.get_monitor(0) if display else None)
        if monitor:
            wa = monitor.get_workarea()
            target_h = int(wa.height * 0.9)
            target_w = min(980, wa.width)
            self.set_default_size(target_w, target_h)
            self.move(wa.x + (wa.width - target_w) // 2,
                      wa.y + (wa.height - target_h) // 2)
        else:
            self.set_default_size(980, 740)

        hb = Gtk.HeaderBar(title=APP_NAME, show_close_button=True)
        btn_open = Gtk.Button.new_from_icon_name("document-open-symbolic", Gtk.IconSize.BUTTON)
        btn_open.set_tooltip_text("Open file (Ctrl+O)")
        btn_open.connect("clicked", lambda *_: self.on_open())
        hb.pack_start(btn_open)

        btn_new = Gtk.Button.new_from_icon_name("tab-new-symbolic", Gtk.IconSize.BUTTON)
        btn_new.set_tooltip_text("New tab (Ctrl+T)")
        btn_new.connect("clicked", lambda *_: self.add_tab(None, focus=True))
        hb.pack_start(btn_new)
        self.set_titlebar(hb)

        self.notebook = Gtk.Notebook()
        self.notebook.set_scrollable(True)
        self.notebook.connect("switch-page", lambda *_: GLib.idle_add(self.refresh_title))
        self.add(self.notebook)

        accel = Gtk.AccelGroup()
        for keys, fn in [
            ("<Control>o", lambda *_: self.on_open()),
            ("<Control>t", lambda *_: self.add_tab(None, focus=True)),
            ("<Control>w", lambda *_: self.close_current_tab()),
            ("<Control>q", lambda *_: self.get_application().quit()),
            ("<Control>Tab", lambda *_: self._cycle(1)),
            ("<Control><Shift>Tab", lambda *_: self._cycle(-1)),
        ]:
            k, m = Gtk.accelerator_parse(keys)
            accel.connect(k, m, 0, fn)
        self.add_accel_group(accel)

        target = Gtk.TargetEntry.new("text/uri-list", 0, 0)
        self.drag_dest_set(Gtk.DestDefaults.ALL, [target], Gdk.DragAction.COPY)
        self.connect("drag-data-received", self._on_drag)

        self.show_all()

    def _cycle(self, step):
        n = self.notebook.get_n_pages()
        if n <= 1:
            return
        cur = self.notebook.get_current_page()
        self.notebook.set_current_page((cur + step) % n)

    def _make_tab_label(self, tab):
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        lbl = Gtk.Label(label=tab.display_name)
        lbl.set_max_width_chars(28)
        lbl.set_ellipsize(3)
        if tab.filepath:
            lbl.set_tooltip_text(tab.filepath)
        close_btn = Gtk.Button()
        close_btn.set_relief(Gtk.ReliefStyle.NONE)
        close_btn.set_focus_on_click(False)
        close_btn.add(Gtk.Image.new_from_icon_name("window-close-symbolic", Gtk.IconSize.MENU))
        close_btn.connect("clicked", lambda *_: self.close_tab(tab))
        box.pack_start(lbl, True, True, 0)
        box.pack_start(close_btn, False, False, 0)
        box.show_all()
        box._label = lbl
        return box

    def refresh_tab_label(self, tab):
        box = self.notebook.get_tab_label(tab)
        if box and hasattr(box, "_label"):
            box._label.set_text(tab.display_name)
            if tab.filepath:
                box._label.set_tooltip_text(tab.filepath)

    def refresh_title(self):
        idx = self.notebook.get_current_page()
        if idx < 0:
            self.set_title(APP_NAME)
            return False
        tab = self.notebook.get_nth_page(idx)
        self.set_title(APP_NAME + " — " + tab.display_name)
        return False

    def find_tab_by_path(self, path):
        path = os.path.abspath(path)
        for i in range(self.notebook.get_n_pages()):
            t = self.notebook.get_nth_page(i)
            if t.filepath and t.filepath == path:
                return i
        return -1

    def add_tab(self, filepath, focus=True):
        if filepath:
            idx = self.find_tab_by_path(filepath)
            if idx >= 0:
                self.notebook.set_current_page(idx)
                return self.notebook.get_nth_page(idx)
        tab = MDVGOTab(self, filepath)
        label = self._make_tab_label(tab)
        idx = self.notebook.append_page(tab, label)
        self.notebook.set_tab_reorderable(tab, True)
        tab.show_all()
        if focus:
            self.notebook.set_current_page(idx)
        self.refresh_title()
        return tab

    def close_tab(self, tab):
        idx = self.notebook.page_num(tab)
        if idx < 0:
            return
        tab.cleanup()
        self.notebook.remove_page(idx)
        if self.notebook.get_n_pages() == 0:
            self.add_tab(None, focus=True)
        self.refresh_title()

    def close_current_tab(self):
        idx = self.notebook.get_current_page()
        if idx < 0:
            return
        self.close_tab(self.notebook.get_nth_page(idx))

    def on_open(self):
        dlg = Gtk.FileChooserDialog(title="Open Markdown", parent=self,
                                    action=Gtk.FileChooserAction.OPEN)
        dlg.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
                        Gtk.STOCK_OPEN, Gtk.ResponseType.OK)
        dlg.set_select_multiple(True)
        f = Gtk.FileFilter()
        f.set_name("Markdown files")
        for p in ["*.md", "*.markdown", "*.mdown", "*.mkd", "*.txt"]:
            f.add_pattern(p)
        dlg.add_filter(f)
        fall = Gtk.FileFilter()
        fall.set_name("All files")
        fall.add_pattern("*")
        dlg.add_filter(fall)
        if dlg.run() == Gtk.ResponseType.OK:
            for path in dlg.get_filenames():
                self.add_tab(path, focus=True)
        dlg.destroy()

    def _on_drag(self, widget, context, x, y, data, info, time):
        from urllib.parse import unquote, urlparse
        for uri in data.get_uris():
            path = unquote(urlparse(uri).path)
            if os.path.isfile(path):
                self.add_tab(path, focus=True)


class MDVGOApplication(Gtk.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID,
                         flags=Gio.ApplicationFlags.HANDLES_OPEN)
        self.window = None

    def _ensure_window(self):
        if not self.window:
            self.window = MDVGOWindow(self)
            self.window.connect("destroy", lambda *_: setattr(self, "window", None))
        return self.window

    def do_startup(self):
        Gtk.Application.do_startup(self)
        force_dark()

    def do_activate(self):
        win = self._ensure_window()
        if win.notebook.get_n_pages() == 0:
            win.add_tab(None, focus=True)
        win.present()

    def do_open(self, files, n_files, hint):
        win = self._ensure_window()
        for f in files:
            path = f.get_path()
            if path and os.path.isfile(path):
                win.add_tab(path, focus=True)
        if win.notebook.get_n_pages() == 0:
            win.add_tab(None, focus=True)
        win.present()


if __name__ == "__main__":
    sys.exit(MDVGOApplication().run(sys.argv))
