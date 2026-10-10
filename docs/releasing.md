# Releasing to the Mac App Store

`./make_release.sh` builds a self-contained, sandboxed `dist/Hue Lights.app`: Python and every dependency
are inside the bundle. Without signing settings it signs ad hoc, which is enough to test the sandboxed app on
this Mac (run `dist/Hue Lights.app`). With the settings below it signs for the App Store and also writes
`dist/Hue Lights.pkg` for upload.

The bundled Python is arm64 only, so the app runs on Apple Silicon Macs (macOS 12 or later).

## One-time setup (Apple Developer account)

1. Join the [Apple Developer Program](https://developer.apple.com/programs/).
2. In Certificates, Identifiers & Profiles:
   - Register an **App ID** with an explicit bundle identifier, e.g. `com.yourname.huelights`.
   - Create an **Apple Distribution** certificate and a **Mac Installer Distribution** certificate, and
     install both in your login keychain (Xcode → Settings → Accounts → Manage Certificates can do this).
   - Create a **Mac App Store** provisioning profile for that App ID and download it.
3. In [App Store Connect](https://appstoreconnect.apple.com), create a new macOS app with that bundle
   identifier. Fill in the listing: description, screenshots, privacy policy URL, and the privacy answers
   ("Data not collected" matches `macapp/PrivacyInfo.xcprivacy`).

`security find-identity -v -p codesigning` lists the signing identity names you need below.

## Each release

1. Raise `version` in `pyproject.toml` for a new release.
2. Build and sign:

   ```sh
   BUNDLE_ID=com.yourname.huelights \
   APP_IDENTITY="Apple Distribution: Your Name (TEAMID)" \
   INSTALLER_IDENTITY="3rd Party Mac Developer Installer: Your Name (TEAMID)" \
   PROVISIONING_PROFILE=~/Downloads/Hue_Lights.provisionprofile \
   BUILD_NUMBER=1 \
   ./make_release.sh
   ```

   `BUILD_NUMBER` must increase with every upload, including re-uploads of the same version.
3. Upload `dist/Hue Lights.pkg` with Apple's Transporter app, then submit the build for review in
   App Store Connect.

## What's in the package

- `macapp/entitlements.plist`: App Sandbox, Bluetooth, and outgoing network connections. The last one is
  only there because a sandboxed WKWebView stays blank without it; the panel's content security policy
  blocks all network access.
- `macapp/PrivacyInfo.xcprivacy`: no tracking, no data collected, and the reasons for the "required reason"
  APIs the bundled Python uses (file timestamps, system boot time).
- `Info.plist` (from `macapp/setup.py`): Utilities category, `ITSAppUsesNonExemptEncryption = false`, and
  the Bluetooth usage description.

## How the build works

1. `macapp/setup.py` runs py2app without `-A`, so Python (`Contents/Frameworks/libpython3.12.dylib`), the standard library and every package are copied into the bundle, along with `panel.html` and the privacy manifest. Linux and Windows Bluetooth backends are excluded.
2. uv's Python has `zlib` built in, but py2app copies `zlib.__file__` into the bundle. `setup.py` gives it an empty placeholder, and the script deletes it from the bundle afterwards.
3. pyobjc's extensions are universal (x86_64 + arm64); the script strips them to arm64, since the bundled Python can't load the x86_64 halves.
4. Signing goes from the inside out: every library and extension, then `Contents/MacOS/python` (py2app's second executable, signed with `app-sandbox` + `inherit` so it stays in the app's sandbox), then the app with `macapp/entitlements.plist`. For the App Store, the script first checks that the provisioning profile matches `BUNDLE_ID`, adds the profile's application and team identifiers to the entitlements, and embeds the profile.
5. `codesign --verify --deep --strict` checks the result, and `productbuild` wraps it in a signed installer package.

## Testing the sandboxed app

Build without signing settings, stop the development app (both show the same icon), and run the release build:

```sh
./make_release.sh
pkill -f "Hue Lights.app/Contents/MacOS"
dist/Hue\ Lights.app/Contents/MacOS/Hue\ Lights
```

Running the executable directly shows errors that would otherwise be lost. The sandboxed app starts with no saved lights, so it scans when you open the panel. Its files are in `~/Library/Containers/local.hueble.menubar/` (or your `BUNDLE_ID`).

If the panel opens blank, check the app has `com.apple.security.network.client` (`codesign -d --entitlements - "dist/Hue Lights.app"`).

## Before submitting, consider

- **The name.** "Hue" and "Philips Hue" are Signify trademarks. App Review rejects apps whose name or icon
  suggests they come from another company (guideline 5.2). Pick a name of your own; describing the app as
  working *with* Philips Hue lights is fine.
- **Launch at login.** `make_app.sh --login` uses `osascript`, which isn't allowed in a sandboxed app. An
  App Store version would need a "Launch at login" option built on `SMAppService`.
- **Saved lights don't carry over.** The sandboxed app keeps its settings in its container
  (`~/Library/Containers/<bundle id>/`), so lights saved by the development build are added once more.
