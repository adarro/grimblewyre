# ADR-07: Library Contract

## Goal
Define the contract between the Python library and its consumers (the Home Assistant integration and potentially other users). The library has no Home Assistant dependencies and is designed to be framework-agnostic.

## Library Boundary
The library is the "Grimblewyre Fire TV client" - a standalone async Python package with no Home Assistant dependencies. Its source is maintained in the [grimblewyre-firetv repository](https://github.com/truthencode/grimblewyre-firetv), and the parent project includes that repository as a submodule.

### What the Library Owns
- Protocol details and Fire TV communication
- Typed models (device, command, credential, error)
- Async HTTP session management (compatible with aiohttp)
- Bounded timeouts and cancellation-safe operations
- Typed exceptions for all error conditions
- DIAL wake logic and discovery helpers
- Command ordering and hold/release behavior

### What the Library Does NOT Own
- Home Assistant configuration, entities, or credential storage
- Config flows, pairing steps, or token persistence within HA
- Standalone web server or browser UI
- Custom cards, dashboards, or frontend components
- Home Assistant specific patterns (entity platform, etc.)

## Interface Contract

### Constructor
```python
FireTV(cfg: Dict[str, Any]) -> None
```
- `cfg` contains: `ip`, `port`, `token`, `firetv_port`, `dial_port`
- No aiohttp session created by the library; session is injected via methods
- All configuration is read from `cfg`; none is fetched internally

## Exception Hierarchy
```
TVError (base, status: Optional[int] = None, detail: Optional[str] = None)
  ├── ConnectionError (network failure, timeout; status is None)
  ├── AuthenticationError (401/403; detail indicates revoked/invalid token)
  ├── ValidationError (400; detail describes unknown key/bad parameter)
  ├── DeviceError (5xx from device; status and detail from HTTP response)
  └── NotFoundError (404; detail describes missing endpoint)
```
- All exceptions are raised from library methods
- Tokens and PINs are redacted from `detail` and log messages
- Integration maps these to HA error domains (reauth, abort, etc.)

## Timeout Policy
- Default HTTP request timeout: 5 seconds (aiohttp `ClientTimeout(total=5)`)
- Wake (DIAL) timeout: 5 seconds
- App launch timeout: 10 seconds
- Text input timeout: configurable, defaults to 10 seconds
- Timeouts use `asyncio.wait_for` for cancellation safety
- `CancelledError` propagates naturally; no silent suppression

## Configuration Contract
```python
cfg = {
    "ip": "192.168.1.50",       # Required: Fire TV hostname or IP
    "port": 8080,               # Optional: HTTPS remote API port (default: 8080)
    "firetv_port": 8080,        # Optional: Alias for port (default: 8080)
    "dial_port": 8009,          # Optional: DIAL wake port (default: 8009)
    "token": "paired_token",    # Optional: Paired client token (empty if not paired)
    "ssl_context": ssl_context, # Optional: SSL context for HTTPS verification
}
```
- `ssl_context` defaults to `ssl.create_default_context()` if not provided
- Consumer may configure self-signed cert trust with documented warnings
- Library never disables TLS verification globally

## Publishing Contract
- Distribution name: `grimblewyre-firetv` (from the current `pyproject.toml`)
- Current version: `0.1.0.dev1`; no PyPI release has been made yet
- Library is licensed under MIT (see the repository's `LICENSE`)
- Before integration use, publish a release and pin that exact version in the integration's `manifest.json` under `dependencies`
- Library follows [SemVer](https://semver.org/); breaking changes increment minor version
- CI passes without hardware (automated tests mock the API)
- Release documentation and changelog maintained

## Integration Contract (How HA Uses the Library)

### Config Entry Data
```yaml
domain:
  host: 192.168.1.50
  token: "paired_token_from_pairing_flow"
  name: "Living Room TV"
```

### Config Entry Options
```yaml
domain:
  options:
    app_aliases:              # User-defined app shortcutes
    expose_volume_steps:     # Behavioral toggles
```

### Error Mapping (Library → HA User)
| Library Exception | HA Error Domain | User Message |
|---|---|---|
| `AuthenticationError` | `reauth` | "PIN expired. Please re-pair." |
| `ConnectionError` | `abort` | "Cannot reach Fire TV. Check network." |
| `ValidationError` | `abort` | "Invalid command for this device." |
| `DeviceError` | `abort` | "Fire TV returned an error. Try again." |

### Token Persistence
- Token stored in config entry data (survives HA restarts)
- PIN never stored (only displayed on TV, verified by user)
- On token change (re-pairing): new config entry created or reauth triggered

### Command Ordering (Serialization)
- Per-device command serialization: concurrent commands from same device are serialized
- Hold/release behavior: `key("down")` → wait → `key("up")`; cancellation interrupts hold
- Multiple devices: independent; no cross-device ordering guarantees