"""Shared helpers for the Hue Lights menu bar app: saved-light config, colour maths and light commands."""

from __future__ import annotations

import json
import os
import re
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


# --------------------------------------------------------------------------- icon

# The "Bulb" light icon (24px stroke drawing, as LIGHT_ICONS.bulb in panel.html): the menu bar icon and the app icon.
BULB_SVG = ('<path d="M12 2.8a6.2 6.2 0 0 0-3.6 11.25c.5.37.85.95.85 1.6V17h5.5v-1.35c0-.65.35-1.23.85-1.6A6.2 6.2 0 0 0 12 2.8Z"/>'
            '<path d="M9.5 20.5h5"/>')


def bulb_svg(colour: str = "black", filled: bool = False, stroke: float = 1.9) -> bytes:
    """The bulb as an SVG document: outlined, or filled (the menu bar's "a light is on")."""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
            f'fill="{colour if filled else "none"}" stroke="{colour}" stroke-width="{stroke}" '
            f'stroke-linecap="round" stroke-linejoin="round">{BULB_SVG}</svg>').encode()


# --------------------------------------------------------------------------- light


def parse_effect_state(buf: bytes) -> dict:
    """Decode the effects characteristic: a list of tag-length-value items.

    Tags: 1 on/off, 2 brightness, 3 colour temperature (mireds, uint16), 4 colour (x, y as uint16 / 0xFFFF),
    6 effect (EffectType value, 0 = none), 8 effect speed. Unknown tags are skipped.
    """
    out, i, data = {}, 0, bytes(buf)
    while i + 2 <= len(data):
        tag, n = data[i], data[i + 1]
        val = data[i + 2 : i + 2 + n]
        i += 2 + n
        if len(val) < n:
            break
        if tag == 1 and n == 1:
            out["on"] = bool(val[0])
        elif tag == 2 and n == 1:
            out["bri"] = val[0]
        elif tag == 3 and n == 2:
            out["ct"] = int.from_bytes(val, "little")
        elif tag == 4 and n == 4:
            out["xy"] = (int.from_bytes(val[:2], "little") / 0xFFFF, int.from_bytes(val[2:], "little") / 0xFFFF)
        elif tag == 6 and n == 1:
            out["effect"] = val[0]
        elif tag == 8 and n == 1:
            out["speed"] = val[0]
    return out


