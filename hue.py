"""Shared helpers for the Hue Lights menu bar app: saved-light config, colour maths and light commands."""

from __future__ import annotations

import json
from pathlib import Path

import HueBLE

CONFIG_PATH = Path.home() / ".config" / "hueble" / "lights.json"
FIND_TIMEOUT = 15

NAMED_COLOURS = {  # Apple system colours: vivid without the harshness of pure RGB
    "red": "#ff3b30",
    "orange": "#ff9500",
    "yellow": "#ffcc00",
    "green": "#34c759",
    "cyan": "#32ade6",
    "blue": "#007aff",
    "purple": "#5856d6",
    "magenta": "#af52de",
    "pink": "#ff2d55",
    "white": "#ffffff",
}

TEMP_PRESETS = {  # kelvin
    "candle": 2000,
    "warm": 2700,
    "soft": 3000,
    "neutral": 4000,
    "cool": 5000,
    "daylight": 6500,
}


# --------------------------------------------------------------------------- config


def load_config() -> dict:
    """Saved lights, their learned colour-temperature limits and chosen icons:
    {"lights": {alias: address}, "limits": {address: {"max_mireds": int, "min_mireds": int}},
     "icons": {address: icon name}}.
    """
    data = json.loads(CONFIG_PATH.read_text()) if CONFIG_PATH.exists() else {}
    return {"lights": data.get("lights", {}), "limits": data.get("limits", {}), "icons": data.get("icons", {})}


def save_config(cfg: dict) -> None:
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(cfg, indent=2))


# --------------------------------------------------------------------------- colour helpers


def parse_colour(value: str) -> tuple[float, float]:
    """Colour name or #rgb / #rrggbb → CIE xy."""
    value = NAMED_COLOURS.get(value.lower(), value)
    h = value.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(f"Unknown colour {value!r} (use a name or #rrggbb)")
    r, g, b = (int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))
    return rgb_to_xy(r, g, b)


def rgb_to_xy(r: float, g: float, b: float) -> tuple[float, float]:
    """sRGB (0..1) -> CIE 1931 xy, per Philips' published conversion."""

    def gamma(c: float) -> float:
        return ((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92

    r, g, b = gamma(r), gamma(g), gamma(b)
    X = r * 0.664511 + g * 0.154324 + b * 0.162028
    Y = r * 0.283881 + g * 0.668433 + b * 0.047685
    Z = r * 0.000088 + g * 0.072310 + b * 0.986039
    s = X + Y + Z
    if s == 0:
        return 0.3227, 0.329  # white point
    return X / s, Y / s


def parse_temp(value: str) -> int:
    """Preset name or kelvin ("2700" / "2700k") → mireds."""
    kelvin = TEMP_PRESETS.get(value.lower()) or int(value.lower().rstrip("k"))
    return round(1_000_000 / kelvin)


def pct_to_bri(pct: float) -> int:
    return max(1, min(254, round(pct / 100 * 254)))


# --------------------------------------------------------------------------- light commands


def needs_pairing(e: BaseException) -> bool:
    """True if a HueBLE error means the Mac isn't paired with the light."""
    text = ""
    cause: BaseException | None = e
    while cause is not None:
        text += " " + str(cause)
        cause = cause.__cause__
    return any(s in text for s in ("Insufficient Authentication", "Insufficient Encryption", "Unable to read"))


async def apply(light: HueBLE.HueBleLight, cmd: str, args: list[str]) -> str | None:
    """Run one command on a connected light. Returns a message if the light can't do it."""
    if cmd == "on":
        await light.set_power(True)
    elif cmd == "off":
        await light.set_power(False)
    elif cmd == "bri":
        pct = float(args[0])
        if pct <= 0:
            await light.set_power(False)
        else:
            await light.set_brightness(pct_to_bri(pct))
            await light.set_power(True)
    elif cmd == "temp":
        if not light.supports_colour_temp:
            return "this light does not support colour temperature"
        await light.set_colour_temp(parse_temp(args[0]))
        await light.set_power(True)
    elif cmd == "color":
        if not light.supports_colour_xy:
            return "this light does not support colour"
        x, y = parse_colour(args[0])
        await light.set_colour_xy(x, y)
        await light.set_power(True)
    elif cmd == "effect":
        if not light.supports_effects:
            return "this light does not support effects"
        effect = HueBLE.EffectType[args[0].upper()]
        speed = int(args[1]) if len(args) > 1 else 128
        bri = await light.poll_brightness() or 200
        if light.supports_colour_xy and effect not in (HueBLE.EffectType.CANDLE, HueBLE.EffectType.FIREPLACE):
            x, y = await light.poll_colour_xy() or (0.5, 0.4)
            await light.set_colour_effect(x, y, bri, effect, speed)
        else:
            ct = await light.poll_colour_temp() or 370
            await light.set_temperature_effect(ct, bri, effect, speed)
    else:
        raise ValueError(f"unknown command {cmd!r}")
    return None
