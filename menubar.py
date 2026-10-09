"""Hue Lights — a macOS menu bar app for Philips Hue Bluetooth lights (built on HueBLE).

Clicking the menu bar icon opens a popover containing panel.html (a WKWebView). The page talks to
PanelController through a script message handler; state flows back via window.render(json).
"""

from __future__ import annotations

import asyncio
import json
import logging
import sys
import threading
import time
from pathlib import Path

import HueBLE
import objc
from AppKit import (
    NSApp,
    NSApplication,
    NSApplicationActivationPolicyAccessory,
    NSEventMaskLeftMouseUp,
    NSEventMaskRightMouseUp,
    NSEventTypeRightMouseUp,
    NSHapticFeedbackManager,
    NSHapticFeedbackPatternAlignment,
    NSHapticFeedbackPerformanceTimeNow,
    NSImage,
    NSMenu,
    NSMinYEdge,
    NSPopover,
    NSPopoverBehaviorTransient,
    NSScreen,
    NSStatusBar,
    NSVariableStatusItemLength,
    NSViewController,
)
from bleak import BleakScanner
from Foundation import NSURL, NSMakeRect, NSMakeSize, NSObject, NSRunLoop, NSRunLoopCommonModes, NSTimer
from PyObjCTools import AppHelper
from WebKit import WKWebView, WKWebViewConfiguration

import hue

TEMP_MIN_K, TEMP_MAX_K = 2000, 6500
COLOURS = ["red", "orange", "yellow", "green", "cyan", "blue", "purple", "magenta", "pink"]
PANEL_WIDTH = 340
PANEL_MAX_HEIGHT = 900  # upper bound; the popover is also kept within the screen (see resize)


def round_kelvin(mireds: int | None) -> int | None:
    """Mireds → kelvin, rounded to the panel's 50K slider step.

    Lights store whole mireds, so a value set as 2300K reads back as 2299K; rounding keeps every
    readout (per light, all-lights average, presets) consistent with what the user picked.
    """
    if not mireds:
        return None
    return min(TEMP_MAX_K, max(TEMP_MIN_K, round(1_000_000 / mireds / 50) * 50))


class Worker:
    """Runs an asyncio loop in a background thread; all Bluetooth work happens here."""

    def __init__(self) -> None:
        self.loop = asyncio.new_event_loop()
        threading.Thread(target=self.loop.run_forever, daemon=True).start()

    def submit(self, coro) -> None:
        asyncio.run_coroutine_threadsafe(coro, self.loop)