class HueLight(HueBLE.HueBleLight):
    """HueBleLight with two fixes.

    - HueBLE decides what a light supports from the values it has stored ("supports colour" = it has an xy),
      and it decodes the effects characteristic by its length only. A white-only bulb running an effect
      replies with 12 bytes (on, brightness, effect, speed), which HueBLE reads as "colour + xy": the bulb then
      appears to support colour and to show one, and its effect reads as none. Here capabilities come from
      the characteristics the light offers (fixed at connect), and colour/temperature are only reported for
      lights that have them.
    - The effects characteristic is parsed as tag-length-value items (parse_effect_state), both when polled
      and when the light notifies a change.
    """

    def __init__(self, ble_device) -> None:
        super().__init__(ble_device)
        self._caps: dict | None = None  # {"ct", "xy", "fx"}: the characteristics the light offers
        self._fx: dict = {}  # the last decoded effects state

    async def _determine_services(self) -> None:
        await super()._determine_services()
        services = self._client.services
        self._caps = {
            "ct": services.get_characteristic(HueBLE.UUID_TEMPERATURE) is not None,
            "xy": services.get_characteristic(HueBLE.UUID_XY_COLOUR) is not None,
            "fx": services.get_characteristic(HueBLE.UUID_EFFECTS) is not None,
        }

    async def _subscribe_to_light(self) -> None:
        # HueBLE subscribes to the effects characteristic with its own decoder; also feed every update to ours
        client = self._client

        async def start_notify(char, callback, **kwargs):
            if str(char).lower() == HueBLE.UUID_EFFECTS:
                inner = callback

                def callback(handle, data):
                    self._fx = parse_effect_state(data)
                    inner(handle, data)

            return await type(client).start_notify(client, char, callback, **kwargs)

        client.start_notify = start_notify
        try:
            await super()._subscribe_to_light()
        finally:
            del client.start_notify

    async def poll_effects(self, write_state: bool = True) -> tuple[HueBLE.EffectType, int]:
        state = parse_effect_state(await self._read_gatt(HueBLE.UUID_EFFECTS))
        if write_state:
            self._fx = state
            if "on" in state:
                self._power_on = state["on"]
            if "bri" in state:
                self._brightness = state["bri"]
        return HueBLE.EffectType(state.get("effect", 0)), state.get("speed", 0)

    def _has(self, cap: str) -> bool | None:
        return None if self._caps is None else self._caps[cap]

    @property
    def supports_colour_temp(self) -> bool:
        has = self._has("ct")
        return super().supports_colour_temp if has is None else has

    @property
    def supports_colour_xy(self) -> bool:
        has = self._has("xy")
        return super().supports_colour_xy if has is None else has

    @property
    def supports_effects(self) -> bool:
        has = self._has("fx")
        return super().supports_effects if has is None else has

    @property
    def colour_xy(self) -> tuple[float, float] | None:
        return self._colour_xy if self.supports_colour_xy else None

    @property
    def colour_temp(self) -> int | None:
        return self._colour_temp if self.supports_colour_temp else None

    @property
    def effect(self) -> tuple[HueBLE.EffectType, int] | None:
        if not self.supports_effects:
            return None
        return HueBLE.EffectType(self._fx.get("effect", 0)), self._fx.get("speed", 0)


# --------------------------------------------------------------------------- config


# Light names come from Bluetooth advertisements (any nearby device can pick one) and from renaming. Keep
# them plain: no control or invisible formatting characters (e.g. right-to-left overrides that disguise a
# name), single spaces, and a sensible length.
NAME_MAX = 40
_NAME_JUNK = re.compile(r"[\x00-\x1f\x7f-\x9f\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff]")
ICON_NAME = re.compile(r"[a-z]{1,20}")  # keys of LIGHT_ICONS in panel.html
# A light's address: a CoreBluetooth UUID on macOS (a MAC address elsewhere). Anything else in the settings
# file or a scan is not a light we could reach, and is dropped before it gets near the panel or the log.
_ADDRESS = re.compile(r"[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}"
                      r"|[0-9A-Fa-f]{2}(?::[0-9A-Fa-f]{2}){5}")


def valid_address(address) -> bool:
    return isinstance(address, str) and _ADDRESS.fullmatch(address) is not None


def clean_name(name, fallback: str = "Hue light") -> str:
    name = " ".join(_NAME_JUNK.sub("", str(name or "")).split())[:NAME_MAX].strip()
    return name or fallback


def load_config() -> dict:
    """Saved lights, their learned colour-temperature limits and chosen icons:
    {"lights": {alias: address}, "limits": {address: {"max_mireds": int, "min_mireds": int}},
     "icons": {address: icon name}}.

    A file that can't be read is set aside (lights.json.corrupt) rather than stopping the app from starting,
    and every entry is checked, so a hand-edited or damaged file can't put anything odd into the app.
    """
    data = {}
    for path, mode in ((CONFIG_PATH.parent, 0o700), (CONFIG_PATH, 0o600)):  # older installs: tighten to this user only
        try:
            if path.exists() and path.stat().st_mode & 0o077:
                os.chmod(path, mode)
        except OSError:
            pass
    if CONFIG_PATH.exists():
        try:
            data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError("not an object")
        except (OSError, ValueError):
            try:
                os.replace(CONFIG_PATH, CONFIG_PATH.with_name(CONFIG_PATH.name + ".corrupt"))
            except OSError:
                pass
            data = {}
    lights = {}
    for alias, addr in (data.get("lights") or {}).items() if isinstance(data.get("lights"), dict) else []:
        if valid_address(addr) and addr not in lights.values():
            name, n = clean_name(alias), 2
            base = name
            while name in lights:
                name, n = f"{base} {n}", n + 1
            lights[name] = addr
    icons = {a: i for a, i in (data.get("icons") or {}).items()
             if valid_address(a) and isinstance(i, str) and ICON_NAME.fullmatch(i)} if isinstance(data.get("icons"), dict) else {}
    raw_limits = data.get("limits") if isinstance(data.get("limits"), dict) else {}
    limits = {addr: lim for addr, lim in ((a, plausible_limits(l)) for a, l in raw_limits.items()
                                          if valid_address(a) and isinstance(l, dict)) if lim}
    layout = data.get("layout") if data.get("layout") in (1, 2) else 1  # the panel layout last used
    groups = clean_groups(data.get("groups"))  # layout 2's groups
    return {"lights": lights, "limits": limits, "icons": icons, "layout": layout, "groups": groups}


