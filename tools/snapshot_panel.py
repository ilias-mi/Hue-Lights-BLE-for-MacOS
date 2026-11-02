"""Render the panel offscreen to PNGs (light + dark) without touching any lights.

Usage: uv run python tools/snapshot_panel.py OUT_DIR [STATE_JSON]
Uses built-in mock state unless STATE_JSON is given. Animations are disabled because an
offscreen WKWebView doesn't advance them (except the scroll-driven edge fades of .hscroll rows, which
follow the scroll position, not time). Prints any messages the page posted (JS errors included).
"""
import json, sys, objc
from pathlib import Path
from AppKit import NSApplication, NSAppearance, NSBitmapImageRep, NSPNGFileType
from Foundation import NSObject, NSURL, NSMakeRect, NSDate, NSRunLoop
from WebKit import WKWebView, WKWebViewConfiguration

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import menubar  # noqa: E402  (for panel_html: the page exactly as the app loads it)

html = Path(menubar.__file__).resolve().parent / "panel.html"
page = menubar.panel_html(html)
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
msgs = []

class H(NSObject, protocols=[objc.protocolNamed("WKScriptMessageHandler")]):
    def userContentController_didReceiveScriptMessage_(self, c, m):
        msgs.append(json.loads(str(m.body())))

def spin(t):
    NSRunLoop.currentRunLoop().runUntilDate_(NSDate.dateWithTimeIntervalSinceNow_(t))

NSApplication.sharedApplication()
state = {  # sample lights with generic names (the README screenshots are made from these)
  "lights": [
    {"alias": "Light Bar", "icon": "bar", "status": "connected", "ready": True, "on": True, "bri": 100, "kelvin": 2750, "mode": "ct", "xy": None, "effect": "none", "range": [2000, 6500], "supports": {"ct": True, "xy": True, "fx": True}},
    {"alias": "Desk Lamp", "icon": "desk", "status": "connected", "ready": True, "on": True, "bri": 31, "kelvin": None, "mode": "xy", "xy": [0.18, 0.12], "effect": "candle", "range": [2200, 6500], "supports": {"ct": True, "xy": True, "fx": True}},
    {"alias": "Reading Lamp", "icon": "desk", "status": "connected", "ready": True, "on": False, "bri": 70, "kelvin": 2200, "mode": "ct", "xy": None, "effect": "none", "range": [2200, 6500], "supports": {"ct": True, "xy": True, "fx": True}},
    {"alias": "Bedside Lamp", "icon": "table", "status": "not paired", "ready": False},
  ],
  "scan": {"scanning": False, "results": [], "done": True},
  "message": "",
  "presets": {"candle": 2000, "warm": 2700, "soft": 3000, "neutral": 4000, "cool": 5000, "daylight": 6500},
  "colours": {"red": "#ff3b30", "orange": "#ff9500", "yellow": "#ffcc00", "green": "#34c759", "cyan": "#32ade6", "blue": "#007aff", "purple": "#5856d6", "magenta": "#af52de", "pink": "#ff2d55"},
  "effects": ["candle", "fireplace", "prism", "sparkle", "opal", "glisten", "underwater", "cosmos", "sunbeam", "enchant"],
  "tempRange": [2000, 6500],
}
if len(sys.argv) > 2:  # optional: a JSON file with real state, e.g. from PanelController().snapshot()
    state = json.load(open(sys.argv[2]))
for dark in (False, True):
    cfg = WKWebViewConfiguration.alloc().init()
    h = H.alloc().init()
    cfg.userContentController().addScriptMessageHandler_name_(h, "hue")
    wv = WKWebView.alloc().initWithFrame_configuration_(NSMakeRect(0, 0, 340, 1000), cfg)
    wv.setAppearance_(NSAppearance.appearanceNamed_("NSAppearanceNameDarkAqua" if dark else "NSAppearanceNameAqua"))
    wv.loadHTMLString_baseURL_(page, NSURL.fileURLWithPath_(str(html)))  # as the app loads it
    spin(1.5)
    bg = "#2a2a2c" if dark else "#e8e8ea"
    js = ("window.onerror=(m,s,l)=>webkit.messageHandlers.hue.postMessage(JSON.stringify({action:'jserror',m,l}));"
          f"document.body.style.background='{bg}';document.head.insertAdjacentHTML('beforeend','<style>*:not(.hscroll),*::before,*::after{{animation:none!important}}*,*::before,*::after{{transition:none!important}}</style>');window.render({json.dumps(state)});"
          "document.querySelectorAll('.card.light')[1].querySelector('.chev').click();"
          "")
    wv.evaluateJavaScript_completionHandler_(js, lambda r, e: e and msgs.append({"action": "evalerror", "e": str(e)}))
    spin(1.2)
    done = {}
    def cb(img, err):
        done["img"], done["err"] = img, err
    wv.takeSnapshotWithConfiguration_completionHandler_(None, cb)
    while "img" not in done: spin(0.1)
    if done["err"]: print("snap error", done["err"])
    rep = NSBitmapImageRep.imageRepWithData_(done["img"].TIFFRepresentation())
    rep.representationUsingType_properties_(NSPNGFileType, None).writeToFile_atomically_(str(out / f"panel-{'dark' if dark else 'light'}.png"), True)
print("messages:", [m for m in msgs if m["action"] != "ready"])
