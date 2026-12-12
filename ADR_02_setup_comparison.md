# ADR-02: Setup Requirements Comparison - ADB vs Android TV Remote vs Grimblewyre

## Goal
Compare the requirements and trade-offs of three Fire TV control approaches to justify why Grimblewyre's IP-based approach is preferable for the MVP.

## Approach 1: ADB (Android Debug Bridge)

### Requirements
- **Developer mode** must be enabled on the Fire TV
- **USB debugging** or network ADB debugging activated
- **ADB client** installed on controlling device
- **Physical connection** (USB) or **same Wi-Fi network** with ADB debugging
- **ADB pairing** may require initial USB connection or acceptance prompt on TV

### Limitations for Home Assistant
- Requires developer mode - not available on all firmwares/regions
- Requires Bluetooth or USB hardware on the controlling device (not suitable for phones/laptops without adapter)
- Not suitable for "just-works" home automation; requires technical setup
- ADB over network may be blocked by firewall or client isolation

### Pros
- Well-documented protocol
- Rich state feedback (app, playback, volume)
- Mature tooling (`adb shell`, `input keyevent`, etc.)

### Cons
- **Explicit non-goal for MVP**: Requires ADB, developer mode, Bluetooth hardware

---

## Approach 2: Android TV Remote (Home Assistant built-in)

### Requirements
- Home Assistant `androidtv` integration
- Fire TV must be on same network
- May require developer mode depending on API version
- Limited to `send_command` actions

### Limitations for Home Assistant
- Virtual integration supported by androidtv domain (as noted in hass_core)
- Does not provide the full local HTTPS remote API access
- State reporting limited without actual device feedback
- Cannot access the community-documented PIN-based pairing API

### Pros
- Built into Home Assistant
- No extra installation required
- Works with certified Android TV devices

### Cons
- **Different API surface** - not the community-documented HTTPS remote API
- Limited to basic remote commands
- No PIN-based pairing flow documented
- May not access all Fire TV models

---

## Approach 3: Grimblewyre (IP-based HTTPS Remote API)

### Requirements
- **Fire TV and controlling device on same local network**
- **No developer mode** required
- **No Bluetooth hardware** required
- **No ADB** required
- **No Home Assistant App** required
- Manual hostname or IP address configuration
- **PIN-based pairing**: 
  1. TV displays 4-digit PIN
  2. User enters PIN in Home Assistant config flow
  3. Token is persisted (not the PIN)
- **Persistent token storage** across HA restarts
- **Multiple independently configured** Fire TV devices
- **DIAL wake** on port 8009 when remote service is unavailable

### Protocol Details (community-documented)
- HTTPS on port 8080 with `X-Api-Key: 0987654321` and `X-Client-Token` auth
- DIAL (Discovery and Launch) on port 8009 for wake
- Self-signed certificates require scoped TLS policy
- API endpoints: `/v1/FireTV`, `/v1/media`, `/v1/FireTV/app/`, `/v1/FireTV/keyboard`, `/v1/FireTV/pin/display`, `/v1/FireTV/pin/verify`

### Advantages
- **No developer mode** - works on standard factory firmware
- **No Bluetooth hardware** - works from any device on the network
- **No ADB** - no debugging setup required
- **Native Home Assistant integration** via config flow
- **PIN never stored** - only the derived token is persisted
- **Multiple devices** - each configured independently
- **DIAL wake** - can wake sleeping Fire TV remote service
- **Standard Home Assistant actions** - send_command, send_text, launch_app

### Trade-offs
- Relies on community-documented protocol that may change with firmware
- State reporting (volume, app, power) is not reliably available
- Requires manual IP configuration (no automatic subnet sweep during normal operation)
- Self-signed TLS may need certificate trust configuration

## Decision
Grimblewyre's IP-based approach is selected for the MVP because it satisfies the explicit non-goals (no ADB, developer mode, Bluetooth, or App required) while providing reliable remote control through the community-documented local HTTPS API. The trade-off of limited state feedback is acceptable for MVP command-oriented control.

## Exit Criterion for Phase 0
The comparison is documented and the Grimblewyre approach is justified against the alternatives.