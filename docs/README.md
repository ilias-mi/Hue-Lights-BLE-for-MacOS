# Hue Lights documentation

## Using the app
- [User guide](user-guide.md): installing, adding and pairing lights, the light pad, both layouts, keyboard, energy use, the settings file
- [Troubleshooting](troubleshooting.md): light statuses, common problems, logs

## Developing
- [Architecture](architecture.md): threads, main classes, the page protocol, life cycle, configuration
- [Bluetooth and HueBLE](bluetooth.md): macOS addresses, pairing, value ranges, learned white ranges, effects, failures
- [The panel UI](panel.md): how `panel.html`, `panel.css` and `panel.js` work: the light pad, colour mode, the two layouts, the visual system, performance rules
- [Development](development.md): setup, running, tests, verifying changes, debugging, pitfalls
- [Security](security.md): what comes from outside, how it's checked, remaining risks
- [Code review, October 2026](review-2026-10.md): architecture and security changes, and how they were tested

## Releasing
- [Releasing to the Mac App Store](releasing.md): the self-contained sandboxed build, signing, uploading, and what to check before submitting
