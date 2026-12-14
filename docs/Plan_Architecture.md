# Fire TV Remote Integration for Home Assistant

This document describes the plan for implementing a Fire TV remote control integration in Home Assistant using the local Fire TV HTTPS remote API (community documented), without requiring ADB, Bluetooth hardware, developer mode, or the Home Assistant App.

## Current status (2026-12-13)

- **Architecture:** The integration-first direction and supporting design decisions are documented in ADR-00 through ADR-07. These are design records, not evidence of real-device validation.
- **Python client:** The early asynchronous client package is maintained in the public [grimblewyre-firetv repository](https://github.com/adarro/grimblewyre-firetv) and checked out here as the `firetv_client/` submodule at version `0.1.0.dev1`. Package modules use the `src/firetv_client/` layout. Its wheel and sdist build, and its initial pytest suite passes. It is not yet published to PyPI or a complete implementation of the contract below.
- **Home Assistant integration:** Not implemented. No Grimblewyre integration files are present in the `hass_core` checkout.
- **Home Assistant App:** The `ubiquitous-octo-invention` repository currently contains a generic example-app blueprint, not a Grimblewyre app.
- **Dashboard card:** Not started.

## Goal

Provide reliable Fire TV remote control from Home Assistant automations, scripts, and dashboards through a local asynchronous Python library and a UI-configured integration.

### MVP capabilities

These are planned capabilities, not currently delivered end-to-end:

- Manual configuration by hostname or IP address.
- PIN-based pairing and persistent token storage.
- Multiple independently configured Fire TV devices.
- DIAL wake through port 8009 when the remote service is unavailable.
- Navigation, selection, Home, Back, Menu, Sleep, media controls, and supported volume/mute commands.
- Short key presses and key down/up for hold behavior.
- Text input and app launching.
- Useful errors for offline devices, invalid pairing, revoked tokens, and failed commands.
- Automation support through standard Home Assistant actions.

### Explicit non-goals for the MVP

- Requiring ADB, developer mode, Bluetooth hardware, or the Home Assistant App.
- Reporting playback, volume, current app, or power state without actual device feedback.
- Treating an installed-app list as the currently running app.
- Supporting every Fire TV model before compatibility has been tested.
- Building the custom card or standalone App before the integration API stabilizes.
- Automatically scanning entire subnets during normal Home Assistant operation.

### Known limitations

- The protocol is community-documented and may change with firmware.
- The API primarily accepts commands rather than providing reliable state feedback.
- Volume and mute may depend on HDMI-CEC, IR, TV, or AVR configuration.
- Sleep/offline behavior and DIAL wake vary by device and network.
- A VPN or client isolation on the Fire TV network may prevent local access.
- Self-signed device certificates require a deliberate TLS policy; never disable TLS verification globally.

## Architecture

```text
Home Assistant automation or dashboard (planned)
              |
              v
Grimblewyre integration (not implemented)
- Config entries and pairing
- Token persistence
- Remote entity and actions
- Recovery and diagnostics
              |
              v
Python client package (standalone repository; early implementation, not on PyPI)
- Async Fire TV client and basic command methods
- Typed commands and models (planned)
- DIAL wake; discovery (planned)
- Timeouts and protocol errors (incomplete)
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

The current client package does not yet implement PIN pairing, injectable HTTP-session ownership, typed command/model objects, discovery, or the complete error/retry contract. It currently creates an `aiohttp.ClientSession` per request; this must be resolved before integration use.

### Component boundaries

The following describes the target boundaries; it is not a checklist of completed work.

**Python library**

- LIB.1 [ ] Owns protocol details and Fire TV communication.
- LIB.2 [ ] Has no Home Assistant imports.
- LIB.3 [ ] Accepts an injected asynchronous HTTP session.
- LIB.4 [ ] Does not own Home Assistant configuration, entities, or credential storage.
- LIB.5 [ ] Does not contain the standalone web server or browser UI.
- LIB.6 [ ] Uses bounded timeouts, cancellation-safe async operations, and typed exceptions.

**Integration**

- INT.1 [ ] Owns config flows, pairing steps, config entries, token persistence, devices, entities, and actions.
- INT.2 [ ] Maps library exceptions to Home Assistant setup, reauthentication, and action errors.
- INT.3 [ ] Pins an exact released library version in manifest.json.
- INT.4 [ ] Serializes commands per device where necessary to preserve ordering.

**Dashboard card**

- CARD.1 [ ] Stores only frontend configuration such as entity, layout, and app shortcuts.
- CARD.2 [ ] Never contains the Fire TV host, pairing token, or PIN.
- CARD.3 [ ] Calls Home Assistant actions rather than contacting the Fire TV directly.

**Optional App**

- APP.1 [ ] Hosts the standalone browser remote for users who want it.
- APP.2 [ ] Stores its own standalone configuration under /data.
- APP.3 [ ] Has separate ingress, authentication, CORS, and network-security requirements.
- APP.4 [ ] Does not duplicate integration configuration unless an explicit synchronization feature is designed later.

## Home Assistant object model

### MVP: one remote entity per Fire TV

Use a RemoteEntity for navigation and command-oriented control.

Support through remote.send_command:

- HA.1 [ ] Directional keys, Select, Home, Back, and Menu.
- HA.2 [ ] Sleep and validated wake behavior.
- HA.3 [ ] Play, pause, fast-forward, and rewind.
- HA.4 [ ] Volume up/down and mute where supported.
- HA.5 [ ] num_repeats, delay_secs, and hold_secs.
- HA.6 [ ] Clear validation errors for unsupported command names or invalid hold behavior.

Do not create a separate button entity for every remote key.

Use documented integration actions such as send_text and launch_app if typed action fields are preferable to command prefixes.

### Power behavior

Do not treat POWER as an idempotent turn-on or turn-off operation when the actual power state is unknown.

- PWR.1 [ ] Prefer explicit SLEEP and validated WAKE/HOME commands.
- PWR.2 [ ] Only implement turn_on and turn_off after their semantics are defined.
- PWR.3 [ ] Leave power state unknown rather than changing it optimistically after sending a command.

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

- 0.1 [x] Record the integration-first decision in ADR-00.
- 0.2 [x] Document the community-reported capability matrix in ADR-01; real-device compatibility remains unverified.
- 0.3 [x] Compare ADB, Android TV Remote, and Grimblewyre setup requirements in ADR-02.
- 0.4 [x] Document the proposed unique-ID strategy in ADR-06; verify identity and pairing/token behavior on devices.
- 0.5 [x] Document supported commands, error taxonomy, retry semantics, and TLS policy in ADR-01, ADR-03, and ADR-04.
- 0.6 [x] Record protocol and code provenance, including prior art, in ADR-05.

**Exit criterion**:
- 0.7 [x] The library contract, proposed unique-ID strategy, and supported MVP command matrix are documented in ADR-01, ADR-06, and ADR-07. Real-device verification remains outstanding.

### Phase 1 — Asynchronous Python library

- 1.1 [x] Add an initial asynchronous client package with basic command, media, app, text-input, and DIAL-wake methods.
- 1.2 [ ] Complete extraction of protocol logic from bridge.py; do not simply wrap the synchronous web server.
- 1.3 [ ] Provide typed client, device, app, command, and credential models.
- 1.4 [ ] Distinguish connection, timeout, pairing, authentication, validation, and command errors.
- 1.5 [ ] Inject an aiohttp session compatible with Home Assistant.
- 1.6 [ ] Replace blocking sleeps and socket operations with asynchronous equivalents.
- 1.7 [ ] Expand the initial pytest coverage into automated pairing and command contract tests using the mock Fire TV.
- 1.8 [ ] Add packaging, linting, type checking, CI, release documentation, and trusted PyPI publishing.
- 1.9 [ ] Publish an initial release and pin that exact version from the integration.

**Exit criterion**:
- 1.10 [ ] Pairing, commands, app listing/launching, text input, timeouts, authentication failures, and wake behavior pass automated tests without real hardware.
#### Comments and Status
The current package is an early development version and does not meet this criterion.

### Phase 2 — Integration MVP

- 2.1 [ ] Create a standalone custom integration repository containing custom_components/.
- 2.2 [ ] Treat the full hass_core checkout as a development/reference environment, not the distributable custom integration repository.
- 2.3 [ ] Implement manual host configuration and the two-step PIN pairing flow.
- 2.4 [ ] Support duplicate prevention, multiple TVs, reauthentication, reconfiguration, setup retry, unload, and token redaction.
- 2.5 [ ] Implement the remote entity and selected text/app actions.
- 2.6 [ ] Add tests for every config-flow success/error/abort path, setup/unload, commands, repeats/holds, offline behavior, and reauthentication.
- 2.7 [ ] Include manifest, strings, icons, action descriptions, diagnostics where useful, and quality_scale.yaml.
- 2.8 [ ] Design for Bronze quality requirements from the beginning; include Silver reliability behavior such as reauthentication and unloading where applicable.

**Exit criterion**: A user can install the integration without the App, pair a Fire TV through the UI, restart Home Assistant without losing pairing, and control it from an automation.

### Phase 3 — Discovery, documentation, and public MVP

- 3.1 [ ] Add SSDP/DIAL discovery using the stable identity established in Phase 0.
- 3.2 [ ] Update an existing entry's host when discovery proves it is the same device.
- 3.3 [ ] Publish installation, pairing, supported-device, action, automation, limitation, troubleshooting, security, and removal documentation.
- 3.4 [ ] Validate installation on Home Assistant OS and container/Core deployments without claiming App-store compatibility where none exists.
- 3.5 [ ] Initially distribute through a custom Marketplace/HACS repository; consider a Core submission only after real-device validation and maintenance review.

### Phase 4 — Optional dashboard card

- 4.1 [ ] Build only after entity/action contracts are stable.
- 4.2 [ ] Provide D-pad, media controls, text entry, app shortcuts, hold behavior, and unavailable/error states.
- 4.3 [ ] Use accessible native controls, keyboard navigation, visible focus, and Home Assistant theme variables.
- 4.4 [ ] Add a visual editor and card-picker registration after the basic card works.
- 4.5 [ ] Test against the integration through Home Assistant, not against a mock hass object alone.

### Phase 5 — Optional standalone App

Reassess whether the existing standalone firetv-remote already satisfies this need. If the App proceeds, define its multi-device model, credential storage, ingress/authentication, update strategy, and supported architectures independently of the integration.
The separate `ubiquitous-octo-invention` repository currently contains a generic example-app blueprint; it is not yet this standalone App.

## Repository and naming decisions

- R.1 [x] Keep the parent repository for architecture, ADRs, roadmaps, and links.
- R.2 [x] Keep firetv-remote as the POC and standalone-browser reference.
- R.3 [x] Keep the client in its own repository rather than turning the zero-dependency POC into a mandatory Home Assistant runtime service. It is checked out here as the [`firetv_client/` submodule](https://github.com/adarro/grimblewyre-firetv); see [the client extraction plan](./Plan_FireTV_Client_Extraction.md).
- R.4 [ ] Create a dedicated integration repository instead of treating the hass_core fork as the integration package.
- R.5 [ ] Defer card and App repositories until their phases begin.
- R.6 [ ] Avoid adding empty submodules; pin active submodules to deliberate commits and document update procedures.
- R.7 [ ] Check PyPI, GitHub, Marketplace, and Home Assistant domain availability before finalizing names.
- R.8 [ ] Avoid using the domain fire_tv: the inspected Core tree already reserves it as a virtual integration supported by androidtv. grimblewyre is a reasonable provisional custom domain, subject to final naming review.
- R.9 [ ] Update the README's "Bluetooth remote bridge" wording to describe IP-based registration and control accurately.

## End-to-end acceptance criteria

The first public MVP is complete when:

- MVP.1 [ ] A supported Fire TV can be paired without ADB, developer mode, Bluetooth hardware, or the App.
- MVP.2 [ ] Two televisions can be configured independently without duplicate entries or shared tokens.
- MVP.3 [ ] Pairing survives Home Assistant and Fire TV restarts.
- MVP.4 [ ] An automation can send navigation and media commands with repeat, delay, and hold behavior.
- MVP.5 [ ] Text input and app launching work on documented supported models.
- MVP.6 [ ] Invalid PINs, revoked tokens, offline devices, and changed addresses produce understandable recovery paths.
- MVP.7 [ ] No token or PIN appears in logs, diagnostics, card configuration, or examples.
- MVP.8 [ ] Automated CI passes without hardware, and a documented real-device compatibility matrix records the tested models and firmware.

Also update the existing contributor links to their current developers.home-assistant.io destinations, particularly the Python library, config flow, App, and custom card guidance.


- [ ] Initially distribute through a custom Marketplace/HACS repository; consider a Core submission only after real-device validation and maintenance review.