"""hue.py: settings file, input cleaning, colour maths and the light's binary formats."""

import asyncio
import json
import os

import pytest

import hue
from conftest import ADDR, ADDR2, FakeLight


# ------------------------------------------------------------------ settings file


def test_missing_config_gives_defaults():
    assert hue.load_config() == {"lights": {}, "limits": {}, "icons": {}, "layout": 1, "groups": []}


def test_config_round_trip(config_path):
    cfg = {"lights": {"Desk": ADDR}, "limits": {ADDR: {"max_mireds": 454}}, "icons": {ADDR: "desk"},
           "layout": 2, "groups": [[ADDR]]}
    hue.save_config(cfg)
    assert hue.load_config() == cfg
    assert config_path.stat().st_mode & 0o777 == 0o600
    assert config_path.parent.stat().st_mode & 0o777 == 0o700


def test_config_drops_anything_odd(config_path):
    config_path.parent.mkdir(parents=True)
    config_path.write_text(json.dumps({
        "lights": {"Desk": ADDR, "Bad": "not-an-address", "Dup": ADDR, "Evil‮Name\x00": ADDR2, "Num": 5},
        "limits": {ADDR: {"max_mireds": 454, "min_mireds": 300}, "x": {"max_mireds": 454}},  # 300 = 3300K: implausible
        "icons": {ADDR: "desk", ADDR2: "<script>", "x": "bulb"},
        "layout": 7,
        "groups": [[ADDR, ADDR, "junk"], "nope", [ADDR2]],
        "default": "Desk",
    }), encoding="utf-8")
    cfg = hue.load_config()
    assert cfg["lights"] == {"Desk": ADDR, "EvilName": ADDR2}
    assert cfg["limits"] == {ADDR: {"max_mireds": 454}}
    assert cfg["icons"] == {ADDR: "desk"}
    assert cfg["layout"] == 1
    assert cfg["groups"] == [[ADDR], [ADDR2]]


def test_unreadable_config_is_set_aside(config_path):
    config_path.parent.mkdir(parents=True)
    config_path.write_text("{not json", encoding="utf-8")
    assert hue.load_config()["lights"] == {}
    assert config_path.with_name("lights.json.corrupt").exists()


def test_save_refuses_a_planted_link(config_path, tmp_path):
    config_path.parent.mkdir(parents=True)
    target = tmp_path / "elsewhere"
    target.write_text("keep", encoding="utf-8")
    os.symlink(target, config_path.with_name("lights.json.tmp"))
    with pytest.raises(OSError):
        hue.save_config({"lights": {}})
    assert target.read_text(encoding="utf-8") == "keep"


def test_config_with_non_ascii_names(config_path):
    hue.save_config({"lights": {"Küche …": ADDR}, "limits": {}, "icons": {}, "layout": 1, "groups": []})
    assert hue.load_config()["lights"] == {"Küche …": ADDR}


# ------------------------------------------------------------------ input cleaning


@pytest.mark.parametrize("raw, clean", [
    ("  Desk   lamp ", "Desk lamp"),
    ("a‮b​c\x07d", "abcd"),  # direction overrides, invisible and control characters
    ("x" * 100, "x" * hue.NAME_MAX),
    ("", "Hue light"),
    (None, "Hue light"),
])
def test_clean_name(raw, clean):
    assert hue.clean_name(raw) == clean


@pytest.mark.parametrize("address, ok", [
    (ADDR, True), (ADDR.lower(), True), ("AA:BB:CC:DD:EE:FF", True),
    ("", False), ("ED4CA1D8", False), (ADDR + "0", False), ("../../etc", False), (None, False), (42, False),
])
def test_valid_address(address, ok):
    assert hue.valid_address(address) is ok


def test_plausible_limits():
    assert hue.plausible_limits({"max_mireds": 454, "min_mireds": 153}) == {"max_mireds": 454, "min_mireds": 153}
    assert hue.plausible_limits({"max_mireds": 300, "min_mireds": 454}) == {}  # a colour-mode misread
    assert hue.plausible_limits({"max_mireds": True, "min_mireds": "153"}) == {}


# ------------------------------------------------------------------ colour maths


def test_parse_temp():
    assert hue.parse_temp("2700k") == 370
    assert hue.parse_temp("6500") == 154
    assert hue.parse_temp("warm") == 370


def test_parse_colour():
    x, y = hue.parse_colour("#ff0000")
    assert 0.6 < x < 0.75 and 0.25 < y < 0.35
    assert hue.parse_colour("red") == hue.parse_colour(hue.NAMED_COLOURS["red"])
    assert hue.parse_colour("#000") == (0.3227, 0.329)  # black: the white point, not a division by zero
    with pytest.raises(ValueError):
        hue.parse_colour("#12345")


def test_kelvin_to_xy_is_on_the_white_curve():
    x, y = hue.kelvin_to_xy(6500)
    assert abs(x - 0.313) < 0.005 and abs(y - 0.324) < 0.005
    x, y = hue.kelvin_to_xy(2700)
    assert abs(x - 0.460) < 0.005 and abs(y - 0.411) < 0.005


def test_pct_to_bri():
    assert hue.pct_to_bri(100) == 254
    assert hue.pct_to_bri(0.1) == 1


# ------------------------------------------------------------------ the light's binary formats


def test_parse_effect_state():
    buf = bytes.fromhex("0101" "01" "0201" "80" "0302" "7201" "0601" "01" "0801" "40")
    assert hue.parse_effect_state(buf) == {"on": True, "bri": 128, "ct": 370, "effect": 1, "speed": 64}


def test_parse_effect_state_survives_bad_data():
    assert hue.parse_effect_state(b"") == {}
    assert hue.parse_effect_state(bytes.fromhex("0201")) == {}  # truncated: length says 1, no value
    assert hue.parse_effect_state(bytes.fromhex("0202ffff" "0101" "01")) == {"on": True}  # wrong length: skipped
    assert hue.parse_effect_state(bytes.fromhex("ff03aabbcc" "0201" "05")) == {"bri": 5}  # unknown tag: skipped


def test_set_colour_temp_fade_command():
    light = FakeLight()
    asyncio.run(hue.set_colour_temp_fade(light, 9999, 1))
    asyncio.run(hue.set_colour_temp_fade(light, 300, 0))
    assert light.writes == [("fade", 500, 1), ("fade", 300, 0)]  # clamped to what lights accept


def test_needs_pairing_follows_the_cause_chain():
    try:
        try:
            raise RuntimeError("GATT Protocol Error: Insufficient Authentication")
        except RuntimeError as inner:
            raise ConnectionError("read failed") from inner
    except ConnectionError as e:
        assert hue.needs_pairing(e)
    assert not hue.needs_pairing(TimeoutError("timed out"))


def test_effects_for():
    light = FakeLight(xy=False)
    light.supports_effects = True
    assert hue.effects_for(light) == ["candle", "fireplace"]
    light.supports_effects = False
    assert hue.effects_for(light) == []
