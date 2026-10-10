"""Shared test setup: the settings file goes to a temporary folder, so tests never touch the real one."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import hue  # noqa: E402


@pytest.fixture(autouse=True)
def config_path(tmp_path, monkeypatch):
    path = tmp_path / "hueble" / "lights.json"
    monkeypatch.setattr(hue, "CONFIG_PATH", path)
    return path


ADDR = "ED4CA1D8-D932-2029-66C4-A1F63B70D0F5"
ADDR2 = "0A1B2C3D-0000-1111-2222-333344445555"


class FakeLight:
    """Stands in for hue.HueLight: records what would go to the light, without Bluetooth."""

    def __init__(self, mireds=455, *, xy=True, ct=True, on=True, reaches=(153, 500)):
        self.supports_colour_xy = xy
        self.supports_colour_temp = ct
        self.supports_effects = False
        self.colour_temp_mode = True
        self.power_state = on
        self.colour_temp = mireds
        self.connected = True
        self.reaches = reaches  # (coolest, warmest) mireds it really goes to: it clamps to these, like a real light
        self.writes = []  # ("fade", mireds, tenths) or ("temp", mireds) or ("power", on) or ("bri", value)

    async def _write_gatt(self, uuid, buf):
        assert buf[:2] == b"\x03\x02" and buf[4:6] == b"\x05\x02"
        self.writes.append(("fade", int.from_bytes(buf[2:4], "little"), int.from_bytes(buf[6:8], "little")))

    async def set_colour_temp(self, mireds):
        self.writes.append(("temp", mireds))
        self.colour_temp = max(self.reaches[0], min(self.reaches[1], mireds))

    async def poll_colour_temp(self):
        return self.colour_temp

    async def poll_colour_xy(self):
        return (1.0, 1.0)  # showing white

    async def set_power(self, on):
        self.writes.append(("power", on))

    async def set_brightness(self, value):
        self.writes.append(("bri", value))

    async def set_colour_xy(self, x, y):
        self.writes.append(("xy", round(x, 3), round(y, 3)))
