# Security

Hue Lights is a local app: it talks to lights over Bluetooth and to nothing on the network. This page describes what could go wrong, what protects against it, and what's left.

## What comes from outside

| Source | Can be controlled by | Examples |
|---|---|---|
| Bluetooth advertisements and scans | any device nearby | light names, addresses |
| Light state and notifications | a light, or a device pretending to be one | brightness, colour, effect data |
| The panel's messages | the page (its own script only) | every action in [the protocol](architecture.md#the-page-protocol) |
| The settings file | the user (hand edits) or damage | `~/.config/hueble/lights.json` |

The app has no network access of its own, runs no external code and loads nothing from elsewhere.

## Protections

### The panel (WKWebView)
- **Content security policy**: `default-src 'none'`, so the page can't load or send anything (no network, frames, forms, plugins). Images only from `data:`.
- **Only its own script runs.** `panel_html` writes `panel.css` and `panel.js` into the page and replaces `script-src 'unsafe-inline'` with the SHA-256 of that one script, so injected markup could never run a script or an event handler. The page never loads files, so nothing else in the folder is reachable from it. It fails closed: an unexpected policy, missing tags, or `</script` inside the code raise instead of loading a weaker page. Tests check both (`test_panel_is_one_page_with_its_script_pinned_by_hash`, `test_unexpected_panel_files_dont_load`).
- **No navigation.** `NavGuard` cancels anything but `panel.html` itself; the web view has no UI delegate, so scripts can't open windows.
- **Escaping.** Every name shown in the page goes through `esc()` or `textContent`. Values that aren't escaped come from fixed lists (effect names, preset names, icon names, colours) or are internal numbers (group ids).

### Messages from the page
`PanelController.handle` treats every message as untrusted, even though the page is the app's own:
- numbers are parsed, must be finite, and are clamped (`_int`)
- colours must be `#rrggbb`, effect names one of HueBLE's, icon names `[a-z]{1,20}`
- a light is only addressed by a name that exists; `add` only accepts an address the last scan found
- names are cleaned (`hue.clean_name`: no control or invisible characters such as right-to-left overrides, single spaces, at most 40 characters)
- groups are reduced to known addresses, each once (`hue.clean_groups`)

### Data from lights
- Names from advertisements are cleaned before they're shown or saved; addresses must look like a CoreBluetooth UUID (or a MAC address) to be listed (`hue.valid_address`).
- The effects characteristic is decoded as tag-length-value items that tolerate truncated, oversized and unknown items (`parse_effect_state`).
- Numbers from a light are clamped where they're shown (`round_kelvin`, brightness in percent).
- If a light's state can't be read at all, that light shows as "connection lost" and the panel keeps updating the others (`_light_snapshot`).
- Unknown effect numbers become "none" (HueBLE's `EffectType._missing_`).

### Files
- The settings file is readable by your user only (0600, folder 0700); older installs are tightened on load.
- It's written atomically: a temporary file, synced, then renamed, so a crash can't leave a half-written file. The temporary file is opened with `O_NOFOLLOW`, so a symbolic link planted in its place is refused instead of written through. The log file is opened the same way.
- Every entry is validated on load; an unreadable file is moved aside rather than stopping the app.

### Bluetooth
- Nothing reaches the lights while the panel is hidden.
- Pairing only starts when you press Pair, and the app never retries an unpaired light on its own (each try would show the macOS pairing prompt).
- A light is only added when you click Add for something the scan found.

### The App Store build
Sandboxed, with only the entitlements it needs: Bluetooth, and outgoing connections, which WKWebView needs to show any page in a sandbox. The page's content security policy still blocks all network access.

## Remaining risks

- **Anyone in Bluetooth range can advertise as a Hue light.** The scan lists it, and adding it is your choice; check the name and that the number of lights found makes sense. A fake device doesn't need to pair (it can allow reads without encryption). Once added, it can only show odd values on its own card, and every value it sends is checked as above.
- **Other software running as your user** can read and change the settings file, as with any app's settings. The file holds no secrets: light names, addresses and preferences.
- **HueBLE and bleak** parse Bluetooth data before this app sees it. They're pinned in `uv.lock`; update them deliberately and check their changes.
- The transparent panel uses WebKit's `drawsBackground` key, which isn't public API. It's not a security risk, but App Review may question it (see [releasing.md](releasing.md)).
