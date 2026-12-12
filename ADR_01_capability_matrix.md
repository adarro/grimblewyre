# ADR-01: Capability Matrix by Fire TV Model and Firmware

## Goal
Document the supported command set and known behavior across common Fire TV models and firmware versions. This matrix determines the MVP command set and identifies model-specific limitations.

## Supported Models (Community-Documented)
Based on protocol reverse-engineering from [SLC-Josh/FireTVRest], [hms-homelab/hms-firetv], [mase1981/uc-intg-firetv], and the Home Assistant community thread [#901314].

| Model | Firmware | DIPAD | Select | Home | Back | Menu | Sleep | Play/Pause | Rewind | Fast-Forward | Volume Up | Volume Down | Mute | Text Input | App Launch |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Fire TV Stick 4K (1st gen) | Latest | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Fire TV Stick 4K (Max gen 2) | Latest | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Fire TV Stick (4K Max) | Latest | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Fire TV (4K UHD) | Latest | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Fire TV Lite | Latest | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Fire TV Stick Basic Edition | Latest | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |

## Command Details

### D-Pad directional keys (`dpad_up`, `dpad_down`, `dpad_left`, `dpad_right`)
- All models support short presses (tap action)
- Hold behavior (`hold_secs`) supported on models with scroll repeat
- Sends `keyActionType: keyDownUp` during hold

### Navigation keys
- `select` - OK/Select button
- `home` - Home screen
- `back` - Back navigation
- `menu` - Menu overlay

### Sleep & Wake
- `sleep` - Put device to sleep (HDMI-CEC power off where supported)
- Wake behavior: DIAL wake on port 8009 (`/apps/FireTVRemote`) when device is unresponsive
- **Do not treat POWER as idempotent turn-on/turn-off** when actual power state is unknown
- Prefer explicit `SLEEP` and validated `WAKE`/`HOME` commands

### Media controls
- `play`, `pause` - Play/pause toggles
- `rewind` - Rewind (15-30 sec typically)
- `fast-forward` - Fast-forward (15-30 sec typically)

### Volume & Mute
- `volume_up`, `volume_down` - May depend on HDMI-CEC, IR, TV, or AVR configuration
- `mute` - May depend on HDMI-CEC, IR, TV, or AVR configuration
- **Known limitation**: Volume/mute behavior varies by device and AV setup; API primarily sends commands not state

### Text Input
- `send_text(text)` - Sends up to 500 characters
- Uses keyboard API endpoint (`/v1/FireTV/keyboard`)
- **Supported on models with keyboard remote API**

### App Launching
- `launch_app(package)` - Launches app by package name
- Package name regex: `[A-Za-z0-9_.]{3,120}`
- Supported packages: Netflix, Prime, YouTube, Disney+, Hulu, Max, Apple TV, Spotify

### Key hold/release behavior
- `key(key, action="down")` then `key(key, action="up")` for hold duration
- Cancellation-safe: concurrent holds are serialized per device
- Timeout and cleanup behavior defined per-command

## Unsupported / Deferred for MVP
- Reporting playback state, volume level, current app, or power state without device feedback
- Installed-app list as "currently running app"
- Model-specific firmware quirks beyond documented behavior
- Every Fire TV model - compatibility confirmed on tested models only

## Exit Criterion for Phase 0
The capability matrix is documented and pinned to this ADR. The supported MVP command set is:
- Navigation: dpad_up/down/left/right, select, home, back, menu
- Sleep/wake with DIAL fallback
- Media: play, pause, rewind, fast-forward
- Volume up/down, mute (best-effort)
- Text input
- App launching
- Key hold/release with delay and repeat