<p align="center">
  <img src="Assets/MDVG_Logo/MDVG_Logo.svg" alt="MD Viewer Go (MDVGO)" width="420">
</p>

<p align="center"><b>MDVGO(MD Viewer Go)</b> — a light, fast, no-bullshit Markdown viewer for Linux.</p>

<p align="center">
  <a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/license-MIT-ac4156"></a>
  <img alt="Linux" src="https://img.shields.io/badge/Linux-GTK%203-ac4156">
  <img alt="Windows" src="https://img.shields.io/badge/Windows-WebView2-ac4156">
  <img alt="Python" src="https://img.shields.io/badge/python-3.8%2B-ac4156">
</p>

> **No telemetry. No ads. No update pings. No accounts. No cloud. No bullshit.**
> Just a file, a window, and your text — rendered.

MDVGO is a tiny Python program that wraps a native webview in a window. It
opens markdown, it reads markdown, it gets out of your way. Two builds:

- **Linux** ([`mdvgo.py`](mdvgo.py)) — GTK 3 + WebKit2GTK
- **Windows** ([`mdvgo_win.py`](mdvgo_win.py)) — pywebview backed by WebView2

Same dark theme, same tabs, same single-instance behavior, same live reload.
Free as in freedom, free as in beer, MIT-licensed.

---

## Why

Most "modern" markdown viewers ship an entire Chromium runtime (~150 MB), phone
home on launch, and want you to sign in to read a `.md` file. MDVGO doesn't.

| | MDVGO | Typical Electron viewer |
|---|---|---|
| Install size | ~30 KB of source | 100–300 MB |
| Cold start | <300 ms | 1–4 s |
| Network calls | 0 | varies (telemetry, updates, fonts) |
| Background processes | 1 | 4–10 |
| Tabs | yes | usually yes |
| Live reload on file change | yes | varies |
| JavaScript in rendered docs | **disabled** | usually enabled |

If a feature isn't on the list, it's intentionally not in the program.

---

## Features

- **Dark by default** — easy on the eyes, no flash of white.
- **Tabs** — open many files in one window, not many windows.
- **Single-instance** — opening more files (from your file manager, terminal,
  anywhere) routes them as new tabs in the existing window.
- **Live reload** — edit the file in any editor, the view updates instantly.
- **Drag and drop** — drop `.md` files onto the window.
- **JavaScript off** — markdown is text, not a runtime. Embedded scripts in
  rendered HTML do not execute.
- **No network access** — verified by reading the source. There is no HTTP
  client, no telemetry hook, no update check.
- **Window opens at 90% of monitor height** — centered, ready to read.
- **One file, MIT-licensed** — read it, fork it, change it.

---

## Install

### Linux

#### Requirements

- Python 3.8+
- GTK 3 + WebKit2 GTK 4.0
- `python3-markdown`

#### Debian / Ubuntu / Pop!_OS / Mint

```bash
sudo apt install python3 python3-gi python3-markdown \
                 gir1.2-gtk-3.0 gir1.2-webkit2-4.0
```

#### Fedora

```bash
sudo dnf install python3 python3-gobject python3-markdown \
                 gtk3 webkit2gtk4.0
```

#### Arch / Manjaro

```bash
sudo pacman -S python python-gobject python-markdown gtk3 webkit2gtk
```

#### Then install MDVGO

```bash
git clone https://github.com/Sh-AI-ny/MDVGO.git
cd MDVGO
./install.sh
```

This installs to `~/.local/`:

| Path | What it is |
|---|---|
| `~/.local/bin/mdvgo` | launcher binary |
| `~/.local/share/mdvgo/mdvgo.py` | the actual program |
| `~/.local/share/mdvgo/Assets/MDVG_Logo/MDVG_Logo.svg` | logo (welcome screen) |
| `~/.local/share/icons/hicolor/scalable/apps/mdvgo.svg` | app icon |
| `~/.local/share/applications/mdvgo.desktop` | desktop entry |

To install system-wide instead: `sudo PREFIX=/usr/local ./install.sh`

To uninstall: `./uninstall.sh`

#### Make MDVGO your default `.md` handler

