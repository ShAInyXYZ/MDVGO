#!/usr/bin/env python3
"""MD Viewer Go (Windows build) — pywebview-based companion to mdvgo.py.

Same feature set as the Linux/GTK build: dark by default, tabs, single-instance,
live reload on file change, 90% of monitor height, no telemetry.

Author: Sh-AI-ny (ShAInyXYZ / Shiny Studio)
License: MIT
"""

import sys, os, json, socket, threading, time, base64, html as html_lib, uuid

try:
    import markdown
except ImportError:
    print("ERROR: 'markdown' not found. Run: pip install markdown")
    sys.exit(1)
try:
    import webview
except ImportError:
    print("ERROR: 'pywebview' not found. Run: pip install pywebview")
    sys.exit(1)

APP_NAME = "MD Viewer Go"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SINGLETON_PORT = 47912  # localhost-only; arbitrary

MD_EXTENSIONS = ["fenced_code", "tables", "toc", "nl2br", "sane_lists"]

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
    --tabbar-bg: #202125;
    --tab-bg: #27292d;
    --tab-active-bg: #1a1b1e;
}
* { box-sizing: border-box; }
html, body { background: var(--bg); height: 100%; margin: 0; padding: 0; }
body {
    font-family: -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif;
    color: var(--fg); line-height: 1.7; font-size: 16px;
    overflow: hidden;
    -webkit-user-select: text; user-select: text;
}
#tabbar {
    display: flex; align-items: stretch; height: 38px;
    background: var(--tabbar-bg);
    border-bottom: 1px solid var(--border);
    padding: 0 6px;
    overflow-x: auto;
}
#tabbar::-webkit-scrollbar { height: 0; }
.tab {
    display: flex; align-items: center; gap: 8px;
    padding: 6px 10px 6px 14px; margin: 4px 2px 0 2px;
    background: var(--tab-bg);
    border-radius: 6px 6px 0 0;
    cursor: pointer;
    max-width: 240px; min-width: 80px;
    font-size: 13px;
    user-select: none;
}
.tab.active { background: var(--tab-active-bg); }
.tab .name {
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
    flex: 1;
}
.tab .close {
    opacity: 0.5; padding: 0 4px; border-radius: 3px; font-size: 16px; line-height: 1;
}
.tab .close:hover { opacity: 1; background: rgba(255, 118, 118, 0.15); color: #ff7676; }
.btn {
    background: none; border: none; color: var(--fg);
    cursor: pointer; padding: 4px 10px; margin: 4px 2px 0 2px;
    border-radius: 4px;
    font-size: 16px;
}
.btn:hover { background: #2a2c30; }
#content {
    height: calc(100vh - 38px);
    overflow-y: auto;
    background: var(--bg);
}
#content > article { display: none; padding: 0 20px; }
#content > article.active { display: block; }
#content > article.doc {
    max-width: 820px; margin: 40px auto;
}
h1, h2, h3, h4, h5, h6 { color: #f1f1f1; }
h1 { font-size: 2em; border-bottom: 1px solid var(--border); padding-bottom: .3em; }
h2 { font-size: 1.5em; border-bottom: 1px solid var(--border); padding-bottom: .3em; }
h3 { font-size: 1.25em; }
h1, h2, h3 { margin-top: 1.4em; }
code { background: var(--code-bg); padding: 2px 6px; border-radius: 3px; font-size: 90%; color: #e6e6e6; }
pre { background: var(--pre-bg); padding: 16px; border-radius: 6px; overflow-x: auto; border: 1px solid var(--border); }
pre code { background: none; padding: 0; color: #e6e6e6; }
blockquote { border-left: 4px solid var(--brand); margin: 0; padding-left: 16px; color: var(--muted); }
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
.welcome {
    display: flex; flex-direction: column; align-items: center;
    justify-content: center; height: 100%; gap: 18px;
    max-width: none !important; margin: 0 !important;
}
.welcome img { width: min(420px, 70vw); height: auto; opacity: .95; }
.welcome p { color: var(--muted); margin: 0; }
.welcome .hint { font-size: 13px; }
"""


def _logo_data_uri():
    path = os.path.join(SCRIPT_DIR, "Assets", "MDVG_Logo", "MDVG_Logo.svg")
    if not os.path.isfile(path):
        return ""
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return "data:image/svg+xml;base64," + b64


SHELL_HTML = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>__APPNAME__</title>
<style>__CSS__</style>
</head><body>
<div id="tabbar">
  <button class="btn" onclick="pywebview.api.open_dialog()" title="Open (Ctrl+O)">&#x1F4C2;</button>
  <button class="btn" onclick="pywebview.api.new_tab()" title="New tab (Ctrl+T)">+</button>
  <div id="tabs" style="display:flex;"></div>
</div>
<div id="content">
  <article class="active welcome" data-id="welcome">
    <img src="__LOGO__" alt="MD Viewer Go" onerror="this.style.display='none'">
    <p>Open a Markdown file or drag one here</p>
    <p class="hint">Ctrl+O open &middot; Ctrl+T new tab &middot; Ctrl+W close tab &middot; Ctrl+Q quit</p>
  </article>
</div>
<script>
window.mdvgo = {
  active: 'welcome',

  _esc: function(s) { return (window.CSS && CSS.escape) ? CSS.escape(s) : s.replace(/[^\\w-]/g, '\\\\$&'); },

  add: function(id, name, path, htmlBody) {
    if (document.querySelector('.tab[data-id="' + this._esc(id) + '"]')) {
      return this.update(id, name, htmlBody);
    }
    var tabs = document.getElementById('tabs');
    var tab = document.createElement('div');
    tab.className = 'tab'; tab.dataset.id = id; tab.title = path || name;
    var nameEl = document.createElement('span'); nameEl.className = 'name'; nameEl.textContent = name;
    var closeEl = document.createElement('span'); closeEl.className = 'close'; closeEl.innerHTML = '&times;';
    closeEl.onclick = function(e) { e.stopPropagation(); window.mdvgo.close(id); };
    tab.appendChild(nameEl); tab.appendChild(closeEl);
    tab.onclick = function() { window.mdvgo.activate(id); };
    tabs.appendChild(tab);

    var article = document.createElement('article');
    article.className = 'doc';
    article.dataset.id = id;
    article.innerHTML = htmlBody;
    document.getElementById('content').appendChild(article);

    this.activate(id);
  },

  update: function(id, name, htmlBody) {
    document.querySelectorAll('.tab[data-id="' + this._esc(id) + '"] .name').forEach(function(el) { el.textContent = name; });
    document.querySelectorAll('#content > article[data-id="' + this._esc(id) + '"]').forEach(function(el) { el.innerHTML = htmlBody; });
  },

  activate: function(id) {
    document.querySelectorAll('.tab').forEach(function(el) { el.classList.toggle('active', el.dataset.id === id); });
    document.querySelectorAll('#content > article').forEach(function(el) { el.classList.toggle('active', el.dataset.id === id); });
    this.active = id;
    if (window.pywebview && window.pywebview.api) window.pywebview.api.set_active(id);
  },

  close: function(id) {
    if (id === 'welcome') return;
    var sel = '[data-id="' + this._esc(id) + '"]';
    document.querySelectorAll('.tab' + sel + ', article' + sel).forEach(function(el) { el.remove(); });
    if (this.active === id) {
      var first = document.querySelector('.tab');
      this.activate(first ? first.dataset.id : 'welcome');
    }
    if (window.pywebview && window.pywebview.api) window.pywebview.api.close_tab(id);
  },

  cycle: function(step) {
    var ids = Array.from(document.querySelectorAll('.tab')).map(function(el) { return el.dataset.id; });
    if (this.active !== 'welcome') ids.unshift('welcome'); else ids.unshift('welcome');
    var uniq = []; var seen = {};
    ids.forEach(function(x){ if (!seen[x]) { seen[x] = 1; uniq.push(x); } });
    var i = uniq.indexOf(this.active);
    if (i < 0) return;
    this.activate(uniq[(i + step + uniq.length) % uniq.length]);
  }
};

document.addEventListener('keydown', function(e) {
  if (!e.ctrlKey) return;
  var k = e.key.toLowerCase();
  if (k === 'o') { e.preventDefault(); pywebview.api.open_dialog(); }
  else if (k === 't') { e.preventDefault(); pywebview.api.new_tab(); }
  else if (k === 'w') { e.preventDefault(); if (window.mdvgo.active !== 'welcome') window.mdvgo.close(window.mdvgo.active); }
  else if (k === 'q') { e.preventDefault(); pywebview.api.quit_app(); }
  else if (e.key === 'Tab') { e.preventDefault(); window.mdvgo.cycle(e.shiftKey ? -1 : 1); }
});
</script>
</body></html>
"""


def render_md(path):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()
    return markdown.markdown(text, extensions=MD_EXTENSIONS)


def render_error(msg):
    return ('<div style="color:#ff7676;font-family:sans-serif;padding:40px">'
            + html_lib.escape(msg) + "</div>")


def get_screen_size():
    try:
        import tkinter
        r = tkinter.Tk(); r.withdraw()
        w, h = r.winfo_screenwidth(), r.winfo_screenheight()
        r.destroy()
        return w, h
    except Exception:
        pass
    try:
        import ctypes
        u = ctypes.windll.user32
        u.SetProcessDPIAware()
        return u.GetSystemMetrics(0), u.GetSystemMetrics(1)
    except Exception:
        return 1280, 800


class TabRecord:
    __slots__ = ("id", "path", "mtime")
    def __init__(self, tab_id, path, mtime):
        self.id = tab_id
        self.path = path
        self.mtime = mtime


class MDVGOApp:
    def __init__(self):
        self.window = None
        self.tabs = {}                 # id -> TabRecord
        self.path_to_id = {}           # absolute path -> id
        self._stop = threading.Event()
        self._lock = threading.Lock()
        self._pending = []             # files to open once the page is ready
        self._ready = False

    # ── JS-callable API ──
    def open_dialog(self):
        if not self.window:
            return
        result = self.window.create_file_dialog(
            webview.OPEN_DIALOG, allow_multiple=True,
            file_types=("Markdown (*.md;*.markdown;*.mdown;*.mkd;*.txt)", "All files (*.*)")
        )
        if result:
            for p in result:
                self.open_file(p)

    def new_tab(self):
        # opening a fresh tab = file dialog
        self.open_dialog()

    def set_active(self, tab_id):
        if tab_id == "welcome":
            self._set_title(None)
        elif tab_id in self.tabs:
            self._set_title(os.path.basename(self.tabs[tab_id].path))

    def close_tab(self, tab_id):
        with self._lock:
            rec = self.tabs.pop(tab_id, None)
            if rec and rec.path in self.path_to_id:
                del self.path_to_id[rec.path]

    def quit_app(self):
        self._stop.set()
        if self.window:
            self.window.destroy()

    # ── Internal ──
    def _set_title(self, name):
        if not self.window:
            return
        self.window.title = APP_NAME + (" — " + name if name else "")

    def open_file(self, path):
        path = os.path.abspath(path)
        if not os.path.isfile(path):
            return
        with self._lock:
            existing = self.path_to_id.get(path)
        if existing:
            self._js("window.mdvgo.activate(%s)" % json.dumps(existing))
            return
        try:
            body = render_md(path)
        except Exception as e:
            body = render_error("Render error: " + str(e))
        tab_id = "t_" + uuid.uuid4().hex[:10]
        try:
            mtime = os.path.getmtime(path)
        except OSError:
            mtime = 0
        with self._lock:
            self.tabs[tab_id] = TabRecord(tab_id, path, mtime)
            self.path_to_id[path] = tab_id
        name = os.path.basename(path)
        self._js("window.mdvgo.add(%s, %s, %s, %s)" % (
            json.dumps(tab_id), json.dumps(name), json.dumps(path), json.dumps(body)
        ))

    def _js(self, code):
        if not self.window or not self._ready:
            return
        try:
            self.window.evaluate_js(code)
        except Exception:
            pass

    def _watcher_loop(self):
        while not self._stop.wait(0.5):
            with self._lock:
                items = list(self.tabs.values())
            for rec in items:
                try:
                    m = os.path.getmtime(rec.path)
                except OSError:
                    continue
                if m != rec.mtime:
                    rec.mtime = m
                    try:
                        body = render_md(rec.path)
                    except Exception as e:
                        body = render_error("Render error: " + str(e))
                    name = os.path.basename(rec.path)
                    self._js("window.mdvgo.update(%s, %s, %s)" % (
                        json.dumps(rec.id), json.dumps(name), json.dumps(body)
                    ))

    def _singleton_loop(self):
        srv = socket.socket()
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            srv.bind(("127.0.0.1", SINGLETON_PORT))
            srv.listen(5)
        except OSError:
            return
        srv.settimeout(0.5)
        while not self._stop.is_set():
            try:
                conn, _ = srv.accept()
            except socket.timeout:
                continue
            except OSError:
                break
            try:
                conn.settimeout(1.0)
                data = b""
                while b"\n" not in data:
                    chunk = conn.recv(4096)
                    if not chunk:
                        break
                    data += chunk
                paths = json.loads(data.decode("utf-8", "replace").strip() or "[]")
                for p in paths:
                    self.open_file(p)
                if self.window:
                    try: self.window.show()
                    except Exception: pass
            except Exception:
                pass
            finally:
                conn.close()

    def _on_loaded(self):
        self._ready = True
        with self._lock:
            pending = self._pending[:]
            self._pending.clear()
        for p in pending:
            self.open_file(p)

    def run(self, initial_files):
        self._pending = list(initial_files)

        sw, sh = get_screen_size()
        target_h = int(sh * 0.9)
        target_w = min(980, sw)
        x = (sw - target_w) // 2
        y = (sh - target_h) // 2

        html = (SHELL_HTML
                .replace("__APPNAME__", APP_NAME)
                .replace("__CSS__", CSS)
                .replace("__LOGO__", _logo_data_uri()))

        self.window = webview.create_window(
            APP_NAME,
            html=html,
            width=target_w, height=target_h,
            x=x, y=y,
            background_color="#1a1b1e",
            text_select=True,
        )
        self.window.events.loaded += self._on_loaded

        threading.Thread(target=self._singleton_loop, daemon=True).start()
        threading.Thread(target=self._watcher_loop, daemon=True).start()

        webview.start(debug=False)
        self._stop.set()


def try_forward_to_primary(paths):
    """If another instance is already running, send file paths to it and return True."""
    try:
        s = socket.create_connection(("127.0.0.1", SINGLETON_PORT), timeout=0.5)
        s.sendall((json.dumps([os.path.abspath(p) for p in paths]) + "\n").encode("utf-8"))
        s.close()
        return True
    except (ConnectionRefusedError, OSError):
        return False


def main():
    args = [a for a in sys.argv[1:] if os.path.isfile(a)]
    if try_forward_to_primary(args):
        return 0
    MDVGOApp().run(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
