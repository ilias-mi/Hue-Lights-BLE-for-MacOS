"""menubar.py without Bluetooth or a window: the page's messages, the temperature walk, and the safety nets."""

import asyncio
import base64
import hashlib
import logging
import re
import time
from pathlib import Path

import pytest

import hue
import menubar
from conftest import ADDR, ADDR2, FakeLight


@pytest.fixture
def ctl():
    c = menubar.LightCtl("Desk", ADDR, {}, lambda *a: None)
    c.ready = True
    return c


def run(coro):
    return asyncio.run(coro)


# ------------------------------------------------------------------ the temperature walk


def test_big_white_change_walks_in_timed_steps(ctl):
    ctl.light = FakeLight(455)
    t = time.monotonic()
    run(ctl.run("temp", ["6500k"]))
    fades = [w for w in ctl.light.writes if w[0] == "fade"]
    # 6500K is the cool end of the pad: the light is asked for the coolest any Hue light goes (153)
    assert [m for _, m, _ in fades] == [425, 395, 365, 335, 305, 275, 245, 215, 185, 155, 153]
    assert all(tenths == menubar.CT_STEP_TENTHS for *_, tenths in fades)
    assert time.monotonic() - t >= 0.1 * (len(fades) - 1)  # an even pace: one step per fade
    assert ctl.light.writes[-2:] == [("temp", 153), ("power", True)]
    assert ctl.walk_at[0] == 153
    ctl.learn_task.cancel()


@pytest.mark.parametrize("light", [
    FakeLight(400),                # a small change: the bulb's own fade is fine
    FakeLight(455, on=False),      # off: nothing to see
    FakeLight(455, xy=False),      # a white-only bulb mixes two whites: it can't show a colour
])
def test_no_walk(ctl, light):
    ctl.light = light
    run(ctl.run("temp", ["2500k"] if light.colour_temp == 400 else ["6500k"]))
    assert not [w for w in light.writes if w[0] == "fade"]
    ctl.learn_task.cancel()


def test_newer_value_cuts_the_walk_short(ctl):
    ctl.light = FakeLight(455)

    async def go():
        async def newer():
            await asyncio.sleep(0.25)
            ctl.pending["temp"] = "4000k"
        asyncio.get_running_loop().create_task(newer())
        await ctl.run("temp", ["6500k"])

    run(go())
    assert ("temp", 153) not in ctl.light.writes  # the old target is never sent
    assert 3 <= len(ctl.light.writes) <= 4


def test_next_walk_starts_where_the_last_left_off(ctl):
    ctl.light = FakeLight(455)
    run(ctl.run("temp", ["6500k"]))
    ctl.light = FakeLight(455)  # the light still reports the old value (it reports only every 0.4s)
    run(ctl.run("temp", ["5000k"]))  # 200 mireds: from 153 (the walk), not 455 (the report)
    assert ctl.light.writes[0] == ("fade", 183, 1)
    ctl.learn_task.cancel()


def test_brightness_between_steps_keeps_the_walk_position(ctl):
    ctl.light = FakeLight(455)
    run(ctl.run("temp", ["6500k"]))
    run(ctl.run("bri", ["50"]))  # a drag sends brightness between temperature steps
    assert ctl.walk_at[0] == 153
    run(ctl.run("color", ["#ff0000"]))  # a colour leaves the curve of whites
    assert ctl.walk_at is None
    ctl.learn_task.cancel()


# ------------------------------------------------------------------ learning a light's white range


@pytest.fixture
def learning(monkeypatch):
    """A light that really reaches 2000–6500K, with a warm limit learned wrong (426 mireds = 2350K)."""
    learned = []
    monkeypatch.setattr(menubar.AppHelper, "callAfter", lambda fn, *a: fn(*a))  # no main run loop in tests
    c = menubar.LightCtl("Tube", ADDR, {ADDR: {"max_mireds": 426}}, lambda ctl, lim: learned.append(lim))
    c.ready = True
    c.light = FakeLight(300, reaches=(153, 500))
    return c, learned


