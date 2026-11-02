# Bluetooth and HueBLE

The app controls lights through [HueBLE](https://github.com/flip-dots/HueBLE), which uses bleak, which uses CoreBluetooth on macOS. HueBLE was written mainly for Linux and Home Assistant; this page covers what is different on macOS and what the app does about it.

## Addresses

On macOS, bleak addresses are CoreBluetooth UUIDs, not MAC addresses, and they differ from one Mac to another. A saved address only works on the Mac that saved it. `LightCtl._connect` resolves it with `BleakScanner.find_device_by_address` (timeout `hue.FIND_TIMEOUT`, 15 s) the first time, then keeps the `HueLight` object, so later connections need no scan.

## `hue.HueLight`

Always use `hue.HueLight`, not `HueBLE.HueBleLight`. HueBLE has two problems the subclass fixes:

- **Capabilities.** HueBLE decides a light "supports colour" if it has stored an xy value. `HueLight` takes capabilities from the GATT characteristics the light offers instead (`_caps`, set in `_determine_services`).
- **The effects characteristic.** HueBLE decodes it by length. A white-only bulb running an effect replies with 12 bytes (on, brightness, effect, speed), which HueBLE reads as "colour + xy": the bulb seemed to support colour, and the effect read as none. `HueLight` parses it as tag-length-value items (`parse_effect_state`), both when polled and in notifications.

It also wraps `start_notify` while HueBLE subscribes, because bleak refuses a second subscription to the same characteristic.

## Pairing

HueBLE can't pair on macOS, and `authenticated` is always `None` there. An unpaired light connects fine, but reads fail with `GATT Protocol Error: Insufficient Authentication`, which HueBLE reports as `Unable to read from "<name>" after 3 attempts`. `hue.needs_pairing(e)` recognises these errors anywhere in the exception chain.

macOS shows its pairing prompt when the app reads an encrypted characteristic, but only if the light is in pairing mode ("Make visible" in the Hue app). Once pairing has failed on a connection, macOS never tries again on that connection. So `LightCtl.pair`:

1. drops the light object, finds the device again and connects (a fresh connection),
2. polls the state for up to `PAIR_ROUND` (20 s), which triggers the prompt,
3. starts over until `PAIR_TIMEOUT` (120 s) is reached.

On success it reconnects once, so HueBLE subscribes to every characteristic (subscribing may have failed on the unauthenticated connection). `_connect` also drops the light object when it finds the light isn't paired. Pressing Pair again restarts; `cancelPair` and `remove` cancel the running attempt (`pair_future`).

## Value ranges

- **Brightness** is 1–254, not percent. Convert with `hue.pct_to_bri`.
- **Colour temperature** is in whole mireds (153–500). Kelvin doesn't round-trip: 2300K reads back as 2299K. `menubar.round_kelvin` rounds readings to the panel's 50K step, so every readout agrees.
- **Colour** is CIE xy. `hue.parse_colour` accepts a name or a hex value; `hue.kelvin_to_xy` converts a white tone to xy.
- HueBLE's `set_*` methods connect automatically.

## White ranges per light

Lights reach different white ranges (for example down to 2000K or only 2200K), but HueBLE's `minimum_mireds` and `maximum_mireds` are hard-coded guesses. So the app learns each light's range:

1. One second after the last `temp` command, `LightCtl._learn_limits` reads the temperature back. A new temperature command cancels a pending check, and a check stores nothing if a newer temperature was asked for since. (A check left over from before a white fade once read the bulb paused mid-fade and stored 2350K as a warm limit for a bulb that reaches 2000K.)
2. If the light clamped the requested value, that's its limit. It's stored in `cfg["limits"]`, and `temp_range()` uses it.
3. The reading is only trusted in white mode (in colour mode, xy reads (0,0) or (1,1)), with no effect running, and when two reads 0.4 s apart agree.
4. `hue.plausible_limits` drops limits no Hue light has: a warm end outside 2000–2500K or a cool end outside 4000–6500K. It applies both when learning and in `load_config`. (A colour-mode misread once stored a cool limit of 2200K, which locked a light out of its white range.)

5. **Edges correct themselves.** Asking for a light's learned edge asks it for the furthest any Hue light goes (500 or 153 mireds, `LightCtl._temp_target`). The light stops at its real limit, which looks the same if the learned limit is right, and step 2 learns the real one if it isn't. Without this, a limit learned too narrow was permanent: the pad never goes past it, so nothing ever asked for more.

Each card uses its own light's range. The shared pad uses `PanelController.widest_temp_range()`, the union of the connected lights' ranges. The panel still never asks a light for more than it can do: `setLights` clamps the value to each light's own `range`.

## Fading between whites

A colour bulb fades between two whites in a straight line across the colour chart, which cuts inside the curve of whites. A big jump therefore passes through a colour: violet from warm to cold white, red from cold to warm.

For a colour bulb that's on and showing white, `LightCtl._walk_temp` sends a change of more than `CT_STEP` (30 mireds) as a walk of short steps. Each step goes out with `hue.set_colour_temp_fade`, which sets the fade time through the combined control characteristic (the effects one): tag `03` is the temperature (2 bytes, mireds) and tag `05` the fade time (2 bytes, in 100 ms units; 0 = at once). Each step fades over exactly the time until the next one (`CT_STEP_TENTHS`), so the bulb glides at an even pace, and a full warm-to-cold change takes about 1.2 s. A newer value cancels the walk, and the next walk starts from where this one left the bulb (`walk_at`), because the bulb reports its temperature only every 0.4 s or so.

What didn't work, tried on a real bulb: steps with the bulb's own fade (a plain temperature write fades over about 0.4 s). Steps far enough apart for the bulb to keep up made it visibly pause at each one. Faster steps outran it, so it cut across the chart again and the colours came back.

## Effects

`hue.set_effect` sends effect commands. The command carries the light's colour or temperature, and HueBLE's helpers always need one.

- A **white-only bulb** with effects has neither colour nor temperature; reading its temperature fails. It gets a hand-built command of tag-length-value items: `0101` on, `0201` brightness, `0601` effect (0 = none), `0801` speed.
- A **colour bulb showing white** reads xy (1, 1), which must never be sent back as a colour. White goes out as a temperature, and a colour effect started from white uses `kelvin_to_xy`.
- Only Candle and Fireplace are offered on lights without colour (`hue.effects_for`, sent per light as `effects`).

## Commands and failures

`hue.apply(light, cmd, args)` runs one command: `on`, `off`, `bri`, `temp`, `color` or `effect`. It returns a message if the light can't do it (for example "this light does not support colour").

`LightCtl.run` serialises commands with the light's lock. If a command fails:
- and the light is **disconnected**, the light is marked `connection lost`;
- and the light is **still connected** (it refused the command), the panel shows "<name>: that didn't work" and the light stays usable.

Failures are logged as warnings.

## Reconnection

HueBLE reconnects dropped connections on its own. While it does, the snapshot's `link` is false and the card shows "Reconnecting…". Disconnects made by `LightCtl.sleep` are expected, so HueBLE doesn't reconnect after them.