def clean_groups(groups, known: set[str] | None = None) -> list[list[str]]:
    """Layout 2's groups as lists of light addresses, each light in at most one group and listed once, empty
    groups dropped (and with `known`, only those lights). From the settings file or the panel: checked here."""
    seen, out = set(), []
    for g in groups if isinstance(groups, list) else []:
        ids = []
        for a in g if isinstance(g, list) else []:
            if valid_address(a) and a not in seen and (known is None or a in known):
                seen.add(a)
                ids.append(a)
        if ids:
            out.append(ids)
    return out


# Every Hue white/colour light reaches at least 2500K at the warm end and 4000K at the cool end (most do
# 2000/2200–6500K). A learned limit outside these bands came from a misread (e.g. read back while the light
# was still in colour mode or running an effect), and would lock the light out of most of its white range.
WARM_LIMIT_MIREDS = (400, 500)  # 2500K–2000K
COOL_LIMIT_MIREDS = (153, 250)  # 6500K–4000K


def plausible_limits(lim: dict) -> dict:
    """Only the learned colour-temperature limits that a real Hue light could have."""
    out = {}
    for key, (lo, hi) in (("max_mireds", WARM_LIMIT_MIREDS), ("min_mireds", COOL_LIMIT_MIREDS)):
        v = lim.get(key)
        if isinstance(v, int) and not isinstance(v, bool) and lo <= v <= hi:
            out[key] = v
    return out


def save_config(cfg: dict) -> None:
    """Write the config readable by this user only, atomically: a crash mid-save can't leave a broken file."""
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    tmp = CONFIG_PATH.with_name(CONFIG_PATH.name + ".tmp")
    # O_NOFOLLOW: never write through a symbolic link planted where the temporary file goes
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        os.fchmod(f.fileno(), 0o600)  # also if an old temporary file was left with other permissions
        f.write(json.dumps(cfg, indent=2))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, CONFIG_PATH)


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


def kelvin_to_xy(kelvin: float) -> tuple[float, float]:
    """Colour temperature → CIE xy on the Planckian locus (Kim et al. approximation, 1667–25000K)."""
    t = min(25000.0, max(1667.0, kelvin))
    if t <= 4000:
        x = -0.2661239e9 / t**3 - 0.2343589e6 / t**2 + 0.8776956e3 / t + 0.179910
    else:
        x = -3.0258469e9 / t**3 + 2.1070379e6 / t**2 + 0.2226347e3 / t + 0.240390
    if t <= 2222:
        y = -1.1063814 * x**3 - 1.34811020 * x**2 + 2.18555832 * x - 0.20219683
    elif t <= 4000:
        y = -0.9549476 * x**3 - 1.37418593 * x**2 + 2.09137015 * x - 0.16748867
    else:
        y = 3.0817580 * x**3 - 5.87338670 * x**2 + 3.75112997 * x - 0.37001483
    return x, y


