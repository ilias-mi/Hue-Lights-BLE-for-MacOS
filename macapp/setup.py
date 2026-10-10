"""py2app build script for the Hue Lights menu bar app. Use ./make_app.sh (development: alias mode) or
./make_release.sh (a self-contained app for the Mac App Store) rather than running this directly."""

import os
import sys
import tomllib
import zlib
from pathlib import Path

from setuptools import setup

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
VERSION = tomllib.loads((PROJECT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]

# uv's Python has zlib built in (no zlib.__file__), but a standalone py2app build copies zlib.__file__ into
# the bundle. Give it an empty placeholder; make_release.sh deletes it from the bundle afterwards.
if not hasattr(zlib, "__file__"):
    placeholder = HERE / "build" / "zlib-placeholder.py"
    placeholder.parent.mkdir(exist_ok=True)
    placeholder.touch()
    zlib.__file__ = str(placeholder)

setup(
    app=[str(PROJECT / "menubar.py")],
    name="Hue Lights",
    options={
        "py2app": {
            "iconfile": str(HERE / "HueLights.icns"),  # made by tools/make_icon.py
            # alias builds link to these in the project folder; standalone builds copy them into Resources
            "resources": [str(PROJECT / name) for name in ("panel.html", "panel.css", "panel.js")]
                         + [str(HERE / "PrivacyInfo.xcprivacy")],
            # Linux/Windows Bluetooth backends and unused standard library parts
            "excludes": ["dbus_fast", "winrt", "tkinter", "test", "unittest", "pydoc", "idlelib"],
            "plist": {
                "CFBundleName": "Hue Lights",
                "CFBundleDisplayName": "Hue Lights",
                "CFBundleIdentifier": os.environ.get("BUNDLE_ID", "local.hueble.menubar"),
                # App Store Connect needs a higher CFBundleVersion for every upload of the same version
                "CFBundleVersion": os.environ.get("BUILD_NUMBER", VERSION),
                "CFBundleShortVersionString": VERSION,
                "LSApplicationCategoryType": "public.app-category.utilities",
                "LSMinimumSystemVersion": "12.0",
                "LSUIElement": True,
                "ITSAppUsesNonExemptEncryption": False,  # no encryption beyond what macOS provides
                "NSBluetoothAlwaysUsageDescription": "Hue Lights uses Bluetooth to control your Philips Hue lights.",
            },
        }
    },
)
