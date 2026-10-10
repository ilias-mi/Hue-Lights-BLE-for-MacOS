"""Render the app icon: the panel's "Bulb" (as in the menu bar, hue.bulb_svg), glowing on a dark tile.

Usage: python tools/make_icon.py OUT.icns   (make_app.sh runs this; needs macOS's iconutil)
"""
import subprocess
import sys
import tempfile
from pathlib import Path

from AppKit import (
    NSBezierPath,
    NSBitmapImageRep,
    NSColor,
    NSCompositingOperationSourceOver,
    NSGradient,
    NSGraphicsContext,
    NSImage,
    NSPNGFileType,
    NSShadow,
)
from Foundation import NSData, NSMakeRect, NSMakeSize, NSZeroRect

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # make_app.sh runs this from macapp/
import hue  # noqa: E402


def rgb(r, g, b, a=1.0):
    return NSColor.colorWithSRGBRed_green_blue_alpha_(r / 255, g / 255, b / 255, a)


def bulb(stroke_colour: str) -> NSImage:
    """The bulb outline, a vector image (it renders sharp at every icon size)."""
    data = hue.bulb_svg(stroke_colour, stroke=1.6)
    return NSImage.alloc().initWithData_(NSData.dataWithBytes_length_(data, len(data)))


def render(px: int) -> NSBitmapImageRep:
    rep = NSBitmapImageRep.alloc().initWithBitmapDataPlanes_pixelsWide_pixelsHigh_bitsPerSample_samplesPerPixel_hasAlpha_isPlanar_colorSpaceName_bytesPerRow_bitsPerPixel_(
        None, px, px, 8, 4, True, False, "NSDeviceRGBColorSpace", 0, 0)
    rep.setSize_(NSMakeSize(px, px))
    ctx = NSGraphicsContext.graphicsContextWithBitmapImageRep_(rep)
    NSGraphicsContext.saveGraphicsState()
    NSGraphicsContext.setCurrentContext_(ctx)
    s = px / 1024  # design on a 1024 canvas (macOS icon grid: 824 tile, 100 margin)
    tile = NSBezierPath.bezierPathWithRoundedRect_xRadius_yRadius_(NSMakeRect(100 * s, 100 * s, 824 * s, 824 * s), 185 * s, 185 * s)
    NSGradient.alloc().initWithStartingColor_endingColor_(rgb(58, 58, 64), rgb(22, 22, 26)).drawInBezierPath_angle_(tile, -90)
    # a warm pool of light behind the bulb
    tile.addClip()
    NSGradient.alloc().initWithColors_([rgb(255, 196, 92, 0.55), rgb(255, 160, 60, 0.0)]).drawFromCenter_radius_toCenter_radius_options_(
        (512 * s, 560 * s), 0, (512 * s, 560 * s), 400 * s, 0)
    # the bulb, glowing
    glyph = bulb("#ffd678")
    w = h = 560 * s
    shadow = NSShadow.alloc().init()
    shadow.setShadowColor_(rgb(255, 170, 60, 0.9))
    shadow.setShadowBlurRadius_(60 * s)
    shadow.setShadowOffset_(NSMakeSize(0, 0))
    shadow.set()
    glyph.drawInRect_fromRect_operation_fraction_(NSMakeRect(512 * s - w / 2, 512 * s - h / 2, w, h), NSZeroRect, NSCompositingOperationSourceOver, 1.0)
    NSGraphicsContext.restoreGraphicsState()
    return rep


def main() -> None:
    out = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        iconset = Path(tmp) / "icon.iconset"
        iconset.mkdir()
        for pt in (16, 32, 128, 256, 512):
            for scale in (1, 2):
                name = f"icon_{pt}x{pt}{'@2x' if scale == 2 else ''}.png"
                render(pt * scale).representationUsingType_properties_(NSPNGFileType, None).writeToFile_atomically_(str(iconset / name), True)
        subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(out)], check=True)


if __name__ == "__main__":
    main()