# Effects that work in white (they carry a colour temperature); the others need a colour bulb.
WHITE_EFFECTS = (HueBLE.EffectType.CANDLE, HueBLE.EffectType.FIREPLACE)


def effects_for(light: HueBLE.HueBleLight) -> list[str]:
    """The effects worth offering for a light: all of them on colour bulbs, the white ones otherwise."""
    if not light.supports_effects:
        return []
    usable = [e for e in HueBLE.EffectType if e is not HueBLE.EffectType.NONE]
    if not light.supports_colour_xy:
        usable = [e for e in usable if e in WHITE_EFFECTS]
    return [e.name.lower() for e in usable]


async def set_effect(light: HueBLE.HueBleLight, effect: HueBLE.EffectType, speed: int) -> None:
    """Start an effect, or stop it (EffectType.NONE), with a command that suits the light.

    The effect command carries the light's colour or temperature. HueBLE's helpers need one of them, but
    - a white-only bulb has neither (reading its temperature fails), so it gets a command without them;
    - a colour bulb showing white reads xy (1, 1), which isn't a colour: sending that back as one is invalid,
      so white is sent as a temperature, and a colour effect started from white uses the white's xy.
    """
    bri = max(1, min(254, await light.poll_brightness() or 200))
    colour = None
    if light.supports_colour_xy:
        xy = tuple(await light.poll_colour_xy() or ())
        if len(xy) == 2 and xy not in ((0.0, 0.0), (1.0, 1.0)):
            colour = xy
    wants_white = effect in WHITE_EFFECTS or (effect is HueBLE.EffectType.NONE and colour is None)
    if wants_white or not light.supports_colour_xy:
        if light.supports_colour_temp:
            await light.set_temperature_effect(await light.poll_colour_temp() or 370, bri, effect, speed)
            return
        # white-only bulb: on/off, brightness, effect (0 = none) and speed, as tag-length-value items
        items = [("0101", 1), ("0201", bri), ("0601", effect.value)]
        if effect is not HueBLE.EffectType.NONE:
            items.append(("0801", max(1, min(254, speed))))
        await light._write_gatt(HueBLE.UUID_EFFECTS, b"".join(bytes.fromhex(tag) + bytes([v]) for tag, v in items))
        return
    if colour is None:  # a colour effect started from white: begin at that white
        mireds = await light.poll_colour_temp() if light.supports_colour_temp else None
        colour = kelvin_to_xy(1_000_000 / mireds) if mireds else kelvin_to_xy(2700)
    await light.set_colour_effect(colour[0], colour[1], bri, effect, speed)


async def set_colour_temp_fade(light: HueBLE.HueBleLight, mireds: int, tenths: int) -> None:
    """Set the colour temperature with a fade of `tenths` × 100ms (0 = at once), through the combined
    control characteristic (the effects one): tag 03 is the temperature, tag 05 the fade time. A plain
    temperature write (HueBLE's set_colour_temp) always fades over the bulb's default, about 0.4s."""
    mireds = max(153, min(500, int(mireds)))
    await light._write_gatt(HueBLE.UUID_EFFECTS, bytes.fromhex("0302") + mireds.to_bytes(2, "little")
                            + bytes.fromhex("0502") + max(0, int(tenths)).to_bytes(2, "little"))


# --------------------------------------------------------------------------- light commands


async def set_temp(light: HueBLE.HueBleLight, mireds: int) -> str | None:
    """White at this colour temperature (mireds), and on. Returns a message if the light can't do it."""
    if not light.supports_colour_temp:
        return "this light does not support colour temperature"
    await light.set_colour_temp(mireds)
    await light.set_power(True)
    return None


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
        return await set_temp(light, parse_temp(args[0]))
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
        if effect not in WHITE_EFFECTS and effect is not HueBLE.EffectType.NONE and not light.supports_colour_xy:
            return f"{args[0]} needs a colour light"
        await set_effect(light, effect, int(args[1]) if len(args) > 1 else 128)
    else:
        raise ValueError(f"unknown command {cmd!r}")
    return None
