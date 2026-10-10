#!/bin/bash
# Builds a self-contained, sandboxed "Hue Lights.app" for the Mac App Store in dist/ (Python and every
# dependency inside the bundle; unlike make_app.sh, nothing links back to this folder).
#
#   ./make_release.sh            signs ad hoc: run dist/Hue Lights.app to test the sandboxed app on this Mac
#
# For the App Store, set these (see docs/releasing.md) and it also writes dist/Hue Lights.pkg, ready to upload:
#   BUNDLE_ID             the App ID's bundle identifier, e.g. com.example.huelights
#   APP_IDENTITY          "Apple Distribution: Your Name (TEAMID)"
#   INSTALLER_IDENTITY    "3rd Party Mac Developer Installer: Your Name (TEAMID)"
#   PROVISIONING_PROFILE  path to the Mac App Store provisioning profile (.provisionprofile)
#   BUILD_NUMBER          optional; must increase with every upload of the same version
set -euo pipefail

PROJECT="$(cd "$(dirname "$0")" && pwd)"
DIST="$PROJECT/dist"
APP="$DIST/Hue Lights.app"
ENTITLEMENTS="$PROJECT/macapp/entitlements.plist"

STORE=0
if [[ -n "${APP_IDENTITY:-}" ]]; then
  : "${BUNDLE_ID:?set BUNDLE_ID to the bundle identifier of your App ID}"
  : "${INSTALLER_IDENTITY:?set INSTALLER_IDENTITY to your 3rd Party Mac Developer Installer identity}"
  : "${PROVISIONING_PROFILE:?set PROVISIONING_PROFILE to the Mac App Store provisioning profile}"
  STORE=1
fi

cd "$PROJECT"
uv sync -q

# Build outside the project root so py2app doesn't pick up pyproject.toml
cd "$PROJECT/macapp"
rm -rf build dist "$APP"
"$PROJECT/.venv/bin/python" "$PROJECT/tools/make_icon.py" HueLights.icns
"$PROJECT/.venv/bin/python" setup.py py2app > build.log 2>&1 < /dev/null || { tail -20 build.log; exit 1; }
mkdir -p "$DIST"
mv "dist/Hue Lights.app" "$APP"
rm -rf build dist build.log

# Tidy the bundle: setup.py's zlib placeholder, and the x86_64 halves of pyobjc's universal extensions
# (the bundled Python is arm64 only, so they could never load)
rm -f "$APP/Contents/Resources/zlib-placeholder.py"
MACHO=()
while IFS= read -r -d '' f; do
  if file -b "$f" | grep -q "Mach-O"; then MACHO+=("$f"); fi
done < <(find "$APP/Contents" -type f -print0)
for f in "${MACHO[@]}"; do
  if lipo -archs "$f" 2>/dev/null | grep -q " "; then lipo -thin arm64 "$f" -output "$f"; fi
done

# Entitlements: the sandbox and Bluetooth for the app. Its second executable (Contents/MacOS/python) runs only
# inside the app's sandbox, so it inherits it. For the App Store, the app also needs the profile's identifiers.
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
cp "$ENTITLEMENTS" "$WORK/app.plist"
cat > "$WORK/inherit.plist" <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
	<key>com.apple.security.app-sandbox</key>
	<true/>
	<key>com.apple.security.inherit</key>
	<true/>
</dict>
</plist>
EOF

if (( STORE )); then
  security cms -D -i "$PROVISIONING_PROFILE" > "$WORK/profile.plist"
  APP_ID="$(/usr/libexec/PlistBuddy -c "Print :Entitlements:com.apple.application-identifier" "$WORK/profile.plist")"
  TEAM_ID="$(/usr/libexec/PlistBuddy -c "Print :Entitlements:com.apple.developer.team-identifier" "$WORK/profile.plist")"
  [[ "$APP_ID" == "$TEAM_ID.$BUNDLE_ID" ]] || { echo "The profile is for $APP_ID, not $TEAM_ID.$BUNDLE_ID"; exit 1; }
  /usr/libexec/PlistBuddy -c "Add :com.apple.application-identifier string $APP_ID" \
                          -c "Add :com.apple.developer.team-identifier string $TEAM_ID" "$WORK/app.plist"
  cp "$PROVISIONING_PROFILE" "$APP/Contents/embedded.provisionprofile"
  IDENTITY="$APP_IDENTITY"
  SIGN=(codesign --force --sign "$IDENTITY")
else
  IDENTITY="-"  # ad hoc
  SIGN=(codesign --force --sign - --timestamp=none)
fi

# Sign from the inside out: libraries and extensions, the helper executable, then the app itself
MAIN="$APP/Contents/MacOS/Hue Lights"
for f in "${MACHO[@]}"; do
  if [[ "$f" == "$MAIN" ]]; then
    continue
  elif [[ "$f" == "$APP/Contents/MacOS/"* ]]; then
    "${SIGN[@]}" --entitlements "$WORK/inherit.plist" "$f"
  else
    "${SIGN[@]}" "$f"
  fi
done
"${SIGN[@]}" --entitlements "$WORK/app.plist" "$APP"
codesign --verify --deep --strict "$APP"
SIZE="$(du -sh "$APP" | cut -f1)"
echo "Built $APP: $SIZE, signed by $IDENTITY"

if (( STORE )); then
  PKG="$DIST/Hue Lights.pkg"
  productbuild --component "$APP" /Applications --sign "$INSTALLER_IDENTITY" "$PKG"
  echo "Built $PKG. Upload it to App Store Connect with Apple's Transporter app."
fi
