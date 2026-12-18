# ADR-05: Protocol and Code Provenance

## Goal
Record the origin of the Fire TV remote protocol, prior art, and licensing information for transparency and attribution.

## Protocol Origin
The local HTTPS remote API protocol is community-documented through reverse-engineering efforts. Key prior art includes:

### 1. SLC-Josh/FireTVRest
- GitHub repository: https://github.com/SLC-Josh/FireTVRest
- Documents the Fire TV local REST API endpoints
- Provides reference implementations in multiple languages
- API structure forms the basis for the `/v1/FireTV` endpoint usage

### 2. hms-homelab/hms-firetv
- GitHub repository: https://github.com/hms-homelab/hms-firetv
- Home Assistant integration for Fire TV control
- Additional protocol details and command mappings
- Confirms `X-Api-Key: 0987654321` and `User-Agent: okhttp/4.10.0` headers

### 3. mase1981/uc-intg-firetv
- GitHub repository: https://github.com/mase1981/uc-intg-firetv
- Integration code and protocol analysis
- PIN display and verification flow
- Media control endpoints

### 4. Home Assistant Community Thread
- Thread: "REST commands for Fire TV" (community.home-assistant.io/t/901314)
- User-shared configurations and command examples
- Real-world usage patterns and troubleshooting
- Volume/mute behavior notes (HDMI-CEC/IR dependency)

## POC Reference
The `firetv-remote` repository (forked from ejq17, originally by adarro) provides the proof-of-concept bridge.py and web interface. Key details:

- **Original author**: ejq17
- **Forked by**: adarro (project GrimbleWyre)
- **License**: MIT
- **Purpose**: Standalone browser relay between web remote page and Fire TV local API
- **Contents**: bridge.py, web page (index.html), mock Fire TV (dev/mock_firetv.py)
- **Status**: Preserved as reference; not the basis for the new library (see ADR-00)

## API Key and Headers
The following community-documented settings are used:

| Setting | Value | Source |
|---|---|---|
| `X-Api-Key` | `0987654321` | Community-documented, used by official Fire TV phone app |
| `User-Agent` | `okhttp/4.10.0` | Android OKHTTP client; mimics mobile app behavior |
| `Content-Type` | `application/json; charset=utf-8` | Standard JSON API |
| `X-Client-Token` | Paired device token | Obtained after PIN verification; persists across sessions |

## PIN Workflow Provenance
The PIN-based pairing flow (display PIN on TV, verify in UI) is documented across the three prior art sources above and confirmed by Home Assistant community testing. The workflow:

1. TV displays 4-digit PIN
2. User enters PIN in pairing flow
3. TV responds with token string
4. Token is persisted (not the PIN)
5. Subsequent commands use token for authentication

## Licensing
- **GrimbleWyre parent repository**: Apache License 2.0 (see the parent repository's LICENSE)
- **firetv-remote POC**: MIT license (see firetv-remote/LICENSE)
- **Prior art**: Each repository retains its own license; GPL/Apache/etc. as specified
- **New library**: MIT license (see [grimblewyre-firetv/LICENSE](https://github.com/truthencode/grimblewyre-firetv/blob/main/LICENSE))

## Known Protocol Instability
- Protocol is community-documented and may change with firmware updates
- API primarily sends commands; does not provide reliable state feedback
- Volume/mute may depend on HDMI-CEC, IR, TV, or AVR configuration
- Sleep/offline behavior and DIAL wake vary by device and network
- A VPN or client isolation on the Fire TV network may prevent local access

## Attribution
This project builds on the reverse-engineering work of SLC-Josh, hms-homelab, and mase1981, as well as the Home Assistant community. The PIN flow and API structure are adapted from the official Fire TV phone app behavior as documented in these sources.

## Exit Criterion for Phase 0
Protocol provenance is recorded in ADR-05. The MIT-licensed POC (firetv-remote) and all prior art are acknowledged. The new library does not simply wrap the POC but reimplements the protocol asynchronously with proper typing and HA compatibility.