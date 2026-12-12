# ADR-04: TLS Policy and Certificate Trust

## Goal
Define the TLS verification strategy for connecting to Fire TV devices over HTTPS, balancing security with the reality of self-signed certificates on home networks.

## Context
The Fire TV local remote API uses HTTPS with a self-signed certificate. The community-documented API (SLC-Josh/FireTVRest, hms-homelab/hms-firetv, mase1981/uc-intg-firetv) all connect to this endpoint. The bridge.py already uses `ssl.create_default_context()` with `check_hostname=False` and `verify_mode=CERT_NONE`, which is too permissive for production use.

## Policy Options Considered

### Option A: Full Verification (Recommended)
- **Approach**: Use `ssl.create_default_context()` with default verification
- **Hostname check**: Enabled by default
- **Self-signed certs**: Require explicit trust configuration
- **Pros**: Maximum security, follows best practices
- **Cons**: Users with self-signed certs must configure trust; not "zero config"

### Option B: Trust-on-First-Use (TOFU)
- **Approach**: On first connection, accept the certificate and fingerprint it. Store fingerprint for subsequent connections. Alert if fingerprint changes.
- **Implementation**: 
  ```python
  # First connection: accept any cert, store fingerprint
  # Subsequent connections: verify stored fingerprint matches
  ```
- **Pros**: Works out-of-the-box for self-signed certs, detects cert changes
- **Cons**: Requires state persistence; first-run experience slightly different

### Option C: Explicit Opt-In for LAN Self-Signed
- **Approach**: Default to strict verification. User must explicitly opt into accepting self-signed certs with a documented warning.
- **Configuration**: `verify_ssl_cert: false` in config entry options, behind a "Advanced"/UWA flag
- **Warning displayed**: "Self-signed certificate detected. This exposes connection to LAN-level eavesdropping. Only disable if you understand the risk."
- **Pros**: Secure by default, accommodates self-signed certs for advanced users
- **Cons**: Requires user action for self-signed setups

### Option D: Disable Verification (Not Recommended)
- **Approach**: `ssl.CERT_NONE` globally (as in bridge.py prototype)
- **Pros**: Zero-config for self-signed certs
- **Cons**: **Security risk**, MITM vulnerable, explicitly an non-goal for this project

## Selected Policy: Option C - Explicit Opt-In for LAN Self-Signed

### Rationale
- Security: Default to verified TLS; not disabling globally
- Usability: Self-supported users can opt in with clear warnings
- LAN model: Threat model is LAN-level attacker, not widespread internet exposure
- Compliance: Aligns with "never disable TLS verification globally" from known limitations

### Implementation Details

#### Default Behavior (Strict Verification)
```python
import ssl

# Standard verification - requires valid cert or user configuration
ssl_context = ssl.create_default_context()
# Raises SSLError if cert is self-signed or hostname doesn't match
```

#### Self-Signed Certificate Configuration
Users with self-signed certificates must:

1. **Obtain the certificate** from the Fire TV (or generate trust)
2. **Place it in a trust store** or provide the path
3. **Configure the integration** with `verify_ssl_cert: true` pointing to the cert

Alternatively, for advanced users:

1. In Home Assistant config flow, add advanced option: "Accept self-signed certificate"
2. When enabled, the library uses:
   ```python
   ssl_context = ssl.create_default_context()
   ssl_context.check_hostname = False  # Allow hostname mismatch
   ssl_context.verify_mode = ssl.CERT_NONE  # Accept any cert (with warning)
   ```
3. **Warning logged on every connection** when this mode is active

#### Certificate Pinning (Optional Enhancement)
- Pin the expected certificate or public key hash
- Store pinned value in config entry
- If pinning fails, raise error with suggestion to re-pair or update cert
- Not required for MVP but documented for future

### Configuration Flow
```yaml
# Example Home Assistant config flow options
firetv:
  host: 192.168.1.50
  token: abc123
  verify_ssl_cert: true  # default, strict verification
  # OR
  # verify_ssl_cert: /path/to/cert.pem  # custom CA
  # OR (advanced)
  # verify_ssl_cert: false  # accept self-signed (with warning)
```

### Exit Criterion for Phase 0
The TLS policy is documented in ADR-04. The default is strict verification with an explicit opt-in path for self-signed LAN certificates, never disabling TLS verification globally.

## Related ADRs
- ADR-00: Integration-first decision
- ADR-01: Capability matrix
- ADR-02: Setup comparison
- ADR-03: Error taxonomy and retry semantics