```bash
xdg-mime default mdvgo.desktop text/markdown text/x-markdown
```

### Windows

#### Requirements

- Python 3.8+ from [python.org](https://www.python.org/downloads/) (tick "Add to PATH" during install)
- Microsoft Edge / WebView2 — already on Windows 10 (1803+) and Windows 11
- Two pip packages: `markdown`, `pywebview` (the installer handles these)

#### Install

Open the cloned `MDVGO` folder in File Explorer and double-click
[`install.bat`](install.bat). It will:

1. `pip install --user markdown pywebview`
2. Copy the program to `%LOCALAPPDATA%\MDVGO\`
3. Create a Start Menu shortcut

To run from the command line:

```cmd
mdvgo README.md
```

(if `%LOCALAPPDATA%\MDVGO` is on your PATH, otherwise call `mdvgo.bat` directly)

To uninstall: double-click [`uninstall.bat`](uninstall.bat).

#### Make MDVGO the default `.md` handler on Windows

Right-click any `.md` file → **Open with** → **Choose another app** → **Browse**,
then pick `%LOCALAPPDATA%\MDVGO\mdvgo.bat` and tick **"Always use this app"**.

---

## Usage

```bash
mdvgo                         # opens with the welcome tab
mdvgo README.md               # opens one file
mdvgo a.md b.md docs/*.md     # opens several files as tabs in one window
```

Or right-click a `.md` file in your file manager → Open With → MD Viewer Go.

### Keyboard shortcuts

| Key | Action |
|---|---|
| `Ctrl+O` | Open file (multi-select supported) |
| `Ctrl+T` | New tab |
| `Ctrl+W` | Close current tab |
| `Ctrl+Tab` | Next tab |
| `Ctrl+Shift+Tab` | Previous tab |
| `Ctrl+Q` | Quit |

### Live reload

Edit a file open in MDVGO with any external editor — the tab re-renders
automatically. No save dialog, no refresh button, no setting to flip.

---

## Markdown rendering test

Everything below is rendered by MDVGO. **This README doubles as the test file
for every Markdown component MDVGO supports.** If anything looks wrong, that's
a bug — open an issue.

### Headings

# H1 heading
## H2 heading
### H3 heading
#### H4 heading
##### H5 heading
###### H6 heading

### Inline emphasis

Plain text. **Bold text.** *Italic text.* ***Bold italic.***
~~Strikethrough.~~ `inline code`. A [link to anthropic](https://www.anthropic.com).

You can combine them: this sentence has **bold with `inline code` inside** and
*italic with [a link](https://example.com) inside.*

### Paragraphs and line breaks

This is a paragraph. It has multiple sentences. They all flow as one block of
text wrapped at the comfortable reading width.

This is the next paragraph after a blank line.
A line break inside one paragraph (single newline, with `nl2br` enabled)
shows up like this — second visible line, same paragraph.

### Blockquotes

> A single-line blockquote.

> A multi-line blockquote.
> Second line, same quote.
>
> > Nested blockquote — useful for replies and citations.

### Lists

Unordered:

- First item
- Second item
  - Nested item
  - Another nested item
    - Deeper nesting
- Third item

Ordered:

1. First step
2. Second step
   1. Sub-step A
   2. Sub-step B
3. Third step

Mixed and contains content:

- A list item
  with a wrapped second line
- A list item with `inline code`
- A list item with **bold** and *italic*
- A list item with a longer paragraph that goes on a bit to make sure that
  text wrapping inside list items still respects the reading width and
  doesn't break the bullet alignment

### Code

Inline: use `mdvgo file.md` to open a file.

Fenced block (Python):

```python
def fib(n: int) -> int:
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a

print([fib(i) for i in range(10)])
```

Fenced block (bash):

```bash
# Install and set as default
./install.sh
xdg-mime default mdvgo.desktop text/markdown
```

Fenced block (no language tag):

```
plain preformatted text
    indentation is preserved
        all the way down
```

A long line to verify horizontal scroll inside `<pre>`:

```
this_is_a_very_long_single_line_of_code_that_should_overflow_horizontally_inside_the_pre_block_and_show_a_scrollbar_rather_than_wrap_or_break_the_layout_of_the_surrounding_paragraph
```

### Tables

| Feature | Status | Notes |
|---|---|---|
| Headings | done | H1–H6 |
| Lists | done | ordered, unordered, nested |
| Tables | done | this very table |
| Code blocks | done | fenced with language tag |
| Live reload | done | per-tab file watcher |
| Tabs | done | reorderable, closable |

Alignment:

| Left | Center | Right |
|:---|:---:|---:|
| a | b | c |
| longer text | center | $99 |

### Horizontal rule

Above the rule.

---

Below the rule.

### Links and autolinks

- Inline: [Anthropic](https://www.anthropic.com)
- With title: [GitHub](https://github.com "GitHub homepage")
- Reference-style: [Python][py-ref]
- Autolink: <https://example.com>
- Email: <hello@example.com>

[py-ref]: https://www.python.org

### Images

The MDVGO logo, rendered inline:

![MD Viewer Go](Assets/MDVG_Logo/MDVG_Logo.svg)

### HTML passthrough

Standard `python-markdown` allows raw HTML. MDVGO disables JS in the rendered
view, so embedded `<script>` tags do nothing.

<details>
<summary>Click to expand a collapsible section</summary>

This content is hidden by default and revealed by the native `<details>` element.

- Content inside raw HTML is HTML, not markdown.
- But you can hand-write HTML inside.

</details>

### Edge cases

- A paragraph with `inline code that contains | a pipe` should not break tables.
- A line ending with two spaces  
  should produce a hard break here.
- Unicode passes through cleanly: `日本語`, `Ω ≈ 3`, emoji — 🌑 🟠 ⚡.

---

## Architecture

Two parallel implementations of the same idea — same CSS, same UX, same
features.

| Concern | Linux ([mdvgo.py](mdvgo.py)) | Windows ([mdvgo_win.py](mdvgo_win.py)) |
|---|---|---|
| UI toolkit | GTK 3 (`Gtk.Application`, `HeaderBar`, `Notebook`) | pywebview window with HTML/CSS/JS tab strip |
| Web renderer | WebKit2GTK 4.0 | Edge WebView2 (Windows 10+) |
| Single-instance | D-Bus via `Gtk.Application` app ID | TCP socket bound to 127.0.0.1:47912 |
| File watcher | `Gio.FileMonitor` (per tab) | Background thread polling `os.path.getmtime` (per tab) |
| File dialog | `Gtk.FileChooserDialog` | `pywebview.create_file_dialog` |
| Tabs | Native `Gtk.Notebook` | DOM-based tab strip + Python ↔ JS bridge |

The whole thing is two files. Read them.

---

## Contributing

Pull requests welcome. The bar:

1. Stays at most one Python file per platform (`mdvgo.py`, `mdvgo_win.py`).
2. Each file stays under ~500 lines.
3. No new runtime dependencies beyond:
   - Linux: `python3-markdown` + GTK 3 + WebKit2GTK
   - Windows: `markdown` + `pywebview` + WebView2
4. No telemetry, no network calls, no auto-update, ever.
5. JavaScript in rendered docs stays **off** by default. (The Windows shell
   uses JS internally for the tab strip, but the rendered markdown content
   is inserted into a sandboxed `<article>` and never executes.)
6. Linux and Windows builds keep feature parity.

If you can't agree to any of those, please fork.

---

## Credits

Built by **[Sh-AI-ny](https://github.com/Sh-AI-ny)** under the **ShAInyXYZ /
Shiny Studio** banner. The MDVG logo was generated by SVGo, Shiny Studio's
in-house Blender → SVG addon.

Powered by:
- [GTK 3](https://www.gtk.org/) and [WebKit2GTK](https://webkitgtk.org/) — UI + rendering
- [python-markdown](https://python-markdown.github.io/) — Markdown parser

---

## License

MIT — see [LICENSE](LICENSE). Use it, fork it, ship it, sell it. Just don't
remove the copyright line.

```
Copyright (c) 2026 Sh-AI-ny / ShAInyXYZ — Shiny Studio
```
