"""py2app build script for the Hue Lights menu bar app. Use ./make_app.sh rather than running this directly."""

from pathlib import Path

from setuptools import setup

setup(
    app=[str(Path(__file__).resolve().parent.parent / "menubar.py")],
    name="Hue Lights",
    options={
        "py2app": {
            "plist": {
                "CFBundleName": "Hue Lights",
                "CFBundleDisplayName": "Hue Lights",
                "CFBundleIdentifier": "local.hueble.menubar",
                "CFBundleVersion": "1.0",
                "CFBundleShortVersionString": "1.0",
                "LSUIElement": True,
                "NSBluetoothAlwaysUsageDescription": "Hue Lights uses Bluetooth to control your Philips Hue lights.",
            },
        }
    },
)
