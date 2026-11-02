# The panel UI

The UI is three files:

| File | Contents |
|---|---|
| `panel.html` | The markup and the content security policy |
| `panel.css` | The styles: theme colours, the light pad and its lighting, the two layouts, the orb system (at the end) |
| `panel.js` | The script: talking to Python, the light pad, cards, the shared pad, the pager |

The app joins them into one self-contained page (`menubar.panel_html`) and shows it in a WKWebView inside the popover; see [Security](#security). This page explains how the UI is built and the rules that keep it fast and stable.

## Talking to Python

- `post(action, data)` sends a message to Python (see [the protocol](architecture.md#the-page-protocol)).
- `window.render(state)` is called by Python with the full state, only when it changed, and at most every 0.3 s while the panel is open.

### Optimistic UI

User input updates the page at once and marks the control with `touch(key)`. For about 1.8 s, `render()` ignores incoming values for marked controls, so state arriving from the lights never makes a slider jump back.

### Rebuild versus patch

A light card is rebuilt only when its structure changes (alias, ready, supports, status; see `cardStructure`). Otherwise `updateCard()` patches it in place, which keeps a slider being dragged, an open card and a rename field intact.

`updateCard` runs on every pointer move during a drag, so it must not read layout (for example `clientWidth` or `scrollLeft`): that forces a synchronous layout each time. It only does so when the effect changes.

## The light pad (`makePad`)

```js
makePad(pad, { key, axis, toggle, preview, commitBri, commitX })
```

One 2D control per card:
- **y** is brightness (1–100).
- **x** comes from `axis()`:
  - `ctAxis(range)`: kelvin, with the white presets, in white mode
  - `hueAxis()`: 0–360°, with presets at the named colours' hues, in colour mode
  - `null`: brightness only (a white-only bulb)

Axes are cached in `axisCache` because they're read on every pointer move. The pad's x value is `pad._v` (kelvin or hue).

### The orb

The light's icon (`.bulb`) is the handle, placed with `--x` and `--y` (0–1). Its centre moves between `--E` (the radius `--R` plus an inner margin, `PAD_INSET`) and size − `--E`, so it never touches the pad's edge; `fracAt` and `edge()` mirror this. `size()` caches the pad size and orb radius, and a ResizeObserver clears the cache. It never caches a zero size: pads are built off-page, and a cached 0 pinned every drag to the minimum.

### Interaction

- Tapping the orb toggles power. Its hit area is exactly its radius (11 px), because neighbouring presets are only about 16 px apart.
- Dragging is axis-aware: x only starts changing after 8 px of horizontal movement, y after 5 px, so a vertical drag never switches a coloured light to white.
- Only changed axes are previewed and committed, throttled to animation frames, plus the final value on release.
- Tapping off the orb moves the light there.
- Hovering shows `.orb-hover` on the orb, or `.aim` (a ring where a click would land, snapped as the click would be) elsewhere.
- `.readout` shows the values only while adjusting and hides 1.4 s later.
- `pad.sync()` skips keys that were touched recently (`<key>:pow|bri|k`). `pad.force()` is how the shared pad moves a light's card pad.

### Presets and snapping

`pad.setTicks()` builds the preset grid:
- `.gl.v[data-k]` vertical lines for the white presets
- `.gl.h[data-b]` horizontal lines for `BRI_PRESETS`
- `.sink[data-k][data-b]` wells where they cross

A light with no x axis gets one vertical groove and a column of sinks at x = 0.5. Presets are clamped to the light's range by `presetList`.

Snapping is in pixels via `tol(px)`: 4 px when dragging, 5 px for taps and hover. Keep these small: brightness presets are only about 16 px apart, and a bigger tolerance makes every tap snap. Each new snap posts `haptic`.

### Lighting

The grid is engraved: lines are 3 px grooves (`--groove-floor/wall/lip`), and the orb is the only light source.
- `catchLight` sets per groove `--catch` (from its distance to the orb, `LINE_REACH`) and `--side` (which wall faces the orb), centred level with the orb (`--ox`/`--oy`).
- `--full` marks the groove the orb sits on: light runs along it and fades with distance (`--fall`).
- Each sink gets `--catch` (80 px falloff) and `--sx`/`--sy`, the direction the light comes from.
- `.pool` is the light the orb casts, with a bright core and long soft tail.

These are registered `@property`s, so they can transition.

The pad's **rim** catches the light too, brightest on the stretch of edge nearest the orb. On a card it's `.pad::after`: a 1.5 px ring (the box masked to its padding) with a radial gradient centred on `--ox`/`--oy`, so it follows the orb from CSS alone, at no measurable cost. The shared pad has a light per group, so `roomLight` writes one gradient per lit group into its `.rim` element (a style on that element, not a variable on the pad, which would restyle every groove per move); that costs about 0.4 ms per move. Light mode uses the grooves' richer colour (`--rc`, or `rimColour` in the script), and a change of appearance redraws the shared pad's rim. In light mode, lines use `--lc`, a more saturated version of the light's colour, so it still reads on the pale pad. The extra chroma fades out for near-neutral whites, whose hue is meaningless: a fixed boost made cool white (6500K, hue 95°) glow yellow-green.

## Colour mode

`lightMode(l)` is `xy` for a light showing a colour. The pad's x axis is then the hue, and `.satbar` sets the saturation. Colours go out as hex from `hsvRgb(h, s)`; value is always full, because brightness is the y axis.

`hsMemo[alias]` keeps the hue and saturation the user picked: lights report gamut-shifted xy, so converting it back would move the handle. The memo is trusted while the light still reports the xy it settled on (`hsOf`), and kept while the light is white, so switching back to colour restores it. `setMode` switches between white and colour; white returns to the light's last kelvin, clamped to its range.

## Card header and dropdown

The `.head` row above the pad holds the name and status, the White/Colour `.seg` (lights with both ct and xy) and the expand toggle (`.chev`). The status never says On/Off or White/Colour (the orb and the switch show that); it's empty unless there's an effect or a reconnect.

The dropdown (`.details`) clips its content only while opening or closing, so glows aren't cut off. That's CSS: `overflow` switches with a discrete transition (`transition-behavior: allow-discrete`), delayed by `--open-time` (the opening animation's length) when opening and immediate when closing. Reduced motion sets `--open-time` to 0. The ⌄ button reports its state with `aria-expanded`. Its column is `minmax(0, 1fr)` and the inner div has `min-width: 0`, so a wide sideways row can't push controls past the card's edge.

Sections in the dropdown:
- **Effect** (an on/off `.switch`): on runs `fxMemo[alias]` or the first effect; off sends `none`. The chips show only while it's on.
- **Icon** (a `.disclose` row, not a switch: choosing an icon isn't on or off): the whole row is a button with `aria-expanded`, and its › turns to ⌄ while the picker shows; `iconOpen` keeps it open across rebuilds. Icons are two rows of fixed 34 px tiles that scroll sideways. Never squeeze them into a fixed column count: with a permanent scrollbar, the last column was cut off.

## Sideways scrolling

`makeScroller(row)` handles the rows that scroll sideways (effects, icons):
- a `wheel` listener scrolls the row for sideways deltas (trackpad swipe) and Shift + wheel
- click and drag scrolls without triggering a chip
- the edge fades are CSS: a scroll-driven animation on the row (`animation-timeline: scroll(self inline)`) sets `--fl`/`--fr`, so there's no script per scroll. A row that doesn't scroll has no scroll range, so no fades.

Never convert vertical wheel events into sideways scrolling: that trapped the panel's scrolling whenever the pointer was over the row.

The document (viewport) scrolls, not `body`; don't hide its scrollbar. Python caps the popover at the screen's visible height (minus 40) and `PANEL_MAX_HEIGHT`.

## Two layouts (`makePager`)

Layout 2 (one shared pad, `#page2`) and layout 1 (a card per light, `#page1`) sit side by side in `.pager > .track`, the shared pad on the left. The pager works with positions; each page's `data-layout` is the number that's saved, and `pager.show(layout)` moves to a layout by that number.
- A sideways wheel or swipe anywhere moves between them; rows that scroll sideways cancel the event first.
- The track follows the fingers a little, then snaps once the swipe passes 18% of the width, or springs back. Momentum is ignored for 600 ms after a switch.
- The hidden page is `inert`. The pager's height follows the active page, deferred from its ResizeObserver (changing layout inside the callback causes a ResizeObserver loop error).
- The layout last used is saved (`layout` action, returned as `state.layout`).

## Layout 2: the shared pad (`updateRoom`)

Every ready light belongs to exactly one group (`groups`, keyed by light `id`, the address, so renaming keeps it).

- **Saving**: the page posts `groups` whenever they change; Python validates and stores them in `cfg["groups"]`, and they come back as `state.groups`, restored on the first render. A light keeps its group while disconnected; only connected lights are shown (`shownGroups`).
- **First time**: with nothing saved, the connected lights start in one group, and lights connecting within `ROOM_JOIN_MS` join it without being changed. A light added later gets its own group.
- **Sources**: each group is a `.src` on `#roomPad` (pool, orb and count), showing the average of its lit lights (`groupValue`). Each groove takes its light from the source that lights it most (`roomLight`).
- **Dragging** a group sets all its lights (`setLights`, which also moves their card pads). Dropping it within `ROOM_MERGE` px of another joins them, and the dropped lights take the target's setting (`joinGroup`, which reads the target's setting before adding them).
- **Holding** (`ROOM_HOLD`) opens a fan (`fanG`, a `.mem` per light). Dragging a light out makes it its own group.
- **Selection** (`roomSel`): `#roomSettings` shows the group or light. In a group's list of lights, a light's icon turns it on or off and the rest of its row opens its settings; those settings then have no power switch (a light in a group of its own keeps it). Light settings reuse a card's dropdown controls (`lightControlsMarkup`, `wireLightControls`, `updateLightControls`).
- **Aiming** (`roomAiming`): a tap on an empty spot moves the nearest group there (`nearestSrc`). Hovering marks that group (`.next`, a dashed ring), draws a `.tether` to `.aim`, and lights the grooves and sink it would snap to.
- **White/Colour** (`roomView`, `roomMode`): entering the colour view, `colourSplit` moves the colour lights of mixed groups into a group of their own (`from` = their group); leaving it, they rejoin with `joinGroup`. The saved grouping is always the white one (`whiteGrouping`). In the colour view, groups without a colour light are `.away` (hidden); in the white view, groups that can't follow the axis are `.faded`.
- The white axis uses `state.tempRange`, from the warmest to the coolest any connected light reaches. Each connected light's two limits are unnamed presets on it (`ctAxis(range, ends)`, `presetList`'s `marks`, also part of `axisKey`), so a newly learned limit redraws the grid. `setLights` clamps to each light's own range, `roomSnap` stops a group at the furthest its moving lights go, and in `groupValue` a light stopped at its limit doesn't pull the group back from a light that goes further.
- **Off lights stay off**: drags, taps on the pad, arrow keys and `joinGroup` only change `litOrAll(lights)`, so a group that's completely off still turns on when moved, as a card does. Power switches and a group's colour swatches act on every light.

## Visual system

### Brightness drives light output
Each pad publishes its brightness as `--bri` (0–1) on its card, and `.card` derives `--lit` (0.3–1). Everything that shows a light's *output* scales with `--lit`: the icon, the expand toggle and the light pool. *Selection* indicators (presets, swatches, chips, icon choices) use the unscaled `--orb-glow-sm`, so a selection stays visible on a dim light.

### The orb system
One look for everything that can light up (at the end of `panel.css`):
- **Lit**: the item's colour `--c`, plus `--orb-hi` highlight and `--orb-glow` / `--orb-glow-sm`.
- **Unlit**: `--glass` (frosted, tinted with `--c`) and `--glass-edge`, with `--glass-ink` glyphs and `--glass-text` labels.

Every unselected control uses the unlit look. Outside a card, and for `.btn.ghost`, `--c` is neutral grey. These helpers are declared only on the controls that use them, in one `:where(.bulb, .chev, …)` rule: a new control that uses them must be added there. (They used to be on `*`, which made every element recompute them whenever a card's `--c` changed during a drag.)

Cards set `--c` and `--ink` (readable text on a lit item, from `inkFor`). Light colours come from `kelvinRgb` and `xyRgb`.

### Icons
`LIGHT_ICONS` holds 24 px stroke drawings; `iconSvg(name, lit)` returns one (the bulb has a filled lit variant). The bulb is also the menu bar and app icon (`hue.bulb_svg`).

## Performance rules

- Use the global `setVar(el, name, val)` for properties set on every pointer move, especially card-level ones (`--c`, `--bri`) that restyle the whole card. It only writes changed values.
- Don't read layout in code that runs per pointer move.
- Don't draw what isn't shown. A drag on either layout changes the lights the other layout shows, but only the layout on screen is drawn (`drawn('#page1')` / `drawn('#page2')`): while hidden, `updateRoom()` only keeps the groups up to date (`syncGroups`), and `updateCard()` returns (the card catches up from the state when drawn). A swipe shows both layouts, so its first event draws both (`peeking`); switching draws the new one. Measured per pointer move in a visible window: a card drag 6.0 → 3.1 ms, a drag on the shared pad 12.4 → 2.2 ms (script 0.50 → 0.11, style and layout 11.9 → 2.1). The style work dominated: restyling a hidden card's controls whenever its colour changed.
- Measure before changing. Time functions with `performance.now()` wrappers and force style with `document.body.offsetHeight` in a visible window; the page's security policy blocks `callAsyncJavaScript` (it counts as `eval`), so use `evaluateJavaScript`.
- Measured on a drag: about 3.4 ms of script plus style/layout per pointer move. Measure with a WKWebView in a visible `NSWindow` under `AppHelper.runEventLoop()`; requestAnimationFrame doesn't run offscreen, while the screen is locked, or in a script that only spins the run loop.

## Accessibility and motion

Esc posts `close`. A `prefers-reduced-motion` rule disables animations. Every clickable control has hover and press states.

## Security

The page has a content security policy that blocks all network access. The app never loads the three files as files: `panel_html()` writes `panel.css` and `panel.js` into the page, then replaces `script-src 'unsafe-inline'` with the hash of that one script, so injected markup could never run a script, and the page can't read anything from the folder. It raises instead of loading if the policy, the `<link>`/`<script src>` tags or the code look unexpected (for example `</script` inside `panel.js`, which would end the inlined script early). `NavGuard` cancels any navigation away from `panel.html`. Light names come from nearby devices, so the page escapes them, and Python cleans them (`hue.clean_name`).
