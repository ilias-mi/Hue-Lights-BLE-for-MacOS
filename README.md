# Hue Lights

A menu bar app for controlling Philips Hue **Bluetooth** lights from your Mac, with no Hue Bridge needed. Click the lightbulb in the menu bar to turn lights on and off and set brightness, white tone, colour and effects.

Built on [HueBLE](https://github.com/flip-dots/HueBLE).

## Requirements

- macOS with Bluetooth turned on
- [uv](https://docs.astral.sh/uv/) (`brew install uv`)
- Philips Hue lights that support Bluetooth

## Quick start

```sh
cd ~/dev/hueble
uv sync                 # install dependencies
./make_app.sh           # build ~/Applications/Hue Lights.app
open ~/Applications/Hue\ Lights.app
```

On first launch, macOS asks for Bluetooth permission. Allow it, or the app can't find any lights.

To start the app automatically when you log in:

```sh
./make_app.sh --login
```

## Pairing a light (one time per light)

Before your Mac can control a light, the two have to be paired. Hue lights only accept a new pairing while they are in **pairing mode**:

1. In the Hue app, go to **Settings → Voice assistants → Amazon Alexa** (or Google Home) and tap **Make visible**.
2. In the panel, press **Pair** on the light's card.
3. Click **Connect** in the macOS dialog that appears.

An unpaired light shows **"Not paired"** on its card.

## Menu bar app

Click the lightbulb in the menu bar to open the Lights panel. Right-click it to quit.

The panel opens straight onto your lights. At the bottom, **Add Light** scans for nearby lights and lists new ones with an **Add** button, and the power button quits the app. Short status messages appear between the two. Press **Esc** to close the panel.

**One control per light: the light pad.** Every card (All Lights and each light) has a pad where the light's icon sits at its current setting:
- **Up and down is brightness** (top = brightest). **Left and right is colour temperature** (left = warm, right = cool).
- **Tap the icon** to turn the light on or off. It keeps its place, so turning it back on restores the setting.
- **Drag the icon** to change brightness and warmth together. Dragging straight up or down only changes brightness, so a light showing a colour stays that colour unless you also move sideways.
- **Tap anywhere else on the pad** to move the light there and turn it on.
- The icon glows in the light's colour and lights up the pad around it, more brightly at higher brightness. When off, it's an unlit glass orb on a dark pad.
- Numbers appear only while you adjust: a small readout shows e.g. "64% · 2700K Warm" and fades out when you let go.
- A faint grid marks the presets: vertical lines for the white presets (Candle, Warm, Soft, Neutral, Cool, Daylight) and horizontal lines for brightness (Night 5%, Dim 25%, Medium 50%, Bright 75%, Full 100%). Where lines cross sit small sinks that catch the light from the lamp, so a soft glow follows it across the grid. Click a sink to jump to that combination, or click near a line to snap that axis; dragging near them snaps too, with a light haptic click on Force Touch trackpads. The readout names the presets (e.g. "75% Bright · 2700K Warm"), and hovering lights up what a click would land on.
- Keyboard: ↑/↓ brightness, ←/→ warmth (hold Shift for bigger steps), Space toggles.

**All Lights** works the same for every light at once. Its pad only covers the temperature range every light can reach (Candle is 2200K if one light can't go warmer), and small dots show where each light currently sits.

**Light cards**: the light's name sits quietly in the background of its pad (the icon passes in front of it), with a small status only when there's something the design doesn't already show (Colour, an effect, Reconnecting…). Click **›** in the pad's corner to expand:
- colour swatches and a custom colour picker (colour bulbs only); the current colour is ringed
- effects such as Candle, Fireplace and Prism (newer bulbs only), in one row you can scroll sideways with a sideways trackpad swipe, Shift+mouse wheel, or click-and-drag
- **Icon** (bulb, desk lamp, table/floor lamp, pendant, ceiling light, spotlight, light bar, lightstrip, candle bulb, globe, lantern and a few more), **Rename** and **Remove** (Remove asks you to click again to confirm)

A light that isn't connected shows **Pair** or **Retry** instead of a pad.

The panel updates the moment you drag or click. Commands go to the lights in the background, and while you drag only the latest value is sent, so the lights keep up. The app keeps its Bluetooth connections open, and the menu bar icon is filled in while any light is on. The panel follows your Mac's light or dark appearance.

To run the app from the terminal while developing, use `uv run hue-menubar`. Logs from the `.app` go to `~/Library/Logs/hue-lights.log`.

## Configuration

Saved lights are stored in `~/.config/hueble/lights.json`. The panel manages this file, but you can also edit it by hand while the app isn't running:

```json
{
  "lights": { "Desk": "ED4CA1D8-D932-2029-66C4-A1F63B70D0F5" },
  "limits": { "ED4CA1D8-D932-2029-66C4-A1F63B70D0F5": { "max_mireds": 454 } },
  "icons": { "ED4CA1D8-D932-2029-66C4-A1F63B70D0F5": "desk" }
}
```

`limits` holds learned colour-temperature limits, in mireds (1,000,000 ÷ kelvin; 454 = 2200K). Delete an entry to make the app learn that light's range again.

On macOS, a light's address is a CoreBluetooth UUID rather than a MAC address, and it is specific to your Mac.

### Colour temperature ranges

Some Hue lights reach 2000K, others stop at 2200K. Lights don't report their range up front, so the app learns it. After a temperature change, it reads back what the light actually set. If the light clamped the value, the app remembers the limit (stored under `"limits"` in `~/.config/hueble/lights.json`) and adjusts the pads and presets. If you set the All Lights temperature before a limit is known, the app re-sends the value once the limit is learned, so the lights still end up matching.

## Troubleshooting

| Problem | Fix |
|---|---|
| Scan finds nothing | Check that Bluetooth is on and that Hue Lights has Bluetooth permission in System Settings → Privacy & Security → Bluetooth. Lights must be powered and in range. |
| "Not paired" | Pair the light (see above). |
| "Not reachable" / "Connection lost" | The light is off at the switch or out of range. The app retries every 20 seconds on its own; press **Retry** to try right away. |
| App doesn't appear | Check that it's running (`pgrep -fl "Hue Lights"`), then look at `~/Library/Logs/hue-lights.log`. If your menu bar is full, the icon may be hidden behind the camera notch: quit some menu bar apps. Also check System Settings → Menu Bar. Run `./make_app.sh` again if you moved the project folder. |

## Project layout

| File | Purpose |
|---|---|
| `hue.py` | Helpers: saved-light config, colour/temperature conversion, and `apply()`, which sends a command to a light |
| `menubar.py` | Menu bar app: status item and popover (PyObjC), plus a background asyncio thread for Bluetooth |
| `panel.html` | The panel UI (HTML/CSS/JS) shown inside the popover |
| `tools/snapshot_panel.py` | Renders the panel to PNG images (light and dark) for checking UI changes |
| `make_app.sh` | Builds `~/Applications/Hue Lights.app` with py2app (alias mode, so it runs code straight from this folder; relaunch the app after editing) |
| `macapp/setup.py` | py2app build config (bundle ID, `LSUIElement`, Bluetooth usage text) |
| `pyproject.toml` | uv project; defines the `hue-menubar` command |