def test_a_wrong_limit_corrects_itself_at_the_edge(learning):
    ctl, learned = learning
    assert ctl.temp_range() == (2350, 6500)  # the pad stops at 2350K, so it never asks for more

    async def go():
        await ctl.run("temp", ["2350k"])  # the warm end of the pad
        await ctl.learn_task

    run(go())
    assert ("temp", 500) in ctl.light.writes  # asked for the warmest any Hue light goes
    assert learned == [{"max_mireds": 500}]   # it got there: 2000K learned


def test_the_edge_of_a_right_limit_looks_the_same(learning):
    ctl, learned = learning
    ctl.light = FakeLight(300, reaches=(153, 426))  # this light really stops at 2350K

    async def go():
        await ctl.run("temp", ["2350k"])
        await ctl.learn_task

    run(go())
    assert ctl.light.colour_temp == 426 and learned == []  # where the pad said, and nothing to learn


def test_a_stale_reading_learns_nothing(learning):
    ctl, learned = learning
    ctl.limits.clear()

    async def go():
        await ctl.run("temp", ["2200k"])
        ctl.pending["temp"] = "6500k"  # a newer value is on its way while the light is still changing
        ctl.light.colour_temp = 380     # caught mid-change
        await ctl.learn_task

    run(go())
    assert learned == []


def test_a_new_temperature_cancels_the_pending_check(learning):
    ctl, learned = learning
    ctl.limits.clear()

    async def go():
        await ctl.run("temp", ["2200k"])
        first = ctl.learn_task
        await ctl.run("temp", ["3000k"])
        await asyncio.sleep(0)
        return first

    first = run(go())
    assert first.cancelled()


def test_never_connects_while_asleep(ctl):
    ctl.ready = False
    ctl.awake = lambda: False
    connects = []
    ctl._connect = lambda: connects.append(1)
    run(ctl.run("on", []))
    assert connects == []


# ------------------------------------------------------------------ messages from the page


@pytest.fixture
def panel():
    hue.save_config({"lights": {"Desk": ADDR}, "limits": {}, "icons": {}, "layout": 1, "groups": []})
    p = menubar.PanelController()
    p.pushes = 0
    p.push = lambda force=False: setattr(p, "pushes", p.pushes + 1)
    p.sent = []
    p.lights["Desk"].send_latest = lambda worker, cmd, value: p.sent.append((cmd, value))
    p.send = lambda c, cmd, *args: p.sent.append((cmd, *args))
    return p


@pytest.mark.parametrize("msg, sent", [
    ({"action": "bri", "alias": "Desk", "value": 150}, [("bri", "100")]),        # clamped
    ({"action": "bri", "alias": "Desk", "value": "NaN"}, []),
    ({"action": "bri", "alias": "Desk", "value": float("inf")}, []),
    ({"action": "temp", "alias": "Desk", "kelvin": 99999}, [("temp", "6500k")]),
    ({"action": "colour", "alias": "Desk", "value": "#00ff00"}, [("color", "#00ff00")]),
    ({"action": "colour", "alias": "Desk", "value": "red; rm -rf"}, []),
    ({"action": "effect", "alias": "Desk", "name": "candle"}, [("effect", "candle", "128")]),
    ({"action": "effect", "alias": "Desk", "name": "__class__"}, []),
    ({"action": "power", "alias": "Desk", "on": "yes"}, [("off",)]),          # only a real true turns it on
    ({"action": "bri", "alias": "Nobody", "value": 50}, []),
    ({"action": "bri", "alias": ["Desk"], "value": 50}, []),
    ({"action": "nonsense"}, []),
])
def test_messages_are_checked(panel, msg, sent):
    panel.handle(msg)
    assert panel.sent == sent


def test_not_a_message(panel):
    panel.handle(["action", "quit"])
    panel.handle("quit")
    assert panel.sent == [] and panel.pushes == 0


def test_sliders_dont_resend_the_state(panel):
    for i in range(50):
        panel.handle({"action": "bri", "alias": "Desk", "value": i + 1})
    assert panel.pushes == 0
    panel.handle({"action": "power", "alias": "Desk", "on": True})
    assert panel.pushes == 1


def test_add_only_what_the_scan_found(panel, config_path):
    panel.scan_results = [("Lamp", ADDR2)]
    panel.handle({"action": "add", "address": "11111111-2222-3333-4444-555555555555"})
    assert ADDR2 not in hue.load_config()["lights"].values()
    panel.handle({"action": "add", "address": ADDR2})
    assert hue.load_config()["lights"]["Lamp"] == ADDR2


