#!/usr/bin/env bash
set -euo pipefail

PREFIX="${PREFIX:-$HOME/.local}"
APP="mdvgo"
SRC_DIR="$(cd "$(dirname "$0")" && pwd)"

BIN_DIR="$PREFIX/bin"
SHARE_DIR="$PREFIX/share/$APP"
APP_DIR="$PREFIX/share/applications"
ICON_DIR="$PREFIX/share/icons/hicolor/scalable/apps"

mkdir -p "$BIN_DIR" "$SHARE_DIR" "$SHARE_DIR/Assets/MDVG_Logo" "$APP_DIR" "$ICON_DIR"

install -m 0644 "$SRC_DIR/mdvgo.py" "$SHARE_DIR/mdvgo.py"
install -m 0644 "$SRC_DIR/Assets/MDVG_Logo/MDVG_Logo.svg" \
                "$SHARE_DIR/Assets/MDVG_Logo/MDVG_Logo.svg"
install -m 0644 "$SRC_DIR/Assets/MDVG_Logo/MDVG_Logo.svg" "$ICON_DIR/mdvgo.svg"

cat > "$BIN_DIR/$APP" <<EOF
#!/usr/bin/env bash
exec /usr/bin/python3 "$SHARE_DIR/mdvgo.py" "\$@"
EOF
chmod +x "$BIN_DIR/$APP"

sed "s|@BIN@|$BIN_DIR/$APP|g" "$SRC_DIR/mdvgo.desktop" > "$APP_DIR/mdvgo.desktop"
chmod 0644 "$APP_DIR/mdvgo.desktop"

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$APP_DIR" >/dev/null 2>&1 || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -q -t -f "$PREFIX/share/icons/hicolor" 2>/dev/null || true
fi

echo "Installed MD Viewer Go (mdvgo)."
echo "  binary  : $BIN_DIR/$APP"
echo "  source  : $SHARE_DIR/mdvgo.py"
echo "  icon    : $ICON_DIR/mdvgo.svg"
echo "  desktop : $APP_DIR/mdvgo.desktop"
echo
echo "Make MDVGO the default handler for .md files:"
echo "  xdg-mime default mdvgo.desktop text/markdown text/x-markdown"
echo
if ! echo ":$PATH:" | grep -q ":$BIN_DIR:"; then
    echo "Note: $BIN_DIR is not in your PATH. Add to your shell rc:"
    echo "  export PATH=\"\$HOME/.local/bin:\$PATH\""
fi
