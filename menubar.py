"""Hue Lights — a macOS menu bar app for Philips Hue Bluetooth lights (built on HueBLE).

Clicking the menu bar icon opens a popover containing panel.html (a WKWebView). The page talks to
PanelController through a script message handler; state flows back via window.render(json).
"""

from __future__ import annotations

import asyncio
import base64
import concurrent.futures
import hashlib
import json
import logging
import math
import os
import re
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
from Foundation import NSURL, NSData, NSMakeRect, NSMakeSize, NSObject, NSRunLoop, NSRunLoopCommonModes, NSTimer
from PyObjCTools import AppHelper
from WebKit import WKNavigationActionPolicyAllow, WKNavigationActionPolicyCancel, WKWebView, WKWebViewConfiguration

import hue

TEMP_MIN_K, TEMP_MAX_K = 2000, 6500
COLOURS = ["red", "orange", "yellow", "green", "cyan", "blue", "purple", "magenta", "pink"]
PANEL_WIDTH = 340
PANEL_MAX_HEIGHT = 900  # upper bound; the popover is also kept within the screen (see resize)
PAIR_TIMEOUT = 120  # seconds a Pair press keeps trying (time to make the light visible and click Connect)
PAIR_ROUND = 20  # seconds on one connection before starting over with a fresh one
SLEEP_AFTER = 30  # seconds after the panel closes before the lights are disconnected (reopening stays instant)
# A colour bulb's big white changes go out as short steps, each faded over exactly the time until the next
# one (see LightCtl._walk_temp): the bulb glides at an even pace and stays on the curve of whites.
CT_STEP = 30  # mireds per step: a full warm → cold change (about 350 mireds) takes about 1.2s
CT_STEP_TENTHS = 1  # each step's fade, in 100ms units; the next step starts as it ends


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
        self.loop.set_exception_handler(self._unhandled)
        threading.Thread(target=self.loop.run_forever, daemon=True).start()

    def submit(self, coro) -> concurrent.futures.Future:
        """Run a coroutine on the loop. A failure is logged (it used to vanish with the unread future)."""
        future = asyncio.run_coroutine_threadsafe(coro, self.loop)
        future.add_done_callback(_log_failure)
        return future

    @staticmethod
    def _unhandled(_loop, context: dict) -> None:
        """Errors nobody waited for, such as HueBLE's own reconnect attempts failing while a light is off at
        the switch: one line each in the log, instead of a full traceback every few seconds."""
        e = context.get("exception")
        logging.warning("%s: %s", context.get("message", "background error"), e if e is not None else "")


def _log_failure(future: concurrent.futures.Future) -> None:
    if not future.cancelled() and future.exception() is not None:
        e = future.exception()
        logging.warning("background task failed: %s", e, exc_info=(type(e), e, e.__traceback__))