class LightCtl:
    """Keeps one persistent connection to a light and serialises commands to it."""

    def __init__(self, alias: str, address: str, limits: dict, on_limits_changed) -> None:
        self.alias = alias
        self.address = address
        self.limits = limits  # shared cfg["limits"]; this light's entry is limits[address]
        self.on_limits_changed = on_limits_changed
        self.learn_task: asyncio.Task | None = None
        self.light: HueBLE.HueBleLight | None = None
        self.status = "waiting…"
        self.ready = False
        self.lock: asyncio.Lock | None = None
        self.pending: dict[str, str] = {}  # cmd -> latest slider value not yet sent
        self.senders: dict[str, asyncio.Task] = {}

    def _lock(self) -> asyncio.Lock:
        if self.lock is None:
            self.lock = asyncio.Lock()
        return self.lock

    async def connect(self) -> None:
        async with self._lock():
            await self._connect()

    async def _connect(self) -> None:
        self.ready = False
        self.status = "connecting…"
        try:
            if self.light is None:
                device = await BleakScanner.find_device_by_address(self.address, timeout=hue.FIND_TIMEOUT)
                if device is None:
                    self.status = "not found"
                    return
                self.light = HueBLE.HueBleLight(device)
            await self.light.connect()
            await self.light.poll_state()
            self.ready = True
            self.status = "connected"
        except Exception as e:  # noqa: BLE001
            if hue.needs_pairing(e):
                self.status = "not paired"
            else:
                logging.warning("connecting to %s failed: %s", self.alias, e)
                self.status = "connection failed"

    async def run(self, cmd: str, args: list[str]) -> None:
        async with self._lock():
            if not self.ready:
                await self._connect()
                if not self.ready:
                    return
            try:
                msg = await hue.apply(self.light, cmd, args)
                if msg:
                    self.status = msg
                elif cmd == "temp":
                    self._schedule_learn(hue.parse_temp(args[0]))
            except Exception as e:  # noqa: BLE001
                logging.warning("%s on %s failed: %s", cmd, self.alias, e)
                self.ready = False
                self.status = "connection lost"

    def _schedule_learn(self, requested: int) -> None:
        """After the last temperature command settles, check whether the light clamped it."""
        if self.learn_task is not None:
            self.learn_task.cancel()
        self.learn_task = asyncio.get_running_loop().create_task(self._learn_limits(requested))

    async def _learn_limits(self, requested: int) -> None:
        """HueBLE assumes 153–500 mireds for every light, but many Hue lights only reach e.g. 454 (2200K).
        A light clamps out-of-range values and reports what it actually set, so compare and remember."""
        await asyncio.sleep(1.0)
        async with self._lock():
            try:
                reported = await self.light.poll_colour_temp()
            except Exception:  # noqa: BLE001
                return
        if not reported:
            return
        lim = dict(self.limits.get(self.address, {}))  # work on a copy; the main thread applies it
        before = dict(lim)
        if requested > reported + 1:  # asked warmer than it can go
            lim["max_mireds"] = reported
        elif requested < reported - 1:  # asked cooler than it can go
            lim["min_mireds"] = reported
        else:  # reached: the range is at least this wide
            if lim.get("max_mireds") and requested > lim["max_mireds"]:
                lim["max_mireds"] = requested
            if lim.get("min_mireds") and requested < lim["min_mireds"]:
                lim["min_mireds"] = requested
        if lim != before:
            AppHelper.callAfter(self.on_limits_changed, self, lim)

    def temp_range(self) -> tuple[int, int]:
        """(warmest, coolest) kelvin this light can do, as far as we know."""
        lim = self.limits.get(self.address, {})
        warmest = round_kelvin(lim["max_mireds"]) if lim.get("max_mireds") else TEMP_MIN_K
        coolest = round_kelvin(lim["min_mireds"]) if lim.get("min_mireds") else TEMP_MAX_K
        return warmest, coolest

    def send_latest(self, worker: Worker, cmd: str, value: str) -> None:
        """Coalesce rapid slider events so only the latest value per command is sent."""

        async def drain():
            while cmd in self.pending:
                await self.run(cmd, [self.pending.pop(cmd)])

        def start():
            self.pending[cmd] = value
            task = self.senders.get(cmd)
            if task is None or task.done():
                self.senders[cmd] = worker.loop.create_task(drain())

        worker.loop.call_soon_threadsafe(start)

    def snapshot(self) -> dict:
        """Plain-data view of this light for the panel UI (read from the main thread)."""
        d = {"alias": self.alias, "status": self.status, "ready": self.ready}
        light = self.light
        if not self.ready or light is None:
            return d
        xy = light.colour_xy if light.supports_colour_xy else None
        effect = light.effect if light.supports_effects else None
        d.update(
            link=bool(light.connected),  # False while HueBLE reconnects after a dropped connection
            on=bool(light.power_state),
            bri=round((light.brightness or 0) / 254 * 100),
            kelvin=round_kelvin(light.colour_temp),
            mode="ct" if light.colour_temp_mode or not xy else "xy",
            xy=list(xy) if xy else None,
            effect=effect[0].name.lower() if effect else "none",
            range=list(self.temp_range()),
            supports={
                "ct": bool(light.supports_colour_temp),
                "xy": bool(light.supports_colour_xy),
                "fx": bool(light.supports_effects),
            },
        )
        return d

    async def pair(self) -> None:
        async with self._lock():
            if self.light is None or not self.light.connected:
                await self._connect()
            if self.ready:
                self.status = "connected"
                return
            if self.light is None:
                return
            for _ in range(12):  # ~60s to click "Connect" in the macOS prompt
                self.status = "pairing… accept the macOS prompt"
                try:
                    await self.light.poll_state()
                    self.ready = True
                    self.status = "paired ✓"
                    return
                except Exception:  # noqa: BLE001
                    await asyncio.sleep(5)
            self.status = "not paired"

    async def disconnect(self) -> None:
        if self.light is not None:
            await self.light.disconnect()


