<h1 align="center">Hue Lights</h1>

<p align="center">
  <b>Your Philips Hue Bluetooth lights, one click away in the Mac menu bar.</b><br>
  No Hue Bridge, no account, no cloud. Just your Mac and your lights.
</p>

<p align="center">
  <img alt="macOS 12+" src="https://img.shields.io/badge/macOS-12%2B-1d1d1f?logo=apple&logoColor=white">
  <img alt="Bluetooth" src="https://img.shields.io/badge/Bluetooth-direct-0a84ff?logo=bluetooth&logoColor=white">
  <img alt="No bridge" src="https://img.shields.io/badge/Hue%20Bridge-not%20needed-ff9500">
  <img alt="Python 3.12+" src="https://img.shields.io/badge/Python-3.12%2B-3776ab?logo=python&logoColor=white">
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="docs/user-guide.md">User guide</a> ·
  <a href="docs/troubleshooting.md">Troubleshooting</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/demo-dark.avif" type="image/avif">
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/demo-dark.webp" type="image/webp">
    <source srcset="docs/images/demo-light.avif" type="image/avif">
    <img src="docs/images/demo-light.webp" width="460" style="max-width: 100%" alt="The Hue Lights panel opening from the menu bar. One light is dragged dimmer, then brighter and cooler, then warm. A second light is tapped on. A third light sweeps through the colours. The panel then switches to one shared pad, where one light is dropped onto a group and all three lights are moved together.">
  </picture>
</p>

## One gesture, every setting

Each light gets a **light pad**. Its icon is the handle: **up and down is brightness, sideways is the white tone** (or the hue, in colour mode). A single drag sets both, and you see the light glow in its own colour as you go.

<table>
  <tr>
    <td width="33%" valign="top">
      <h3>🎚️ Drag, don't hunt</h3>
      No sliders to juggle. Tap the icon to switch a light on or off, drag it to change it, or tap anywhere on the pad to jump there.
    </td>
    <td width="33%" valign="top">
      <h3>🎯 Presets that snap</h3>
      An engraved grid marks Candle to Daylight and Night to Full. Get close and the light snaps into place, with a haptic tick on Force Touch trackpads.
    </td>
    <td width="33%" valign="top">
      <h3>🌈 White and colour</h3>
      Colour bulbs switch between white tones and any hue, with saturation from pale to vivid. Switching back restores what you had.
    </td>
  </tr>
  <tr>
    <td valign="top">
      <h3>🫧 All lights on one pad</h3>
      Swipe sideways for a shared pad. Drop one light onto another to group them, then move a whole room at once. Groups are remembered.
    </td>
    <td valign="top">
      <h3>🔥 Effects</h3>
      Candle, Fireplace, Prism, Sparkle, Opal and more, on the bulbs that support them. White-only bulbs get Candle and Fireplace.
    </td>
    <td valign="top">
      <h3>🪶 Light on your Mac</h3>
      Nothing talks to your lights while the panel is closed: no connections, no scanning, no CPU. Reopen within 30 seconds and it's instant.
    </td>
  </tr>
</table>

## Two ways to see your lights

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/cards-dark.png">
    <img src="docs/images/cards-light.png" width="49%" alt="A card per light: each light's pad sets brightness (up and down) and white tone or colour (sideways). One card is open, showing colours, effects, icon, rename and remove.">
  </picture>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/all-lights-dark.png">
    <img src="docs/images/all-lights-light.png" width="49%" alt="All lights on one pad: three lights in one group share a single orb, which sets them all together.">
  </picture>
</p>
<p align="center"><sub><b>A card per light</b> for fine control (left) · <b>one shared pad</b> for the whole room (right). Swipe sideways to switch.<br>Both follow your Mac's light or dark appearance, and so do these images.</sub></p>

## Gestures at a glance

| Do this | And this happens |
|---|---|
| **Tap** a light's icon | It turns on or off, and keeps its setting |
| **Drag** the icon up or down | Brightness |
| **Drag** it sideways | Warm ↔ cool white, or the hue in colour mode |
| **Tap** anywhere on the pad | The light moves there and turns on |
| **Swipe** sideways (or Shift + scroll) | Switch between the cards and the shared pad |
| **Drop** a light onto another *(shared pad)* | They become a group and move together |
| **Hold** a group *(shared pad)* | Its lights fan out, so you can drag one out |
| **↑ ↓ ← →**, **Space**, **Esc** | Brightness, tone, on/off, close |

## Quick start

You need a Mac with Bluetooth, Philips Hue lights with Bluetooth (look for the Bluetooth logo on the box), and [uv](https://docs.astral.sh/uv/) (`brew install uv`).

```sh
git clone https://github.com/ilias-mi/hueble.git && cd hueble
uv sync                 # install dependencies
./make_app.sh           # build ~/Applications/Hue Lights.app (add --login to start it at login)
open ~/Applications/Hue\ Lights.app
```

Then:

1. **Click the lightbulb** in the menu bar and allow Bluetooth when macOS asks.
2. **Click Add Light**, then **Add** next to each light found.
3. **Pair each light once.** In the Hue app, go to **Settings → Voice assistants → Amazon Alexa** (or Google Home) and tap **Make visible**. Then click **Pair** on the light's card and **Connect** in the macOS dialog.

That's it. Something not working? See [Troubleshooting](docs/troubleshooting.md).

## Private by design

Hue Lights talks to your lights over Bluetooth and to nothing else. It has no network code and no telemetry, and the panel runs under a content security policy that blocks all network access. Settings stay in one file only you can read. The App Store build is sandboxed with just Bluetooth access. Details are in [Security](docs/security.md).

## Documentation

- **Using it:** [User guide](docs/user-guide.md) · [Troubleshooting](docs/troubleshooting.md)
- **How it works:** [Architecture](docs/architecture.md) · [Bluetooth and HueBLE](docs/bluetooth.md) · [The panel UI](docs/panel.md) · [Security](docs/security.md)
- **Working on it:** [Development](docs/development.md) · [Releasing to the Mac App Store](docs/releasing.md)

<details>
<summary><b>Project layout</b></summary>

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

</details>

<p align="center"><sub>Built on <a href="https://github.com/flip-dots/HueBLE">HueBLE</a>. Not affiliated with or endorsed by Signify or Philips Hue.</sub></p>