class LightCtl:
    """Keeps one persistent connection to a light and serialises commands to it."""

    def __init__(self, alias: str, address: str, limits: dict, on_limits_changed) -> None:
        self.alias = alias
        self.address = address
        self.limits = limits  # shared cfg["limits"]; this light's entry is limits[address]
        self.on_limits_changed = on_limits_changed
        self.learn_task: asyncio.Task | None = None
        self.light: hue.HueLight | None = None
        self.status = "waiting…"
        self.ready = False
        self.lock: asyncio.Lock | None = None
        self.pending: dict[str, str] = {}  # cmd -> latest slider value not yet sent
        self.senders: dict[str, asyncio.Task] = {}
        self.pair_future = None  # the running pairing attempt (a concurrent.futures.Future), if any
        self.notify = lambda text: None  # shows a short message in the panel (PanelController.say)
        self.awake = lambda: True  # False while the app sleeps (panel hidden): then nothing may reach the light
        self.walk_at: tuple[int, float] | None = None  # (mireds, time) where the last temperature walk left the light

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
                self.light = await self._find()
                if self.light is None:
                    self.status = "not found"
                    return
            await self.light.connect()
            await self.light.poll_state()
            self.ready = True
            self.status = "connected"
        except Exception as e:  # noqa: BLE001
            if hue.needs_pairing(e):
                self.status = "not paired"
                # Don't hold on to an unauthenticated link: once pairing failed on a connection, macOS
                # never retries it there, so the next Pair has to start from a fresh connection.
                await self._drop_light()
            else:
                logging.warning("connecting to %s failed: %s", self.alias, e)
                self.status = "connection failed"

    async def run(self, cmd: str, args: list[str]) -> None:
        async with self._lock():
            if not self.ready:
                if not self.awake():
                    return  # never connect while the app sleeps
                await self._connect()
                if not self.ready:
                    return
            try:
                mireds = self._temp_target(hue.parse_temp(args[0])) if cmd == "temp" else None
                if mireds is not None:
                    if self.learn_task is not None:
                        self.learn_task.cancel()  # it would read the light mid-change and learn a wrong limit
                    if not await self._walk_temp(mireds):
                        return  # a newer temperature arrived during the walk: that one goes next
                    msg = await hue.set_temp(self.light, mireds)
                else:
                    msg = await hue.apply(self.light, cmd, args)
                # where the light is heading, for the next walk. A colour or an effect leaves the curve of whites;
                # brightness and power don't move along it (a drag sends them between temperature steps).
                if mireds is not None:
                    self.walk_at = (mireds, asyncio.get_running_loop().time())
                elif cmd in ("color", "effect"):
                    self.walk_at = None
                if msg:
                    self.notify(f"{self.alias}: {msg}")
                elif mireds is not None:
                    self._schedule_learn(mireds)
            except Exception as e:  # noqa: BLE001
                logging.warning("%s on %s failed: %s", cmd, self.alias, e)
                if self.light is not None and self.light.connected:
                    # the light refused this command but is still there: say so, keep the light usable
                    self.notify(f"{self.alias}: that didn't work")
                else:
                    self.ready = False
                    self.status = "connection lost"

    def _temp_target(self, mireds: int) -> int:
        """What to ask the light for. At an end of its learned range (as the panel shows it), ask for the
        furthest any Hue light goes instead: the light stops at its real limit, which looks the same if the
        learned one is right, and lets _learn_limits correct it if it isn't. Without this, a limit learned
        too narrow could never be corrected: the pad doesn't go past it, so nothing ever asked for more."""
        warmest, coolest = self.temp_range()
        if round_kelvin(mireds) <= warmest:
            return hue.WARM_LIMIT_MIREDS[1]
        if round_kelvin(mireds) >= coolest:
            return hue.COOL_LIMIT_MIREDS[0]
        return mireds

    async def _walk_temp(self, target: int) -> bool:
        """Take a colour bulb to a distant white in short steps. Between whites, a colour bulb fades in a
        straight line across the colour chart, which cuts inside the curve of whites: a big jump showed violet
        half way (warm → cold) or red (cold → warm). Each step fades over exactly the time until the next one
        (hue.set_colour_temp_fade), so the bulb glides at an even pace and never strays from the curve. With
        the bulb's own fade instead, steps either outran it (the colours came back) or it paused at each one.

        Returns False if a newer temperature came in meanwhile: the next walk goes on from here towards it."""
        light = self.light
        if not (light.supports_colour_xy and light.colour_temp_mode and light.power_state and light.colour_temp):
            return True  # showing a colour, or off: nothing to walk along (the light jumps)
        loop = asyncio.get_running_loop()
        # where the light is: the light reports its temperature only every 0.4s or so, so right after a walk
        # trust where that walk left it
        current = light.colour_temp
        if self.walk_at and loop.time() - self.walk_at[1] < 1:
            current = self.walk_at[0]
        if abs(target - current) <= CT_STEP:
            return True
        tick = CT_STEP_TENTHS / 10
        start = loop.time()
        steps = 0
        while abs(target - current) > 0:
            if "temp" in self.pending:
                return False
            current += max(-CT_STEP, min(CT_STEP, target - current))
            await hue.set_colour_temp_fade(light, current, CT_STEP_TENTHS)
            self.walk_at = (current, loop.time())
            steps += 1
            await asyncio.sleep(max(0.0, start + steps * tick - loop.time()))  # an even pace, whatever a write takes
        return "temp" not in self.pending

    def _schedule_learn(self, requested: int) -> None:
        """After the last temperature command settles, check whether the light clamped it."""
        if self.learn_task is not None:
            self.learn_task.cancel()
        self.learn_task = asyncio.get_running_loop().create_task(self._learn_limits(requested))

    async def _learn_limits(self, requested: int) -> None:
        """HueBLE assumes 153–500 mireds for every light, but many Hue lights only reach e.g. 454 (2200K).
        A light clamps out-of-range values and reports what it actually set, so compare and remember.

        A wrong limit locks the light out of part of its white range, so only
        trust a reading taken in white mode with no effect running, that is stable across two reads and
        plausible for a Hue light (hue.plausible_limits)."""
        await asyncio.sleep(1.0)
        async with self._lock():
            light = self.light
            if light is None or not self.ready:
                return
            if "temp" in self.pending or (self.walk_at and self.walk_at[0] != requested):
                return  # a newer temperature was asked for since: this reading wouldn't be about `requested`
            try:
                if light.supports_colour_xy and tuple(await light.poll_colour_xy()) not in ((0.0, 0.0), (1.0, 1.0)):
                    return  # still (or again) showing a colour: its temperature reading means nothing
                if light.supports_effects and light.effect and light.effect[0] not in (None, HueBLE.EffectType.NONE):
                    return
                reported = await light.poll_colour_temp()
                await asyncio.sleep(0.4)
                if await light.poll_colour_temp() != reported:
                    return  # still settling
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
        lim = hue.plausible_limits(lim)
        if lim != before:
            AppHelper.callAfter(self.on_limits_changed, self, lim)

    def temp_range(self) -> tuple[int, int]:
        """(warmest, coolest) kelvin this light can do, as far as we know."""
        lim = hue.plausible_limits(self.limits.get(self.address, {}))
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
            effects=hue.effects_for(light),
            range=list(self.temp_range()),
            supports={
                "ct": bool(light.supports_colour_temp),
                "xy": bool(light.supports_colour_xy),
                "fx": bool(light.supports_effects),
            },
        )
        return d

    async def pair(self) -> bool:
        """Pair the Mac with the light; True on success.

        Reading an encrypted characteristic makes macOS show its pairing prompt. If pairing fails on a
        connection (the light wasn't visible yet, or the prompt was dismissed), macOS doesn't try again on
        that connection, so every round starts from scratch: drop the light object, find the device again,
        connect, then keep reading while the user clicks Connect. Rounds repeat until PAIR_TIMEOUT, so making
        the light visible in the Hue app while this runs is enough.
        """
        loop = asyncio.get_running_loop()
        deadline = loop.time() + PAIR_TIMEOUT
        async with self._lock():
            self.ready = False
            try:
                while loop.time() < deadline:
                    self.status = "pairing…"
                    await self._drop_light()
                    self.light = light = await self._find()
                    if light is None:
                        self.status = "pairing… not found"  # out of range or off at the switch; keep looking
                        continue
                    self.status = "pairing…"
                    try:
                        await light.connect()
                    except Exception as e:  # noqa: BLE001
                        if not hue.needs_pairing(e):  # an unpaired light may fail while subscribing; that's fine
                            logging.warning("pairing %s: connecting failed: %s", self.alias, e)
                    round_end = min(deadline, loop.time() + PAIR_ROUND)
                    while loop.time() < round_end and light.connected:
                        try:
                            await light.poll_state()
                        except Exception as e:  # noqa: BLE001
                            if not hue.needs_pairing(e):
                                logging.warning("pairing %s: %s", self.alias, e)
                            await asyncio.sleep(2)
                            continue
                        # Paired. Reconnect once so HueBLE subscribes to every characteristic (subscribing
                        # may have failed on the unauthenticated connection).
                        await light.disconnect()
                        await light.connect()
                        await light.poll_state()
                        self.ready = True
                        self.status = "connected"
                        return True
                    await asyncio.sleep(1)
                self.status = "not paired"
                return False
            except asyncio.CancelledError:
                self.status = "not paired"
                raise
            except Exception as e:  # noqa: BLE001
                logging.warning("pairing %s failed: %s", self.alias, e)
                self.status = "not paired"
                return False
            finally:
                if not self.ready:
                    await self._drop_light()

    async def _find(self) -> hue.HueLight | None:
        """Look for the light by its address (a Bluetooth scan of up to FIND_TIMEOUT seconds)."""
        device = await BleakScanner.find_device_by_address(self.address, timeout=hue.FIND_TIMEOUT)
        return hue.HueLight(device) if device is not None else None

    async def _drop_light(self) -> None:
        """Disconnect and forget the HueBLE light, so the next connection starts fresh."""
        light, self.light = self.light, None
        if light is not None:
            try:
                await light.disconnect()
            except Exception:  # noqa: BLE001
                pass

    def cancel_pairing(self) -> None:
        if self.pair_future is not None and not self.pair_future.done():
            self.pair_future.cancel()
        self.pair_future = None

    async def disconnect(self) -> None:
        if self.light is not None:
            await self.light.disconnect()

    async def wake(self) -> None:
        """Connect (the panel opened). Keeps the light object, so no Bluetooth scan is needed."""
        async with self._lock():
            if self.awake() and not self.ready and not self.status.startswith("pairing") and self.status != "not paired":
                await self._connect()

    async def sleep(self) -> None:
        """Disconnect (the panel is hidden): let commands already sent finish, then nothing reaches the light.

        The light object stays (with its last known state, for the menu bar icon); disconnecting this way is
        expected, so HueBLE doesn't reconnect on its own."""
        await asyncio.gather(*self.senders.values(), return_exceptions=True)
        if self.learn_task is not None:
            self.learn_task.cancel()
        async with self._lock():
            if self.awake() or self.status.startswith("pairing"):
                return  # opened again meanwhile, or pairing that the user started: leave it
            if self.light is not None:
                try:
                    await self.light.disconnect()
                except Exception:  # noqa: BLE001
                    pass
            self.ready = False
            if self.status not in ("not paired",):
                self.status = "waiting…"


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
        self.message = ("", 0.0)
        self.webview = None
        self.popover = None
        self._last_pushed = None
        # Energy: nothing talks to the lights while the panel is hidden. The app starts asleep; opening the
        # panel wakes it (connect, retry unreachable lights), and SLEEP_AFTER seconds after it closes, every
        # light is disconnected and the retries stop.
        self.active = False
        self.retry_task: asyncio.Task | None = None
        self.opened_once = False

    RETRY_STATUSES = ("not found", "connection failed", "connection lost")

    def activate(self) -> None:
        """Main thread: the panel opened."""
        self.active = True
        if not self.opened_once:
            self.opened_once = True
            if not self.lights:
                self.start_scan()  # first run: look for lights (not before the panel is opened)

        async def wake():
            if self.retry_task is None or self.retry_task.done():
                self.retry_task = asyncio.get_running_loop().create_task(self.retry_unreachable())
            await asyncio.gather(*(c.wake() for c in list(self.lights.values())), return_exceptions=True)

        self.worker.submit(wake())

    def deactivate(self) -> None:
        """Main thread: the panel has been hidden for SLEEP_AFTER seconds."""
        self.active = False

        async def sleep():
            if self.retry_task is not None:
                self.retry_task.cancel()
                self.retry_task = None
            await asyncio.gather(*(c.sleep() for c in list(self.lights.values())), return_exceptions=True)

        self.worker.submit(sleep())

    async def retry_unreachable(self) -> None:
        """While the panel is open: every 20s, try again to connect lights that were off at the switch or out
        of range. (Each try is a Bluetooth scan, so it never runs while the panel is hidden.)"""
        while self.active:
            await asyncio.sleep(20)
            for ctl in list(self.lights.values()):
                if not self.active:
                    return
                if not ctl.ready and ctl.status in self.RETRY_STATUSES and not ctl._lock().locked():
                    await ctl.connect()

    # ------------------------------------------------------------------ state → UI

    def snapshot(self) -> dict:
        # id: the address, which stays the same when a light is renamed (layout 2 groups lights by it)
        lights = [dict(self._light_snapshot(ctl), id=ctl.address, icon=self.cfg["icons"].get(ctl.address, "bulb"))
                  for ctl in self.lights.values()]
        # connected lights first, then the rest (connecting, unreachable, unpaired); each group by name
        lights.sort(key=lambda l: (not l["ready"], l["alias"].casefold()))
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
            "tempRange": list(self.widest_temp_range()),  # the shared pad's white axis
            "layout": self.cfg["layout"],
            "groups": self.cfg["groups"],  # layout 2's groups, as lists of light addresses
        }

    @staticmethod
    def _light_snapshot(ctl: LightCtl) -> dict:
        """A light's state for the panel. The values come from the light (any Bluetooth device can claim to be
        one): if one can't be read, that light shows as connection lost, and the panel keeps updating the others."""
        try:
            return ctl.snapshot()
        except Exception:  # noqa: BLE001
            logging.exception("reading the state of %s failed", ctl.alias)
            return {"alias": ctl.alias, "status": "connection lost", "ready": False}

    def push(self, force: bool = False) -> None:
        if self.webview is None:
            return
        payload = json.dumps(self.snapshot())
        if not force and payload == self._last_pushed:
            return
        self._last_pushed = payload
        self.webview.evaluateJavaScript_completionHandler_(f"window.render && window.render({payload})", None)

    def any_on(self) -> bool:
        """For the menu bar icon: the last known state (kept while the lights are disconnected)."""
        return any(c.light is not None and bool(c.light.power_state) for c in self.lights.values())

    def say(self, text: str) -> None:
        self.message = (text, time.time())

    # ------------------------------------------------------------------ UI → actions

    HEX_COLOUR = re.compile(r"#[0-9a-fA-F]{6}")
    EFFECT_NAMES = {e.name.lower() for e in HueBLE.EffectType}

    @staticmethod
    def _int(value, lo: int, hi: int) -> int | None:
        """A number from the page, as an int within [lo, hi] (None if it isn't one)."""
        try:
            v = float(value)
        except (TypeError, ValueError):
            return None
        return min(hi, max(lo, round(v))) if math.isfinite(v) else None

    def handle(self, msg: dict) -> None:
        """A message from the panel. Everything in it is checked before use: the page only shows names it
        escapes, but it's the boundary to code that talks to the lights and writes the config."""
        if not isinstance(msg, dict):
            return
        action = msg.get("action")
        alias = msg.get("alias")
        ctl = self.lights.get(alias) if isinstance(alias, str) else None

        if action == "ready":
            self.push(force=True)
            return
        if action in self.UNCHANGED_BY:
            self._handle_quiet(action, msg, ctl)
            return
        if action == "power" and ctl:
            self.send(ctl, "on" if msg.get("on") is True else "off")
        elif action == "effect" and ctl and msg.get("name") in self.EFFECT_NAMES:
            self.send(ctl, "effect", msg["name"], "128")
        elif action == "pair" and ctl:
            self.pair(ctl)
        elif action == "cancelPair" and ctl:
            ctl.cancel_pairing()
        elif action == "reconnect" and ctl:
            self.worker.submit(ctl.connect())
        elif action == "rename" and ctl and isinstance(msg.get("name"), str):
            self.rename(alias, hue.clean_name(msg["name"], fallback=""))
        elif action == "remove" and ctl:
            self.remove(alias)
        elif action == "icon" and ctl and isinstance(msg.get("icon"), str) and hue.ICON_NAME.fullmatch(msg["icon"]):
            self.cfg["icons"][ctl.address] = msg["icon"]
            hue.save_config(self.cfg)
        elif action == "layout" and msg.get("page") in (1, 2):  # the panel's layout (1: a card per light, 2: one pad)
            if self.cfg["layout"] != msg["page"]:
                self.cfg["layout"] = msg["page"]
                hue.save_config(self.cfg)
        elif action == "groups":  # layout 2's grouping changed: remember it
            groups = hue.clean_groups(msg.get("groups"), known=set(self.cfg["lights"].values()))
            if groups != self.cfg["groups"]:
                self.cfg["groups"] = groups
                hue.save_config(self.cfg)
        elif action == "scan":
            self.start_scan()
        elif action == "add" and isinstance(msg.get("address"), str):
            # only a light the last scan found (and under the name it advertised, cleaned)
            found = dict((a, n) for n, a in self.scan_results)
            if msg["address"] in found:
                self.add_light(found[msg["address"]], msg["address"])
        elif action == "close":
            if self.popover is not None:
                self.popover.performClose_(None)
        elif action == "quit":
            self.quit()
        self.push()

    # Messages that change nothing the panel is shown at once. Sliders send these on every pointer move (about
    # 60 a second while dragging): the page already shows the new value, and what the light reports reaches
    # the page with the next timer push, so rebuilding and comparing the whole state for each one is wasted.
    UNCHANGED_BY = frozenset({"bri", "temp", "colour", "resize", "haptic"})

    def _handle_quiet(self, action: str, msg: dict, ctl: LightCtl | None) -> None:
        if action == "resize" and (height := self._int(msg.get("height"), 0, 10_000)) is not None:
            self.resize(height)
        elif action == "bri" and ctl and (value := self._int(msg.get("value"), 1, 100)) is not None:
            ctl.send_latest(self.worker, "bri", str(value))
        elif action == "temp" and ctl and (kelvin := self._int(msg.get("kelvin"), TEMP_MIN_K, TEMP_MAX_K)) is not None:
            ctl.send_latest(self.worker, "temp", f"{kelvin}k")
        elif action == "colour" and ctl and isinstance(msg.get("value"), str) and self.HEX_COLOUR.fullmatch(msg["value"]):
            ctl.send_latest(self.worker, "color", msg["value"])
        elif action == "haptic":  # a slider snapped onto a preset: a light tick on Force Touch trackpads
            NSHapticFeedbackManager.defaultPerformer().performFeedbackPattern_performanceTime_(
                NSHapticFeedbackPatternAlignment, NSHapticFeedbackPerformanceTimeNow)

    def send(self, ctl: LightCtl, cmd: str, *args: str) -> None:
        self.worker.submit(ctl.run(cmd, list(args)))

    def pair(self, ctl: LightCtl) -> None:
        """Start pairing (pressing Pair again restarts it from scratch)."""
        ctl.cancel_pairing()
        ctl.status = "pairing…"  # show it at once, even while a cancelled attempt is still letting go

        async def run():
            if await ctl.pair():
                self.say(f"Paired {ctl.alias}")
                if not self.active:
                    await ctl.sleep()  # paired while the panel was hidden: don't stay connected
            elif ctl.status == "not paired":
                self.say(f"Couldn't pair {ctl.alias}. Make it visible in the Hue app, then press Pair.")

        ctl.pair_future = asyncio.run_coroutine_threadsafe(run(), self.worker.loop)

    def new_light(self, alias: str, address: str) -> LightCtl:
        ctl = LightCtl(alias, address, self.cfg["limits"], self.limits_learned)
        ctl.notify = self.say
        ctl.awake = lambda: self.active
        return ctl

    def widest_temp_range(self) -> tuple[int, int]:
        """The kelvin range from the warmest to the coolest any connected light reaches (the shared pad's
        white axis). The panel stops each light at its own range."""
        ranges = [c.temp_range() for c in self.temp_capable() if c.ready]
        if not ranges:
            return TEMP_MIN_K, TEMP_MAX_K
        return min(r[0] for r in ranges), max(r[1] for r in ranges)

    def limits_learned(self, ctl: LightCtl, limits: dict) -> None:
        """Main thread: a light turned out to have a different temperature range than we knew."""
        self.cfg["limits"][ctl.address] = limits
        hue.save_config(self.cfg)
        warmest, coolest = ctl.temp_range()
        self.say(f"{ctl.alias}: {warmest}–{coolest}K")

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
                # names are whatever nearby devices advertise: cleaned before they're shown or saved
                self.scan_results = [(hue.clean_name(d.name), d.address) for d in devices if hue.valid_address(d.address)]
            except Exception as e:  # noqa: BLE001
                self.say(f"Scan failed: {e}")
            finally:
                self.scanning = False

        self.worker.submit(scan())

    def add_light(self, name: str, address: str) -> None:
        if address in self.cfg["lights"].values():
            return
        name = hue.clean_name(name)
        alias, n = name, 2
        while alias in self.cfg["lights"]:
            alias, n = f"{name} {n}", n + 1
        self.cfg["lights"][alias] = address
        hue.save_config(self.cfg)
        ctl = self.new_light(alias, address)
        self.lights[alias] = ctl
        self.say(f"Added {alias}")
        self.worker.submit(ctl.wake())

    def rename(self, alias: str, new: str) -> None:
        if not new or new == alias:
            return
        if new in self.cfg["lights"]:
            self.say(f"“{new}” is already used")
            return
        self.cfg["lights"] = {(new if a == alias else a): addr for a, addr in self.cfg["lights"].items()}
        hue.save_config(self.cfg)
        self.lights = {(new if a == alias else a): c for a, c in self.lights.items()}
        self.lights[new].alias = new

    def remove(self, alias: str) -> None:
        ctl = self.lights.pop(alias)
        ctl.cancel_pairing()
        self.worker.submit(ctl.disconnect())
        self.cfg["lights"].pop(alias, None)
        self.cfg["groups"] = [g for g in ([a for a in g if a != ctl.address] for g in self.cfg["groups"]) if g]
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