class PanelController:
    """App state and actions. The UI is panel.html, shown in a popover from the menu bar icon."""

    def __init__(self) -> None:
        self.worker = Worker()
        self.cfg = hue.load_config()
        self.lights: dict[str, LightCtl] = {
            alias: self.new_light(alias, addr) for alias, addr in self.cfg["lights"].items()
        }
        self.scan_results: list[tuple[str, str]] = []
        self.scanning = False
        self.last_all_temp = (0, 0.0)  # (kelvin, when) of the latest all-lights temperature command
        self.message = ("", 0.0)
        self.webview = None
        self.popover = None
        self._last_pushed = None

        for ctl in self.lights.values():
            self.worker.submit(ctl.connect())
        if not self.lights:
            self.start_scan()
        self.worker.submit(self.retry_unreachable())

    RETRY_STATUSES = ("not found", "connection failed", "connection lost")

    async def retry_unreachable(self) -> None:
        """Every 20s, try again to connect lights that were off at the switch or out of range."""
        while True:
            await asyncio.sleep(20)
            for ctl in list(self.lights.values()):
                if not ctl.ready and ctl.status in self.RETRY_STATUSES and not ctl._lock().locked():
                    await ctl.connect()

    # ------------------------------------------------------------------ state → UI

    def snapshot(self) -> dict:
        lights = [dict(ctl.snapshot(), icon=self.cfg["icons"].get(ctl.address, "bulb")) for ctl in self.lights.values()]
        known = set(self.cfg["lights"].values())
        text, at = self.message
        return {
            "lights": lights,
            "scan": {
                "scanning": self.scanning,
                "results": [{"name": n, "address": a} for n, a in self.scan_results if a not in known],
                "done": bool(self.scan_results) or not self.scanning,
            },
            "message": text if time.time() - at < 4 else "",
            "presets": hue.TEMP_PRESETS,
            "colours": {c: hue.NAMED_COLOURS[c] for c in COLOURS},
            "effects": [e.name.lower() for e in HueBLE.EffectType if e is not HueBLE.EffectType.NONE],
            "tempRange": list(self.common_temp_range()),  # shared by every white light
        }

    def push(self, force: bool = False) -> None:
        if self.webview is None:
            return
        payload = json.dumps(self.snapshot())
        if not force and payload == self._last_pushed:
            return
        self._last_pushed = payload
        self.webview.evaluateJavaScript_completionHandler_(f"window.render && window.render({payload})", None)

    def any_on(self) -> bool:
        return any(c.ready and c.light.power_state for c in self.lights.values())

    def say(self, text: str) -> None:
        self.message = (text, time.time())

    # ------------------------------------------------------------------ UI → actions

    def handle(self, msg: dict) -> None:
        action = msg.get("action")
        alias = msg.get("alias")
        ctl = self.lights.get(alias) if alias else None

        if action == "ready":
            self.push(force=True)
        elif action == "resize":
            self.resize(float(msg["height"]))
        elif action == "power" and ctl:
            self.send(ctl, "on" if msg["on"] else "off")
        elif action == "allPower":
            for c in self.lights.values():
                self.send(c, "on" if msg["on"] else "off")
        elif action == "bri" and ctl:
            ctl.send_latest(self.worker, "bri", str(int(msg["value"])))
        elif action == "allBri":
            for c in self.lights.values():
                c.send_latest(self.worker, "bri", str(int(msg["value"])))
        elif action == "temp" and ctl:
            ctl.send_latest(self.worker, "temp", f"{int(msg['kelvin'])}k")
        elif action == "allTemp":
            self.set_all_temp(int(msg["kelvin"]))
        elif action == "colour" and ctl:
            self.send(ctl, "color", msg["value"])
        elif action == "effect" and ctl:
            self.send(ctl, "effect", msg["name"], "128")
        elif action == "pair" and ctl:
            self.worker.submit(ctl.pair())
        elif action == "reconnect" and ctl:
            self.worker.submit(ctl.connect())
        elif action == "rename" and ctl:
            self.rename(alias, msg["name"].strip())
        elif action == "remove" and ctl:
            self.remove(alias)
        elif action == "icon" and ctl:
            self.cfg["icons"][ctl.address] = msg["icon"]
            hue.save_config(self.cfg)
        elif action == "scan":
            self.start_scan()
        elif action == "add":
            self.add_light(msg["name"], msg["address"])
        elif action == "haptic":  # a slider snapped onto a preset: a light tick on Force Touch trackpads
            NSHapticFeedbackManager.defaultPerformer().performFeedbackPattern_performanceTime_(
                NSHapticFeedbackPatternAlignment, NSHapticFeedbackPerformanceTimeNow)
            return
        elif action == "close":
            if self.popover is not None:
                self.popover.performClose_(None)
        elif action == "quit":
            self.quit()
        self.push()

    def send(self, ctl: LightCtl, cmd: str, *args: str) -> None:
        self.worker.submit(ctl.run(cmd, list(args)))

    def new_light(self, alias: str, address: str) -> LightCtl:
        return LightCtl(alias, address, self.cfg["limits"], self.limits_learned)

    def common_temp_range(self) -> tuple[int, int]:
        """The kelvin range every colour-temperature light can reach, so all-lights values look the same."""
        ranges = [c.temp_range() for c in self.temp_capable() if c.ready]
        if not ranges:
            return TEMP_MIN_K, TEMP_MAX_K
        return max(r[0] for r in ranges), min(r[1] for r in ranges)

    def set_all_temp(self, kelvin: int) -> None:
        self.last_all_temp = (kelvin, time.time())
        for c in self.temp_capable():
            c.send_latest(self.worker, "temp", f"{kelvin}k")

    def limits_learned(self, ctl: LightCtl, limits: dict) -> None:
        """Main thread: a light turned out to have a different temperature range than we knew."""
        self.cfg["limits"][ctl.address] = limits
        hue.save_config(self.cfg)
        warmest, coolest = ctl.temp_range()
        self.say(f"{ctl.alias}: {warmest}–{coolest}K")
        # If this came from an all-lights command, re-send it clamped to the shared range so the lights match.
        kelvin, at = self.last_all_temp
        if time.time() - at < 10:
            lo, hi = self.common_temp_range()
            clamped = min(hi, max(lo, kelvin))
            if clamped != kelvin:
                self.set_all_temp(clamped)

    def temp_capable(self) -> list[LightCtl]:
        return [c for c in self.lights.values() if not (c.ready and not c.light.supports_colour_temp)]

    def start_scan(self) -> None:
        if self.scanning:
            return
        self.scanning = True
        self.scan_results = []

        async def scan():
            try:
                devices = await HueBLE.discover_lights(timeout=8)
                self.scan_results = [(d.name or "Hue light", d.address) for d in devices]
            except Exception as e:  # noqa: BLE001
                self.say(f"Scan failed: {e}")
            finally:
                self.scanning = False

        self.worker.submit(scan())

    def add_light(self, name: str, address: str) -> None:
        alias, n = name, 2
        while alias in self.cfg["lights"]:
            alias, n = f"{name} {n}", n + 1
        self.cfg["lights"][alias] = address
        hue.save_config(self.cfg)
        ctl = self.new_light(alias, address)
        self.lights[alias] = ctl
        self.say(f"Added {alias}")
        self.worker.submit(ctl.connect())

    def rename(self, alias: str, new: str) -> None:
        if not new or new == alias:
            return
        if new in self.cfg["lights"] or new == "all":
            self.say(f"“{new}” is already used")
            return
        self.cfg["lights"] = {(new if a == alias else a): addr for a, addr in self.cfg["lights"].items()}
        hue.save_config(self.cfg)
        self.lights = {(new if a == alias else a): c for a, c in self.lights.items()}
        self.lights[new].alias = new

    def remove(self, alias: str) -> None:
        ctl = self.lights.pop(alias)
        self.worker.submit(ctl.disconnect())
        self.cfg["lights"].pop(alias, None)
        hue.save_config(self.cfg)
        self.say(f"Removed {alias}")

    def resize(self, height: float) -> None:
        if self.popover is None:
            return
        # Leave room for the menu bar and the popover's arrow; anything taller scrolls inside the panel.
        screen = NSScreen.mainScreen()
        room = screen.visibleFrame().size.height - 40 if screen is not None else PANEL_MAX_HEIGHT
        self.popover.setContentSize_(NSMakeSize(PANEL_WIDTH, max(120, min(height, PANEL_MAX_HEIGHT, room))))

    def quit(self) -> None:
        async def shutdown():
            await asyncio.gather(*(c.disconnect() for c in self.lights.values()), return_exceptions=True)

        try:
            asyncio.run_coroutine_threadsafe(shutdown(), self.worker.loop).result(timeout=5)
        except Exception:  # noqa: BLE001
            pass
        NSApp.terminate_(None)


