# User guide

Hue Lights is a menu bar app for Philips Hue **Bluetooth** lights. It talks to the lights directly from your Mac, with no Hue Bridge.

- [Install](#install)
- [Adding lights](#adding-lights)
- [Pairing a light](#pairing-a-light)
- [The panel](#the-panel)
- [Layout 1: a card per light](#layout-1-a-card-per-light)
- [Layout 2: one pad for all lights](#layout-2-one-pad-for-all-lights)
- [Keyboard](#keyboard)
- [Connections and energy use](#connections-and-energy-use)
- [Settings file](#settings-file)

## Install

You need:
- a Mac with Bluetooth turned on
- Philips Hue lights that support Bluetooth (the Bluetooth logo on the box, or "Bluetooth" in the light's details in the Hue app)
- [uv](https://docs.astral.sh/uv/) to build from source (`brew install uv`)

```sh
cd ~/dev/hueble
uv sync                 # install dependencies
./make_app.sh           # build ~/Applications/Hue Lights.app
open ~/Applications/Hue\ Lights.app
```

A lightbulb appears in the menu bar. The first time you open the panel, macOS asks for Bluetooth permission. Allow it, or the app can't find any lights.

To start the app when you log in, build it with `./make_app.sh --login`, which also adds it to your Login Items.

This build runs the code straight from the project folder. If you move the folder, run `./make_app.sh` again.

## Adding lights

1. Click the lightbulb in the menu bar.
2. Click **Add Light** at the bottom of the panel. The app scans for about 8 seconds and lists the Hue lights it finds nearby that aren't added yet.
3. Click **Add** next to a light. It gets the name it advertises, which you can change later.

The very first time you open the panel, with no lights saved, the app starts this scan on its own.

## Pairing a light

Your Mac has to be paired with a light once before it can control it. A light that isn't paired shows **Not paired** on its card, with a **Pair** button.

Hue lights only accept a new pairing while they're in pairing mode:

1. In the Hue app, go to **Settings → Voice assistants → Amazon Alexa** (or Google Home) and tap **Make visible**.
2. In the panel, click **Pair** on the light's card.
3. Click **Connect** in the macOS dialog that appears.

Pairing keeps trying for two minutes, each time on a fresh connection, so you can also make the light visible after clicking Pair. If it fails, make the light visible and click **Pair** again; there's no need to restart the app or remove the light. **Cancel** stops a running attempt.

## The panel

Click the lightbulb to open the panel and click it again (or press **Esc**) to close it. Right-click the lightbulb for **Quit**. The lightbulb is filled in while any light is on.

At the bottom of the panel:
- **Add Light** scans for new lights.
- Short messages (such as "Added Desk") appear for a few seconds.
- The power button quits the app.

The panel follows your Mac's light or dark appearance.

**Two layouts.** Swipe sideways anywhere in the panel (two fingers, or Shift + mouse wheel), or click the two layout switches at the top, to switch between one pad for all lights (left, a square) and a card per light (right, stacked bars). The panel always settles on one of them and remembers the one you used last.

## Layout 1: a card per light

Each light has a card. Connected lights come first, then the others, each in alphabetical order.

### The light pad

The main control on every card is the **light pad**. The light's icon sits on it at the light's current setting:
- **Up and down is brightness** (top = 100%).
- **Left and right is the white tone** (left = warm, right = cool) in white mode, or **the hue** (red → violet) in colour mode.

What you can do:
- **Tap the icon** to turn the light on or off. The icon keeps its place, so turning the light back on restores its setting.
- **Drag the icon** to change brightness and tone together. A mostly vertical drag only changes brightness, so a light showing a colour stays that colour unless you also move sideways.
- **Tap anywhere else** on the pad to move the light there and turn it on.

The icon glows in the light's colour and lights up the pad around it, more brightly at higher brightness. When the light is off, the icon is an unlit glass orb.

While you adjust, a small readout shows the values, for example "64% · 2700K Warm" or "64% · Teal", and fades out when you let go.

### Presets

A faint engraved grid marks the presets:
- **Vertical lines**: white presets Candle (2000K), Warm (2700K), Soft (3000K), Neutral (4000K), Cool (5000K) and Daylight (6500K), limited to what the light can reach. In colour mode they mark the named colours instead.
- **Horizontal lines**: brightness presets Night (1%), Dim (25%), Medium (50%), Bright (75%) and Full (100%).
- **Sinks** where the lines cross: click one to jump to that combination.

Clicking or dragging near a line snaps to it, with a light haptic click on Force Touch trackpads. The grid catches the lamp's light: lines glow near the icon, and hovering lights up what a click would land on.

### White and colour

Colour bulbs have a **White / Colour** switch above the pad.
- In **Colour**, the pad's sideways axis is the hue, and a bar below the pad sets the **saturation** (pale → vivid).
- Switching back to **White** restores the last white tone, and switching to **Colour** restores the last colour you picked.

### More settings

Click **⌄** on a card for:
- **Colours** (colour bulbs only): swatches and a custom colour picker. The current colour is ringed.
- **Effect** (newer bulbs only): a switch that turns the last used effect on or off. While it's on, the effects (Candle, Fireplace, Prism and more) appear in a row you can scroll sideways with a trackpad swipe, Shift + mouse wheel, or click and drag. White-only bulbs offer Candle and Fireplace.
- **Icon**: choose the light's icon from light fixtures (bulb, desk lamp, pendant, lightstrip, …) and rooms and things (bedroom, kitchen, TV, …). The icons scroll sideways in two rows.
- **Rename** and **Remove**. Remove asks you to click again to confirm.

The status next to a light's name stays empty unless there's something to say, such as an effect running or **Reconnecting…**.

A light that isn't connected shows **Pair** or **Retry** instead of a pad.

## Layout 2: one pad for all lights

Every connected light is on one taller pad. Lights in a **group** are set together and share one icon, with a count.

- **Drag** a light or group to set it, as on a card.
- **Drop** it onto another to group them. The lights you dropped take that group's setting.
- **Hold** a group: its lights fan out around it. Drag one out to take it out of the group (it's set to where you drop it), or onto another group to move it there. Tap one to open its settings.
- **Tap** a light or group to select it and show its settings below the pad: on/off, and
  - for a light, the same settings as a card's **⌄** (colours, effect, icon, rename, remove)
  - for a group, its lights (tap a light's icon to turn it on or off, or its name for its own settings) and colours for all of them
- **Tap an empty spot** and the nearest light or group moves there. Hovering shows which one (a dashed ring and a dashed line to where it would land) and the presets it would snap to.
- **White / Colour** switches the pad between tone and colour. The colour view only shows lights that can make colours. In a group that also has white-only bulbs, the colour lights form a group of their own while you're in Colour, and rejoin their group (taking its white) when you switch back to White.

The white range on this pad runs from the warmest to the coolest any connected light reaches. A light stops at its own limit, so at the far ends lights in a group can differ. Each light's warmest and coolest value also gets its own line on the grid, which works like a preset.

Moving a group leaves its lights that are off alone: they stay off and keep their setting. Only a group that's completely off turns on when you move it.

**Groups are remembered**, also across restarts. A light that's off at the switch keeps its group. The very first time, all connected lights start in one group, and a light you add later gets a group of its own. Removing a light takes it out of its group.

## Keyboard

| Key | Action |
|---|---|
| ↑ / ↓ | Brightness |
| ← / → | White tone, or hue in colour mode |
| Shift + arrows | Bigger steps |
| Space | Turn on or off |
| Esc | Close the panel |

On a card, the keys act on the focused light pad. On the shared pad, they act on the selected light or group, or the only one.

## Connections and energy use

The app only talks to your lights while the panel is open:
- Opening the panel connects to every light. After a while away this takes a few seconds; reopening within 30 seconds is instant.
- 30 seconds after you close the panel, the app disconnects. While hidden, it sends nothing and uses no CPU.
- While the panel is open, lights that are off at the switch or out of range are retried every 20 seconds. **Retry** tries at once.
- The menu bar icon shows the last known state while the panel is closed.

Changes show in the panel the moment you make them. Commands go to the lights in the background; while you drag, only the latest value is sent, so the lights keep up.

## Settings file

The app saves its settings in `~/.config/hueble/lights.json` (readable by your user only). The panel manages it; you can edit it by hand while the app isn't running:

```json
{
  "lights": { "Desk": "ED4CA1D8-D932-2029-66C4-A1F63B70D0F5" },
  "limits": { "ED4CA1D8-D932-2029-66C4-A1F63B70D0F5": { "max_mireds": 454 } },
  "icons": { "ED4CA1D8-D932-2029-66C4-A1F63B70D0F5": "desk" },
  "layout": 1,
  "groups": [["ED4CA1D8-D932-2029-66C4-A1F63B70D0F5"]]
}
```

| Key | Meaning |
|---|---|
| `lights` | Name → address. On macOS, the address is a CoreBluetooth UUID that is specific to your Mac. |
| `limits` | The learned white range of each light, in mireds (1,000,000 ÷ kelvin; 454 = 2200K). Delete an entry to make the app learn that light's range again. |
| `icons` | Each light's icon. |
| `layout` | The layout last used (1 or 2). |
| `groups` | Layout 2's groups, as lists of addresses. |

A file the app can't read is moved aside to `lights.json.corrupt`, and the app starts with no lights.

### White ranges

Some Hue lights reach 2000K, others stop at 2200K, and lights don't report their range. So the app learns it: a second after you change the white tone, it reads back what the light actually set. If the light stopped short, the app stores that limit and adjusts the pad and presets. It only trusts a stable reading taken in white mode with no effect running, and only limits a real Hue light can have, so a misreading can't lock a light out of its range.
