# ADR-06: Unique-ID Strategy

## Goal
Define the unique identifier strategy for Fire TV devices in the Home Assistant integration, ensuring stable identity across IP changes, restarts, and multiple device configuration.

## Design Constraints
- Must not use IP address as the primary unique ID (IP may change)
- Must survive Home Assistant restarts
- Must survive Fire TV restarts
- Must survive IP changes (reconnection with new IP)
- Must support multiple independently configured Fire TV devices
- Must be compatible with Home Assistant config entry unique_id requirements

## Rejected Approaches

### IP Address as Unique ID
- **Problem**: IP changes when network config changes, router reboot, or device moves
- **Result**: Re-pairing required, new entries created, lost pairing state
- **Verdict**: Rejected

### MAC Address from SSDP/DIAL
- **Problem**: Not all Fire TV models expose MAC via SSDP; MAC can be spoofed; may not be unique across models
- **Result**: Unreliable discovery; not available on all firmwares
- **Verdict**: Rejected for now (Phase 0 deferrable; Phase 1 will investigate SSDP)

### Serial Number from Device Tree
- **Problem**: Not consistently available via the HTTPS remote API; requires ADB on some models
- **Result**: Inconsistent availability
- **Verdict**: Rejected for MVP (Phase 1)

### Paired Token + Host Combination
- **Approach**: Use `(host, token)` as the unique composite identifier
- **Rationale**: Token is persistent per-device (survives restarts), host identifies the device
- **Implementation**: 
  - Config entry `unique_id` = token (or hashed token)
  - Host stored as configuration data, not unique_id
  - When host changes, update config entry; token persists if pairing intact
- **Pros**: Token survives restarts; host change handled by reconfiguration
- **Cons**: Token could theoretically change (factory reset); requires re-pairing

### Hashed Token as Unique ID
- **Approach**: Use `sha256(token)` or similar as the stable unique_id
- **Rationale**: Token is persistent per device; hashing provides consistent ID format
- **Implementation**: 
  - `unique_id = hashlib.sha256(token.encode()).hexdigest()`
  - Host stored separately in config entry data
  - On token change (re-pairing), new unique_id; old entries can be migrated
- **Pros**: Stable, consistent format, survives restarts
- **Cons**: Opaque; user cannot see which TV is which from unique_id alone

## Selected Strategy: Hashed Token as Unique ID with Host Tracking

### Rationale
1. **Token persistence**: The paired token survives Fire TV restarts and HA restarts (stored in config entry)
2. **IP changes**: Host can change; token remains valid if pairing intact
3. **Multiple devices**: Each TV gets a unique (hashed) token, enabling independent configuration
4. **HA compatibility**: `unique_id` format matches Home Assistant conventions
5. **Reconfiguration**: When host changes, config entry is updated without losing pairing

### Implementation

#### Unique ID Generation
```python
import hashlib

def generate_unique_id(token: str) -> str:
    """Generate stable unique ID from pairing token."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()
```

#### Config Entry Structure
```yaml
# Config entry data (persistent)
domain:
  host: 192.168.1.50     # IP or hostname (changeable)
  port: 8080             # HTTPS port
  name: "Living Room TV" # Friendly name (changeable)
  token: "paired_token_123"  # Persistent (do not expose in UI)

# Config entry options (user-modifiable)
domain:
  options:
    app_aliases:          # User-defined app shortcuts
    expose_volume_steps:  # Behavioral settings
```

#### Identity Change Handling
1. **Normal operation**: Token unchanged; unique_id unchanged; host may update via reconfiguration
2. **Token rotation** (re-pairing): New token → new unique_id; integration suggests re-pairing
3. **IP change**: Host updated in config; unique_id unchanged; token unchanged
4. **Factory reset**: Token lost → pairing flow restarts; new token → new unique_id

#### Multiple Devices Support
Each config entry has a distinct `unique_id`. Home Assistant prevents duplicate unique_ids, ensuring no two Fire TV entries share the same ID.

### Exit Criterion for Phase 0
The unique-ID strategy is documented in ADR-06. The strategy uses a hashed token as the stable `unique_id` with host tracked separately in config entry data. This survives restarts, IP changes, and supports multiple devices.

## Related ADRs
- ADR-00: Integration-first decision
- ADR-01: Capability matrix
- ADR-02: Setup comparison
- ADR-03: Error taxonomy and retry semantics
- ADR-04: TLS policy and certificate trust