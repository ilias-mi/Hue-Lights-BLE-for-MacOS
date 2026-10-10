# Development

## Setup

```sh
brew install uv
uv sync                  # creates .venv with the dependencies (managed by uv; don't use pip)
```

Requirements: macOS, Python 3.12+ (uv installs it), and Xcode's command line tools for building the app.

Dependencies (`pyproject.toml`): `hueble` (pulls in bleak) and `pyobjc-framework-webkit`. Development: `py2app` and `pytest`.

## Running

| Command | What it does |
|---|---|
| `uv run hue-menubar` | Run the app from the terminal; output goes there. |
| `./make_app.sh` | Build `~/Applications/Hue Lights.app` (alias mode) and stop the running copy. |
| `./make_app.sh --login` | The same, and add it to your Login Items. |
| `open ~/Applications/Hue\ Lights.app` | Start the built app. |
| `pkill -f "Hue Lights.app/Contents/MacOS"` | Stop it. |
| `./make_release.sh` | The self-contained, sandboxed build in `dist/`; see [releasing.md](releasing.md). |

### Alias mode

`make_app.sh` builds with py2app in alias mode (`-A`): the bundle is a real macOS app, but it runs `menubar.py`, `hue.py` and the panel files straight from the project folder, using the project's `.venv`. After editing, relaunch the app; there's no need to rebuild. Moving the project folder breaks the app until you rebuild it.

Why a real app bundle at all: on current macOS, menu bar items are drawn by a system agent, and a process without a bundle identity (for example a shell script that runs `python`) never gets its status item shown. Don't go back to a shell-script launcher.

`macapp/setup.py` lives in `macapp/` because py2app fails when run from the project root (it picks up `pyproject.toml`: "install_requires is no longer supported").

`make_app.sh` also renders the app icon with `tools/make_icon.py` (to `macapp/HueLights.icns`, gitignored). Alias builds link to that file, so don't delete it.

## Verifying changes

### Tests

```sh
uv run pytest
```

`tests/` runs in a few seconds, with no Bluetooth and no window. It covers:
- `test_hue.py`: the settings file (round trip, permissions, rejecting odd entries, a corrupt file, a planted symbolic link, non-ASCII names), name cleaning, address checks, colour maths, and the light's binary formats (`parse_effect_state` with bad data, the fade command).
- `test_menubar.py`: every page message's validation, that slider messages don't resend the state, adding only scanned lights, groups, rename and icons; the temperature walk (steps and pace, when it doesn't walk, being cut short, where the next walk starts); and the safety nets (one broken light, background failures logged, the panel script pinned by its hash).

`tests/conftest.py` points `hue.CONFIG_PATH` at a temporary folder for every test, so the real settings are never touched, and provides `FakeLight`, which records what would be sent to a light.

Add a test with every fix. Behaviour that needs real lights or a real window is checked as below.

### Pure helpers
Call them directly:

```sh
uv run python -c "import hue; print(hue.parse_colour('red'), hue.parse_temp('warm'))"
```

### Bluetooth behaviour
Build a `PanelController`, call `activate()` as opening the panel does, wait until no light is `waiting…` or `connecting…`, and inspect `snapshot()`. Stub `hue.save_config` first so the test doesn't change your settings:

```python
import time, json, hue
hue.save_config = lambda cfg: None
import menubar
c = menubar.PanelController()
c.activate()
while any(l["status"] in ("waiting…", "connecting…") for l in c.snapshot()["lights"]):
    time.sleep(0.5)
print(json.dumps(c.snapshot(), indent=1))
```

Connecting and polling only read from the lights. The running app may hold the same lights; CoreBluetooth shares the connection, so that's fine. Don't change your lights' state while testing unless that's what you're testing. Setting a value a light already has is a safe way to test writes.

### The panel
Render it offscreen with mock state:

```sh
uv run python tools/snapshot_panel.py OUT_DIR [state.json]
```

This writes `panel-light.png` and `panel-dark.png` and prints every message the page posts, including JavaScript errors. For real state, dump `json.dumps(menubar.PanelController().snapshot())` once the lights are connected (with `hue.save_config` stubbed).

An offscreen WKWebView doesn't run CSS animations, transitions or `requestAnimationFrame`, so the snapshot tool disables animations. In the real popover they work. To test scrolling, disable transitions first; real wheel events can be sent with `wv.scrollWheel_(NSEvent.eventWithCGEvent_(CGEventCreateScrollWheelEvent(...)))` on a web view inside a window (needs `uv run --with pyobjc-framework-Quartz`). Synthetic sideways wheel events don't reach WebKit in a test window, so test sideways scrolling with DOM `WheelEvent`s.

## Debugging

- The `.app` writes to `~/Library/Logs/hue-lights.log`.
- Exceptions raised in Cocoa callbacks while starting (for example in `applicationDidFinishLaunching_`) go to the process's native stderr, which is `/dev/null` when launched with `open`. Run the executable directly to see them:
  ```sh
  ~/Applications/Hue\ Lights.app/Contents/MacOS/Hue\ Lights
  ```
- A Python exception inside a WebKit completion handler or navigation delegate aborts the whole process. Look for `python3.12-*.ips` in `~/Library/Logs/DiagnosticReports`; the `lastExceptionBacktrace` shows which callback.

## Rules and pitfalls

### Threads
Only touch AppKit and WebKit objects on the main thread: in delegate methods, the timer, or `ScriptBridge` callbacks. Coroutines on the worker only change plain attributes, which the timer pushes to the page. Config changes and saves happen on the main thread; from the worker, use `AppHelper.callAfter`. See [architecture.md](architecture.md#threads).

### PyObjC
- Methods on `NSObject` subclasses are Objective-C selectors: the number of arguments must match the underscores in the name. Decorate Python-only helpers with `@objc.python_method`.
- To call a block WebKit passes in (such as a navigation decision handler), PyObjC needs its signature: see the `objc.registerMetaDataForSelector` call above `NavGuard`.

### Text encoding
The `.app` runs Python with an ASCII default encoding. Always pass `encoding="utf-8"` when reading or writing text files. `panel.js` contains characters like `…`; a plain `read_text()` once stopped the app from starting (the icon appeared, but clicking it did nothing).

### Shell scripts
The build scripts run under macOS's `/bin/bash` 3.2. An apostrophe inside `${VAR:?message}` breaks its parser, and the error appears far away from the cause.

### HueBLE logging
The library logs noisy warnings on macOS. `menubar.main()` sets the `HueBLE` logger to ERROR; keep it that way.

### Energy
Nothing may reach the lights while the panel is hidden. New background work must stop in `deactivate()`, and `LightCtl.run` must never connect while asleep. See [architecture.md](architecture.md#life-cycle-and-energy).

## Code style

Match the surrounding code: short docstrings that explain why, comments only where something isn't obvious, plain data between threads. In the panel, use the orb system's variables for colours rather than ad-hoc values, and follow the [performance rules](panel.md#performance-rules).