# ---------------------------------------------------------------------- Cocoa glue


class ScriptBridge(NSObject, protocols=[objc.protocolNamed("WKScriptMessageHandler")]):
    """Receives window.webkit.messageHandlers.hue.postMessage(json) calls from panel.html."""

    def userContentController_didReceiveScriptMessage_(self, _controller, message):
        try:
            self.controller.handle(json.loads(str(message.body())))
        except Exception:  # noqa: BLE001
            logging.exception("panel message failed")


class AppDelegate(NSObject):
    def applicationDidFinishLaunching_(self, _notification):
        self.controller = PanelController()

        self.status_item = NSStatusBar.systemStatusBar().statusItemWithLength_(NSVariableStatusItemLength)
        button = self.status_item.button()
        button.setImage_(self.icon(False))
        button.setTarget_(self)
        button.setAction_("statusClicked:")
        button.sendActionOn_(NSEventMaskLeftMouseUp | NSEventMaskRightMouseUp)
        self.icon_on = False

        bridge = ScriptBridge.alloc().init()
        bridge.controller = self.controller
        config = WKWebViewConfiguration.alloc().init()
        config.userContentController().addScriptMessageHandler_name_(bridge, "hue")
        webview = WKWebView.alloc().initWithFrame_configuration_(NSMakeRect(0, 0, PANEL_WIDTH, 400), config)
        webview.setValue_forKey_(False, "drawsBackground")  # let the popover's material show through
        html = Path(__file__).resolve().parent / "panel.html"
        webview.loadFileURL_allowingReadAccessToURL_(NSURL.fileURLWithPath_(str(html)),
                                                     NSURL.fileURLWithPath_(str(html.parent)))

        view_controller = NSViewController.alloc().init()
        view_controller.setView_(webview)
        popover = NSPopover.alloc().init()
        popover.setContentViewController_(view_controller)
        popover.setBehavior_(NSPopoverBehaviorTransient)
        popover.setAnimates_(True)
        popover.setContentSize_(NSMakeSize(PANEL_WIDTH, 400))
        self.popover = popover
        self.controller.webview = webview
        self.controller.popover = popover

        self.menu = NSMenu.alloc().init()
        self.menu.addItemWithTitle_action_keyEquivalent_("Quit Hue Lights", "quit:", "q").setTarget_(self)

        timer = NSTimer.timerWithTimeInterval_target_selector_userInfo_repeats_(0.3, self, "tick:", None, True)
        NSRunLoop.currentRunLoop().addTimer_forMode_(timer, NSRunLoopCommonModes)

    @objc.python_method
    def icon(self, on: bool):
        img = NSImage.imageWithSystemSymbolName_accessibilityDescription_(
            "lightbulb.fill" if on else "lightbulb", "Hue Lights")
        img.setTemplate_(True)
        return img

    def statusClicked_(self, sender):
        if NSApp.currentEvent().type() == NSEventTypeRightMouseUp:
            self.status_item.setMenu_(self.menu)
            sender.performClick_(None)
            self.status_item.setMenu_(None)
        elif self.popover.isShown():
            self.popover.performClose_(sender)
        else:
            self.popover.showRelativeToRect_ofView_preferredEdge_(sender.bounds(), sender, NSMinYEdge)
            NSApp.activateIgnoringOtherApps_(True)
            self.popover.contentViewController().view().window().makeKeyWindow()
            self.controller.push(force=True)

    def tick_(self, _timer):
        on = self.controller.any_on()
        if on != self.icon_on:
            self.icon_on = on
            self.status_item.button().setImage_(self.icon(on))
        if self.popover.isShown():
            self.controller.push()

    def quit_(self, _sender):
        self.controller.quit()


def main() -> None:
    if getattr(sys, "frozen", None):  # running as Hue Lights.app: no terminal, log to a file
        log = open(Path.home() / "Library" / "Logs" / "hue-lights.log", "a", buffering=1)
        sys.stdout = sys.stderr = log
    logging.basicConfig(level=logging.ERROR)
    logging.getLogger("HueBLE").setLevel(logging.ERROR)

    app = NSApplication.sharedApplication()
    app.setActivationPolicy_(NSApplicationActivationPolicyAccessory)
    delegate = AppDelegate.alloc().init()
    app.setDelegate_(delegate)
    AppHelper.runEventLoop()


if __name__ == "__main__":
    main()
