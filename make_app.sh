#!/bin/bash
# Builds "Hue Lights.app" (a menu bar app) with py2app in alias mode: the bundle is a real
# macOS app (own executable + bundle identity, required for menu bar items to appear) that
# runs menubar.py and hue.py straight from this folder, so code edits apply on relaunch.
# Usage: ./make_app.sh [--login]   (--login also adds it to your Login Items)
set -euo pipefail

PROJECT="$(cd "$(dirname "$0")" && pwd)"
APP="$HOME/Applications/Hue Lights.app"

cd "$PROJECT"
uv sync -q

# Build outside the project root so py2app doesn't pick up pyproject.toml
cd "$PROJECT/macapp"
rm -rf build dist
"$PROJECT/.venv/bin/python" "$PROJECT/tools/make_icon.py" HueLights.icns  # the menu bar's lightbulb as the app icon
"$PROJECT/.venv/bin/python" setup.py py2app -A > build.log 2>&1 < /dev/null || { tail -20 build.log; exit 1; }

pkill -f "Hue Lights.app/Contents/MacOS" 2>/dev/null || true
mkdir -p "$HOME/Applications"
rm -rf "$APP"
mv "dist/Hue Lights.app" "$APP"
rm -rf build dist build.log

echo "Built $APP"

if [[ "${1:-}" == "--login" ]]; then
  osascript -e "tell application \"System Events\" to make login item at end with properties {path:\"$APP\", hidden:true}" >/dev/null
  echo "Added to Login Items"
fi
