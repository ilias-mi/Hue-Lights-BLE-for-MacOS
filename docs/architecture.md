# Architecture

Hue Lights is a Python menu bar app. AppKit (through PyObjC) provides the menu bar icon and a popover; the popover shows the panel (`panel.html`, `panel.css` and `panel.js`, joined into one page) in a WKWebView; Bluetooth runs on an asyncio loop in a background thread, using [HueBLE](https://github.com/flip-dots/HueBLE) on top of bleak and CoreBluetooth.

```
 menu bar icon ──click──▶ NSPopover ─ WKWebView ─ panel page (panel.html + .css + .js)
                                          │  ▲
              post(action, data) ─────────┘  │  window.render(state)
                     ▼                       │
            ScriptBridge ──▶ PanelController ┘        (main thread)
                                │   ▲
                 worker.submit  │   │  plain attributes, read by the 0.3s timer
                                ▼   │
            Worker loop ─ LightCtl × n ─ hue.HueLight (HueBLE) ─ CoreBluetooth   (background thread)
```

## Files

| File | Role |
|---|---|
| `menubar.py` | The app: Cocoa glue, app state, the message handler, and Bluetooth connection management |
| `hue.py` | Shared helpers: config, colour and temperature conversion, the command dispatcher, and `HueLight` (HueBLE fixes) |
| `panel.html`, `panel.css`, `panel.js` | The UI: markup, styles and script, joined into one self-contained page by `panel_html` |
| `tools/snapshot_panel.py` | Renders the panel offscreen to PNG with mock or real state |
| `tools/make_icon.py` | Renders the bulb drawing to `macapp/HueLights.icns` |
| `make_app.sh`, `macapp/setup.py` | The development build (py2app alias mode) |
| `make_release.sh`, `macapp/entitlements.plist`, `macapp/PrivacyInfo.xcprivacy` | The App Store build; see [releasing.md](releasing.md) |

## Threads

There are two threads, and the rule between them is strict:

- **Main thread**: AppKit and WebKit. Only it touches Cocoa objects, the config and `save_config`. Code runs here in delegate methods, the timer and `ScriptBridge` callbacks.
- **Worker thread** (`Worker`): an asyncio loop running forever. All Bluetooth work is submitted to it with `worker.submit(coro)` or `loop.call_soon_threadsafe`.

Coroutines on the worker only change plain attributes (`status`, `ready`, `message`, `scan_results`, `scanning`). The main thread reads them when it builds the next snapshot. When the worker needs a config change (learned limits), it hands it over with `AppHelper.callAfter`.

## Main classes (`menubar.py`)

### `Worker`
Starts `asyncio.new_event_loop()` in a daemon thread. `submit()` wraps `asyncio.run_coroutine_threadsafe` and logs the coroutine's failure, if any. The loop's exception handler logs errors that nobody waited for (for example HueBLE's own reconnect attempts while a light is off at the switch) as one line each.

### `LightCtl`
One per saved light. It keeps one persistent `hue.HueLight` and an `asyncio.Lock` that serialises everything done to the light.

| Method | Purpose |
|---|---|
| `connect()` / `_connect()` | Find the device (`BleakScanner.find_device_by_address`) if there's no light object yet, connect, poll the state. Sets `status`. |
| `run(cmd, args)` | Run one command through `hue.apply`, connecting first if needed (never while asleep). |
| `send_latest(worker, cmd, value)` | Coalesce slider events: only the latest pending value per command is sent. |
| `pair()` | The pairing loop (see [bluetooth.md](bluetooth.md#pairing)). |
| `wake()` / `sleep()` | Connect when the panel opens; disconnect after it has been closed for a while. |
| `_learn_limits()` | Learn the light's white range after a temperature change. |
| `snapshot()` | Plain data for the UI. |

### `PanelController`
The app state: the config (`cfg`), the `LightCtl`s, scan results, the panel message. It:
- handles every message from the page (`handle`)
- pushes state to the page (`push`), only when the JSON changed
- manages the life cycle: `activate()` when the panel opens, `deactivate()` when it has been hidden for `SLEEP_AFTER` seconds
- retries unreachable lights every 20 seconds while active (`retry_unreachable`)

### Cocoa glue
- `AppDelegate` creates the status item, the WKWebView, the popover and the Quit menu. Left click toggles the popover; right click shows the menu. While the popover is open, a 0.3 s `NSTimer` (`tick_`) refreshes the icon and pushes state. `popoverDidClose_` stops the timer and schedules sleep.
- `ScriptBridge` is the `WKScriptMessageHandler` named `hue`; it passes each message to `PanelController.handle`.
- `NavGuard` is the navigation delegate: the web view may only show `panel.html`.
- `panel_html()` builds the page: `panel.html` with `panel.css` and `panel.js` written into it, and the content security policy tightened from `'unsafe-inline'` to the SHA-256 of that script. It raises rather than load anything unexpected.

## The page protocol

### Page → Python

The page calls `post(action, data)`, which sends `{"action": …, …data}` to `window.webkit.messageHandlers.hue`. `PanelController.handle` validates every field before use: the page is the boundary to code that talks to the lights and writes the config.

| Action | Fields | Effect |
|---|---|---|
| `ready` | | The page loaded: push the full state. |
| `resize` | `height` | Resize the popover (capped at the screen and `PANEL_MAX_HEIGHT`). |
| `power` | `alias`, `on` | Turn a light on or off. |
| `bri` | `alias`, `value` (1–100) | Brightness, coalesced. |
| `temp` | `alias`, `kelvin` (2000–6500) | White tone, coalesced. |
| `colour` | `alias`, `value` (`#rrggbb`) | Colour, coalesced. |
| `effect` | `alias`, `name` | Start an effect, or `none`. |
| `pair` / `cancelPair` | `alias` | Start or cancel pairing. |
| `reconnect` | `alias` | Retry connecting. |
| `rename` | `alias`, `name` | Rename (cleaned, unique). |
| `remove` | `alias` | Remove the light (also from its group). |
| `icon` | `alias`, `icon` | Set the light's icon. |
| `layout` | `page` (1 or 2) | Remember the layout. |
| `groups` | `groups` (lists of addresses) | Remember layout 2's groups. |
| `scan` | | Scan for new lights. |
| `add` | `address` | Add a light the last scan found. |
| `haptic` | | A snap: haptic feedback on Force Touch trackpads. |
| `close` / `quit` | | Close the popover / quit the app. |

Actions that change Python's state end with a `push()`. The ones in `UNCHANGED_BY` (`bri`, `temp`, `colour`, `resize`, `haptic`) don't: sliders send them about 60 times a second while dragging, the page already shows the new value, and what the light then reports reaches the page with the next timer push.

### Python → page

`push()` calls `window.render(state)` with `PanelController.snapshot()`:

```js
{
  lights: [{
    alias, id /* address */, icon, status, ready,
    // only when ready:
    link,            // false while HueBLE reconnects
    on, bri,         // bri in percent
    kelvin,          // rounded to 50K
    mode,            // "ct" or "xy"
    xy,              // [x, y] or null
    effect, effects, // current effect and the ones this light offers
    range,           // [warmest, coolest] kelvin
    supports: { ct, xy, fx },
  }],
  scan: { scanning, results: [{ name, address }], done },
  message,           // shown for 4 seconds
  presets, colours, effects,
  tempRange,         // warmest to coolest of any connected light (layout 2)
  layout, groups,
}
```

Lights are sorted connected first, then by name (case-insensitive).

## Life cycle and energy

The app starts asleep: no connections, no scans.

1. **Panel opens** (`statusClicked_`): `activate()` connects every light (`LightCtl.wake`, reusing the light object, so no Bluetooth scan) and starts `retry_unreachable`. The first time, with no lights saved, it starts a scan. The timer starts.
2. **Panel closes** (`popoverDidClose_`): the timer stops at once. `SLEEP_AFTER` (30) seconds later, unless the panel reopened, `deactivate()` cancels the retries and runs `LightCtl.sleep`: commands already sent finish, limit learning is cancelled, and the light is disconnected (an expected disconnect, so HueBLE doesn't reconnect on its own).
3. `wake` and `sleep` check `awake()` again under the light's lock, so quick close/reopen sequences can't race. `run()` never connects while asleep. A pairing the user started keeps running, and its light sleeps afterwards.

Measured while hidden: 0% CPU and no wakeups.

## Connection statuses

`LightCtl.status` holds a short code; the panel maps it to text in `STATUS_TEXT` (see [troubleshooting.md](troubleshooting.md#light-statuses)).

| Code | Set when |
|---|---|
| `waiting…` | Initially, and after sleep |
| `connecting…` | `_connect` started |
| `connected` | Connected and polled |
| `not found` | The device wasn't found |
| `connection failed` | Connecting failed for another reason |
| `connection lost` | A command failed and the light is disconnected |
| `not paired` | Authentication failed (`hue.needs_pairing`) |
| `pairing…`, `pairing… not found` | During `pair()` |

`retry_unreachable` retries `not found`, `connection failed` and `connection lost`, never `not paired`.

## Configuration

`hue.load_config()` reads `~/.config/hueble/lights.json` and validates every entry (`valid_address`, `clean_name`, `ICON_NAME`, `plausible_limits`, `clean_groups`), so a damaged or hand-edited file can't put anything odd into the app; an unreadable file is moved to `lights.json.corrupt`. `hue.save_config()` writes atomically (temporary file opened with `O_NOFOLLOW`, then rename) with mode 0600. See [security.md](security.md). The keys are described in the [user guide](user-guide.md#settings-file). An older `"default"` key is ignored and dropped on the next save.

## Logging

`menubar.main()` sets the root logger to WARNING and the `HueBLE` logger to ERROR (the library logs noisy warnings on macOS). When running as the `.app` (`sys.frozen`), stdout and stderr go to `~/Library/Logs/hue-lights.log`, rotated at 1 MB.
