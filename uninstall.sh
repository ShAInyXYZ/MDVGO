#!/usr/bin/env bash
set -euo pipefail

PREFIX="${PREFIX:-$HOME/.local}"
APP="mdvgo"

rm -f "$PREFIX/bin/$APP"
rm -rf "$PREFIX/share/$APP"
rm -f "$PREFIX/share/applications/mdvgo.desktop"
rm -f "$PREFIX/share/icons/hicolor/scalable/apps/mdvgo.svg"

if command -v update-desktop-database >/dev/null 2>&1; then
    update-desktop-database "$PREFIX/share/applications" >/dev/null 2>&1 || true
fi
if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -q -t -f "$PREFIX/share/icons/hicolor" 2>/dev/null || true
fi

echo "Uninstalled MD Viewer Go from $PREFIX."
