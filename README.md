# Hue Lights

A menu bar app for controlling Philips Hue **Bluetooth** lights from your Mac, with no Hue Bridge needed. Click the lightbulb in the menu bar to turn lights on and off and set brightness, white tone, colour and effects, one light at a time or in groups.

Built on [HueBLE](https://github.com/flip-dots/HueBLE).

<table>
  <tr>
    <th>All lights on one pad</th>
    <th>A card per light</th>
  </tr>
  <tr>
    <td valign="top">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="docs/images/all-lights-dark.png">
        <img src="docs/images/all-lights-light.png" width="320" alt="The All Lights pad: three lights in one group share a single orb, which sets them all together">
      </picture>
    </td>
    <td valign="top">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="docs/images/cards-dark.png">
        <img src="docs/images/cards-light.png" width="320" alt="The panel with a card per light: each light's pad sets brightness (up and down) and white tone or colour (sideways); one card is open, showing colours, effects, icon, rename and remove">
      </picture>
    </td>
  </tr>
</table>

The screenshots follow your appearance (light or dark). They're rendered with `tools/snapshot_panel.py`.

## Quick start

You need a Mac with Bluetooth, Philips Hue lights that support Bluetooth, and [uv](https://docs.astral.sh/uv/) (`brew install uv`).

```sh
cd ~/dev/hueble
uv sync                 # install dependencies
./make_app.sh           # build ~/Applications/Hue Lights.app (add --login to start it at login)
open ~/Applications/Hue\ Lights.app
```

Then:
1. Click the lightbulb in the menu bar and allow Bluetooth when macOS asks.
2. Click **Add Light**, then **Add** next to each light found.
3. Pair each light once: in the Hue app, go to **Settings → Voice assistants → Amazon Alexa** (or Google Home) and tap **Make visible**, then click **Pair** on the light's card and **Connect** in the macOS dialog.

Each light gets a **light pad**: up and down is brightness, left and right is the white tone (or the hue, in colour mode). Tap the light's icon to turn it on or off, drag it to change the light. Swipe sideways to switch to one shared pad for all lights, where you can group lights by dropping one onto another.

## Documentation

- [User guide](docs/user-guide.md)
- [Troubleshooting](docs/troubleshooting.md)
- [Architecture](docs/architecture.md), [Bluetooth and HueBLE](docs/bluetooth.md), [The panel UI](docs/panel.md), [Development](docs/development.md), [Security](docs/security.md)
- [Releasing to the Mac App Store](docs/releasing.md)

## Project layout

| Path | Purpose |
|---|---|
| `menubar.py` | The app: menu bar icon and popover (PyObjC), app state, and Bluetooth connections on a background asyncio thread |
| `hue.py` | Helpers: settings file, colour and temperature conversion, sending commands to a light, HueBLE fixes |
| `panel.html`, `panel.css`, `panel.js` | The panel UI shown in the popover: markup, styles and script (the app joins them into one page) |
| `tools/snapshot_panel.py` | Renders the panel to PNG images (light and dark) for checking UI changes |
| `tools/make_icon.py` | Renders the app icon |
| `make_app.sh`, `macapp/setup.py` | Development build (py2app alias mode: runs the code from this folder) |
| `make_release.sh`, `macapp/entitlements.plist`, `macapp/PrivacyInfo.xcprivacy` | Self-contained, sandboxed build for the Mac App Store |
| `tests/` | Test suite (`uv run pytest`) |
| `docs/` | Documentation |