def panel_html(path: Path) -> str:
    """The panel as one page: panel.html with panel.css and panel.js written into it, and its content security
    policy tightened from any inline script to just this one (by its SHA-256), so injected markup could never
    run a script or an event handler.

    The three are separate files to work on, but the page is always loaded whole: it never reads files, so
    nothing else in the folder is reachable from it. Anything unexpected in the files raises instead of
    loading a page with a weaker policy."""
    text = path.read_text(encoding="utf-8")
    css = path.with_name("panel.css").read_text(encoding="utf-8")
    js = path.with_name("panel.js").read_text(encoding="utf-8")
    if "</style" in css.lower() or "</script" in js.lower():
        raise ValueError("panel.css / panel.js must not close their own <style> / <script> element")
    script = "\n" + js
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    for old, new in (
        ("script-src 'unsafe-inline'", f"script-src 'sha256-{digest}'"),  # first: before any code is inlined
        ('<link rel="stylesheet" href="panel.css">', f"<style>\n{css}</style>"),
        ('<script src="panel.js"></script>', f"<script>{script}</script>"),
    ):
        if text.count(old) != 1:
            raise ValueError(f"panel.html should contain {old!r} exactly once")
        text = text.replace(old, new)
    return text


# PyObjC needs the signature of WebKit's decisionHandler block (void (^)(WKNavigationActionPolicy)) to call it.
# (Registered for NSObject, and NavGuard doesn't declare the protocol: the protocol's own template would
# replace this, and calling the block would fail with "cannot call block without a signature".)
objc.registerMetaDataForSelector(
    b"NSObject", b"webView:decidePolicyForNavigationAction:decisionHandler:",
    {"arguments": {4: {"callable": {"retval": {"type": b"v"}, "arguments": {0: {"type": b"^v"}, 1: {"type": b"q"}}}}}},
)


