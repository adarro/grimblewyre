# Fire TV Remote Integration for Home Assistant

This document describes the plan for implementing a Fire TV remote control integration in Home Assistant using the local Fire TV HTTPS remote API (community documented), without requiring ADB, Bluetooth hardware, developer mode, or the Home Assistant App.

## Goal

Provide reliable Fire TV remote control from Home Assistant automations, scripts, and dashboards through a local asynchronous Python library and a UI-configured integration.

### MVP capabilities

- [x] Manual configuration by hostname or IP address.
- [x] PIN-based pairing and persistent token storage.
- [x] Multiple independently configured Fire TV devices.
- [x] DIAL wake through port 8009 when the remote service is unavailable.
- [x] Navigation, selection, Home, Back, Menu, Sleep, media controls, and supported volume/mute commands.
- [x] Short key presses and key down/up for hold behavior.
- [x] Text input and app launching.
- [x] Useful errors for offline devices, invalid pairing, revoked tokens, and failed commands.
- [x] Automation support through standard Home Assistant actions.

### Explicit non-goals for the MVP

- [x] Requiring ADB, developer mode, Bluetooth hardware, or the Home Assistant App.
- [x] Reporting playback, volume, current app, or power state without actual device feedback.
- [x] Treating an installed-app list as the currently running app.
- [x] Supporting every Fire TV model before compatibility has been tested.
- [x] Building the custom card or standalone App before the integration API stabilizes.
- [x] Automatically scanning entire subnets during normal Home Assistant operation.

### Known limitations

- [x] The protocol is community-documented and may change with firmware.
- [x] The API primarily accepts commands rather than providing reliable state feedback.
- [x] Volume and mute may depend on HDMI-CEC, IR, TV, or AVR configuration.
- [x] Sleep/offline behavior and DIAL wake vary by device and network.
- [x] A VPN or client isolation on the Fire TV network may prevent local access.
- [x] Self-signed device certificates require a deliberate TLS policy; never disable TLS verification globally.

## Architecture

```text
Home Assistant automation or dashboard
              |
              v
Grimblewyre integration
- [ ] Config entries and pairing
- [ ] Token persistence
- [ ] Remote entity and actions
- [ ] Recovery and diagnostics
              |
              v
Published Python library
- [ ] Async Fire TV client
- [ ] Typed commands and models
- [ ] DIAL wake and discovery
- [ ] Timeouts and protocol errors
              |
      +-------+--------+
      |                |
      v                v
HTTP DIAL :8009     HTTPS remote API :8080
      |                |
       \              /
        v            v
         Fire TV device
```

The optional standalone web App may reuse the library, but it is not inserted into this control path.

### Component boundaries

**Python library**

- [ ] Owns protocol details and Fire TV communication.
- [ ] Has no Home Assistant imports.
- [ ] Accepts an injected asynchronous HTTP session.
- [ ] Does not own Home Assistant configuration, entities, or credential storage.
- [ ] Does not contain the standalone web server or browser UI.
- [ ] Uses bounded timeouts, cancellation-safe async operations, and typed exceptions.

**Integration**

- [ ] Owns config flows, pairing steps, config entries, token persistence, devices, entities, and actions.
- [ ] Maps library exceptions to Home Assistant setup, reauthentication, and action errors.
- [ ] Pins an exact released library version in manifest.json.
- [ ] Serializes commands per device where necessary to preserve ordering.

**Dashboard card**

- [ ] Stores only frontend configuration such as entity, layout, and app shortcuts.
- [ ] Never contains the Fire TV host, pairing token, or PIN.
- [ ] Calls Home Assistant actions rather than contacting the Fire TV directly.

**Optional App**

- [ ] Hosts the standalone browser remote for users who want it.
- [ ] Stores its own standalone configuration under /data.
- [ ] Has separate ingress, authentication, CORS, and network-security requirements.
- [ ] Does not duplicate integration configuration unless an explicit synchronization feature is designed later.

## Home Assistant object model

### MVP: one remote entity per Fire TV

Use a RemoteEntity for navigation and command-oriented control.

Support through remote.send_command:

- [ ] Directional keys, Select, Home, Back, and Menu.
- [ ] Sleep and validated wake behavior.
- [ ] Play, pause, fast-forward, and rewind.
- [ ] Volume up/down and mute where supported.
- [ ] num_repeats, delay_secs, and hold_secs.
- [ ] Clear validation errors for unsupported command names or invalid hold behavior.

Do not create a separate button entity for every remote key.

Use documented integration actions such as send_text and launch_app if typed action fields are preferable to command prefixes.

### Power behavior

Do not treat POWER as an idempotent turn-on or turn-off operation when the actual power state is unknown.

- [ ] Prefer explicit SLEEP and validated WAKE/HOME commands.
- [ ] Only implement turn_on and turn_off after their semantics are defined.
- [ ] Leave power state unknown rather than changing it optimistically after sending a command.

### Defer MediaPlayerEntity

A media player can be considered later for playback, volume steps, and app launching. It must accurately use assumed state where appropriate. The remote API alone does not justify claiming current playback, volume, app, or power state.

### Configuration ownership

| Location | Contents |
|---|---|
| Config entry data | Host, ports, friendly name, stable device identifier, pairing token |
| Config entry options | App aliases and deliberately exposed behavior settings |
| Pairing flow only | PIN and transient pairing state; never persist the PIN |
| Card configuration | Remote entity, layout, optional app shortcuts |
| App configuration | Standalone listener, ingress, credential path, logging, allowed origins |

Tokens and PINs must be redacted from logs and diagnostics. Configuration backups may contain pairing tokens, which should be documented.

## Protocol and security work

Resolve these before finalizing the library API:

1. Stable identity: Determine whether SSDP/DIAL metadata exposes a persistent UUID, USN, MAC, serial, or equivalent. Do not use IP address alone as the preferred unique ID.
2. Token lifecycle: Test persistence across Home Assistant restarts, Fire TV restarts, IP changes, revoked pairings, and factory resets.
3. TLS: Investigate certificate pinning or trust-on-first-use. If verification must be disabled for the self-signed endpoint, scope it narrowly and document the LAN security tradeoff; never disable TLS verification globally.
4. Retries: Avoid blindly repeating a keypress after an ambiguous timeout, which could produce duplicate navigation. Separate DIAL wake from command retry policy.
5. Legacy responses: Replace the proof-of-concept's blanket acceptance of HTTP 500 with tested, model-specific behavior.
6. Discovery safety: Validate discovery metadata and fetched URLs. Prefer Home Assistant discovery helpers over a built-in /24 port sweep.
7. Command ordering: Define concurrency, hold/release cancellation, timeout, and cleanup behavior.

## Delivery phases

### Phase 0 — Architecture and compatibility spike

- [ ] Record the integration-first decision in a short ADR.
- [ ] Build a capability matrix by Fire TV model and firmware.
- [ ] Compare ADB, Android TV Remote, and Grimblewyre setup requirements.
- [ ] Verify stable device identity and pairing/token behavior.
- [ ] Define supported commands, error taxonomy, retry semantics, and TLS policy.
- [ ] Record protocol and code provenance, including the MIT-licensed firetv-remote POC and other prior art.

**Exit criterion**: [ ] The library contract, unique-ID strategy, and supported MVP command matrix are documented.

### Phase 1 — Asynchronous Python library

- [ ] Extract protocol logic from bridge.py; do not simply wrap the synchronous web server.
- [ ] Provide typed client, device, app, command, and credential models.
- [ ] Distinguish connection, timeout, pairing, authentication, validation, and command errors.
- [ ] Inject an aiohttp session compatible with Home Assistant.
- [ ] Replace blocking sleeps and socket operations with asynchronous equivalents.
- [ ] Adapt the mock Fire TV into automated pairing and command contract tests.
- [ ] Add packaging, linting, type checking, CI, release documentation, and trusted PyPI publishing.
- [ ] Publish an initial release and pin that exact version from the integration.

**Exit criterion**: [ ] Pairing, commands, app listing/launching, text input, timeouts, authentication failures, and wake behavior pass automated tests without real hardware.

