# Troubleshooting

## Light statuses

| Card shows | What it means | What to do |
|---|---|---|
| Connecting… | The app is connecting (after opening the panel). | Wait a few seconds. |
| Not paired | The Mac isn't paired with the light. | Pair it: see [Pairing a light](user-guide.md#pairing-a-light). The app never retries unpaired lights on its own, because each try would show the macOS pairing prompt. |
| Pairing… / Pairing · looking for the light… | Pairing is running. The second means the light can't be seen right now. | Make the light visible in the Hue app and click Connect when macOS asks. |
| Not reachable · retrying | The light wasn't found. | It's off at the switch or out of range. The app retries every 20 seconds while the panel is open; **Retry** tries at once. |
| Connection failed · retrying / Connection lost · retrying | Connecting failed, or the connection dropped. | As above. |
| Reconnecting… | The connection dropped and is being restored. | Wait; nothing to do. |

A command a connected light refuses shows a short message at the bottom of the panel, such as "Desk: that didn't work".

## The app

**The lightbulb doesn't appear in the menu bar.**
- Check it's running: `pgrep -fl "Hue Lights"`.
- If your menu bar is full, the icon may be hidden behind the camera notch. Quit some menu bar apps, and check System Settings → Menu Bar.
- If you moved the project folder, run `./make_app.sh` again.

**Clicking the lightbulb does nothing.** The app probably failed while starting. Errors from that stage don't reach the log file, so run the app's executable from Terminal to see them:

```sh
pkill -f "Hue Lights.app/Contents/MacOS"
~/Applications/Hue\ Lights.app/Contents/MacOS/Hue\ Lights
```

**No lights are found.**
- Allow Bluetooth for Hue Lights in System Settings → Privacy & Security → Bluetooth.
- Make sure the lights are powered and nearby. Bluetooth reaches roughly one room.
- Lights already added aren't listed again.

**A light only reaches part of its white range.** The learned range may be wrong. Quit the app, delete the light's entry under `"limits"` in `~/.config/hueble/lights.json`, and start it again.

**My settings are gone.** If the settings file couldn't be read, the app moved it to `~/.config/hueble/lights.json.corrupt`. You can fix and rename it back while the app isn't running.

## Logs

The app writes to `~/Library/Logs/hue-lights.log` (moved to `hue-lights.log.1` once it passes 1 MB). Connection problems and refused commands are logged as warnings. The App Store build keeps its log inside its container: `~/Library/Containers/<bundle id>/Data/Library/Logs/hue-lights.log`.

When running from Terminal with `uv run hue-menubar`, everything is printed there instead.