class NavGuard(NSObject):
    """Lets the panel's web view show panel.html only: any other navigation (a link, a script changing
    location, a redirect) is cancelled."""

    def webView_decidePolicyForNavigationAction_decisionHandler_(self, _webview, action, handler):
        target = action.request().URL()
        same = target is not None and target.absoluteString().split("#")[0] == self.allowed
        handler(WKNavigationActionPolicyAllow if same else WKNavigationActionPolicyCancel)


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
        url = NSURL.fileURLWithPath_(str(html))
        # The page may read only itself (not the rest of the folder), and never navigates elsewhere
        # (panel.html also has a content security policy that blocks any network access).
        self.nav_guard = NavGuard.alloc().init()
        self.nav_guard.allowed = url.absoluteString()
        webview.setNavigationDelegate_(self.nav_guard)
        webview.loadHTMLString_baseURL_(panel_html(html), url)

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

        popover.setDelegate_(self)  # popoverDidClose_
        self.timer = None  # refreshes the panel while it's open (and only then)
        self.sleep_token = 0

    @objc.python_method
    def icon(self, on: bool):
        """The panel's bulb: outlined, filled while any light is on (a template, so it follows the menu bar)."""
        data = hue.bulb_svg(filled=on, stroke=1.7)
        img = NSImage.alloc().initWithData_(NSData.dataWithBytes_length_(data, len(data)))
        if img is None:  # no SVG support: the system lightbulb
            img = NSImage.imageWithSystemSymbolName_accessibilityDescription_(
                "lightbulb.fill" if on else "lightbulb", "Hue Lights")
        else:
            img.setSize_(NSMakeSize(18, 18))
            img.setAccessibilityDescription_("Hue Lights")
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
            self.sleep_token += 1  # cancel a pending sleep
            self.controller.activate()
            if self.timer is None:
                self.timer = NSTimer.timerWithTimeInterval_target_selector_userInfo_repeats_(0.3, self, "tick:", None, True)
                NSRunLoop.currentRunLoop().addTimer_forMode_(self.timer, NSRunLoopCommonModes)
            self.controller.push(force=True)

    def popoverDidClose_(self, _notification):
        """Hidden: stop refreshing at once; disconnect the lights SLEEP_AFTER seconds later unless reopened."""
        self.tick_(None)  # the menu bar icon's last state
        if self.timer is not None:
            self.timer.invalidate()
            self.timer = None
        self.sleep_token += 1
        token = self.sleep_token

        def sleep():
            if token == self.sleep_token and not self.popover.isShown():
                self.controller.deactivate()

        AppHelper.callLater(SLEEP_AFTER, sleep)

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
        # readable by this user only, and capped: past 1 MB the old log moves to hue-lights.log.1
        path = Path.home() / "Library" / "Logs" / "hue-lights.log"
        try:
            if path.stat().st_size > 1_000_000:
                os.replace(path, path.with_name(path.name + ".1"))
        except OSError:
            pass
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_NOFOLLOW, 0o600)  # not through a link
        os.fchmod(fd, 0o600)
        log = os.fdopen(fd, "a", buffering=1, encoding="utf-8")
        sys.stdout = sys.stderr = log
    logging.basicConfig(level=logging.WARNING)  # our own warnings (failed commands) belong in the log
    logging.getLogger("HueBLE").setLevel(logging.ERROR)

    app = NSApplication.sharedApplication()
    app.setActivationPolicy_(NSApplicationActivationPolicyAccessory)
    delegate = AppDelegate.alloc().init()
    app.setDelegate_(delegate)
    AppHelper.runEventLoop()


if __name__ == "__main__":
    main()