def test_shared_white_axis_spans_the_connected_lights(panel):
    assert panel.widest_temp_range() == (menubar.TEMP_MIN_K, menubar.TEMP_MAX_K)  # nothing connected yet

    def add(alias, address, warmest, coolest, ready=True):
        panel.cfg["limits"][address] = {"max_mireds": round(1e6 / warmest), "min_mireds": round(1e6 / coolest)}
        c = panel.new_light(alias, address)
        c.ready, c.light = ready, FakeLight(300)
        panel.lights[alias] = c

    panel.lights.clear()
    add("Narrow", ADDR, 2500, 5000)
    add("Warm", ADDR2, 2200, 4000)
    assert panel.widest_temp_range() == (2200, 5000)
    panel.lights["Warm"].ready = False  # only connected lights count
    assert panel.widest_temp_range() == (2500, 5000)


def test_groups_keep_only_known_lights_once(panel):
    panel.handle({"action": "groups", "groups": [[ADDR, ADDR, "junk", 3], {"x": 1}, [ADDR2]]})
    assert hue.load_config()["groups"] == [[ADDR]]


def test_rename_is_cleaned_and_unique(panel):
    panel.handle({"action": "rename", "alias": "Desk", "name": "  Desk‮  2 "})
    assert list(hue.load_config()["lights"]) == ["Desk 2"]
    panel.handle({"action": "rename", "alias": "Desk 2", "name": "​"})  # nothing left: ignored
    assert list(hue.load_config()["lights"]) == ["Desk 2"]


def test_icon_names_are_checked(panel):
    panel.handle({"action": "icon", "alias": "Desk", "icon": "desk"})
    panel.handle({"action": "icon", "alias": "Desk", "icon": "<img src=x>"})
    assert hue.load_config()["icons"] == {ADDR: "desk"}


# ------------------------------------------------------------------ safety nets


def test_one_broken_light_cant_stop_the_panel(panel, caplog):
    def broken():
        raise ValueError("odd data from the light")
    panel.lights["Desk"].snapshot = broken
    with caplog.at_level(logging.ERROR):
        state = menubar.PanelController.snapshot(panel)
    assert state["lights"][0]["status"] == "connection lost"
    assert "odd data" in caplog.text


def test_background_failures_are_logged(caplog):
    worker = menubar.Worker()

    async def fails():
        raise RuntimeError("lost the light")

    with caplog.at_level(logging.WARNING):
        future = worker.submit(fails())
        with pytest.raises(RuntimeError):
            future.result(2)
        time.sleep(0.05)
    assert "lost the light" in caplog.text


PANEL = Path(menubar.__file__).resolve().parent / "panel.html"


def test_panel_is_one_page_with_its_script_pinned_by_hash():
    html = menubar.panel_html(PANEL)
    script = re.search(r"<script>(.*?)</script>", html, re.S).group(1)
    digest = base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()
    assert f"script-src 'sha256-{digest}'" in html
    assert "script-src 'unsafe-inline'" not in html
    assert "default-src 'none'" in html
    assert len(re.findall(r"<script\b", html)) == 1  # one script, the one the hash allows
    assert not re.search(r"<(script|link)\b[^>]*\b(src|href)=", html)  # nothing loaded from files
    assert script.strip() == (PANEL.with_name("panel.js")).read_text(encoding="utf-8").strip()


@pytest.mark.parametrize("file, old, new", [
    ("panel.html", "script-src 'unsafe-inline'", "script-src *"),             # the policy changed
    ("panel.html", '<script src="panel.js"></script>', ""),                   # the script tag gone
    ("panel.js", "post('ready');", "post('ready'); /* </script><b>x</b> */"),  # code that would break out
])
def test_unexpected_panel_files_dont_load(tmp_path, file, old, new):
    for name in ("panel.html", "panel.css", "panel.js"):
        text = PANEL.with_name(name).read_text(encoding="utf-8")
        if name == file:
            assert old in text
            text = text.replace(old, new)
        (tmp_path / name).write_text(text, encoding="utf-8")
    with pytest.raises(ValueError):
        menubar.panel_html(tmp_path / "panel.html")