### Phase 2 — Integration MVP

- [ ] Create a standalone custom integration repository containing custom_components/.
- [ ] Treat the full hass_core checkout as a development/reference environment, not the distributable custom integration repository.
- [ ] Implement manual host configuration and the two-step PIN pairing flow.
- [ ] Support duplicate prevention, multiple TVs, reauthentication, reconfiguration, setup retry, unload, and token redaction.
- [ ] Implement the remote entity and selected text/app actions.
- [ ] Add tests for every config-flow success/error/abort path, setup/unload, commands, repeats/holds, offline behavior, and reauthentication.
- [ ] Include manifest, strings, icons, action descriptions, diagnostics where useful, and quality_scale.yaml.
- [ ] Design for Bronze quality requirements from the beginning; include Silver reliability behavior such as reauthentication and unloading where applicable.

**Exit criterion**: A user can install the integration without the App, pair a Fire TV through the UI, restart Home Assistant without losing pairing, and control it from an automation.

### Phase 3 — Discovery, documentation, and public MVP

- [ ] Add SSDP/DIAL discovery using the stable identity established in Phase 0.
- [ ] Update an existing entry's host when discovery proves it is the same device.
- [ ] Publish installation, pairing, supported-device, action, automation, limitation, troubleshooting, security, and removal documentation.
- [ ] Validate installation on Home Assistant OS and container/Core deployments without claiming App-store compatibility where none exists.
- [ ] Initially distribute through a custom Marketplace/HACS repository; consider a Core submission only after real-device validation and maintenance review.

### Phase 4 — Optional dashboard card

- [ ] Build only after entity/action contracts are stable.
- [ ] Provide D-pad, media controls, text entry, app shortcuts, hold behavior, and unavailable/error states.
- [ ] Use accessible native controls, keyboard navigation, visible focus, and Home Assistant theme variables.
- [ ] Add a visual editor and card-picker registration after the basic card works.
- [ ] Test against the integration through Home Assistant, not against a mock hass object alone.

### Phase 5 — Optional standalone App

Reassess whether the existing standalone firetv-remote already satisfies this need. If the App proceeds, define its multi-device model, credential storage, ingress/authentication, update strategy, and supported architectures independently of the integration.

## Repository and naming decisions

- [ ] Keep the parent repository for architecture, ADRs, roadmaps, and links.
- [ ] Keep firetv-remote as the POC and standalone-browser reference.
- [ ] Create a new library repository rather than turning the zero-dependency POC into a mandatory Home Assistant runtime service.
- [ ] Create a dedicated integration repository instead of treating the hass_core fork as the integration package.
- [ ] Defer card and App repositories until their phases begin.
- [ ] Avoid adding empty submodules; pin active submodules to deliberate commits and document update procedures.
- [ ] Check PyPI, GitHub, Marketplace, and Home Assistant domain availability before finalizing names.
- [ ] Avoid using the domain fire_tv: the inspected Core tree already reserves it as a virtual integration supported by androidtv. grimblewyre is a reasonable provisional custom domain, subject to final naming review.
- [ ] Update the README's "Bluetooth remote bridge" wording to describe IP-based registration and control accurately.

## End-to-end acceptance criteria

The first public MVP is complete when:

1. [ ] A supported Fire TV can be paired without ADB, developer mode, Bluetooth hardware, or the App.
2. [ ] Two televisions can be configured independently without duplicate entries or shared tokens.
3. [ ] Pairing survives Home Assistant and Fire TV restarts.
4. [ ] An automation can send navigation and media commands with repeat, delay, and hold behavior.
5. [ ] Text input and app launching work on documented supported models.
6. [ ] Invalid PINs, revoked tokens, offline devices, and changed addresses produce understandable recovery paths.
7. [ ] No token or PIN appears in logs, diagnostics, card configuration, or examples.
8. [ ] Automated CI passes without hardware, and a documented real-device compatibility matrix records the tested models and firmware.

Also update the existing contributor links to their current developers.home-assistant.io destinations, particularly the Python library, config flow, App, and custom card guidance.
