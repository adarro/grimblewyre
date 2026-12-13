# ADR-03: Error Taxonomy and Retry Semantics

## Goal
Define the error classes, HTTP status code handling, and retry policies for the Fire TV remote library and integration.

## Error Classes

### ConnectionError
- **Cause**: Network failure, timeout, DNS resolution failure, Fire TV unreachable
- **HTTP status**: N/A (network-level error)
- **Retry**: Recommended - transient network issues may resolve
- **WAKE first**: Attempt DIAL wake on port 8009 before giving up
- **Example**: `ConnectionError("Failed to connect to Fire TV")`

### AuthenticationError (401/403)
- **Cause**: Invalid or revoked token, pairing expired
- **HTTP status**: 401 or 403
- **Retry**: Not recommended - token must be refreshed via re-pairing
- **Action**: Trigger re-pairing flow in integration
- **Example**: `TVError("The TV no longer accepts this remote. Pair again.", 401)`

### ValidationError (400)
- **Cause**: Unknown key, invalid action, bad package name, empty text
- **HTTP status**: 400
- **Retry**: Not recommended - command is malformed
- **Action**: Check command name and parameters
- **Example**: `TVError("Unknown key 'unknown_key'.", 400)`

### DeviceError (502)
- **Cause**: Fire TV returned unexpected HTTP status, device offline, service unavailable
- **HTTP status**: 502 (bad gateway) or other 5xx
- **Retry**: Recommended - may be transient; separate from DIAL wake
- **WAKE first**: If connection fails, attempt DIAL wake then retry
- **Maximum retries**: 1 retry after wake; do not blindly repeat keypresses
- **Example**: `TVError("TV returned HTTP 502.", 502, "Connection reset")`

### NotFoundError (404)
- **Cause**: Endpoint not found on device, unknown app package
- **HTTP status**: 404
- **Retry**: Not recommended - endpoint doesn't exist on this firmware
- **Action**: Verify app package name or command

### TV Specific Errors
- **TVError** is the base exception class with `status` and `detail` attributes
- All integration errors should subclass or wrap TVError
- Errors must be redacted from logs (tokens, PINs removed)

## Retry Semantics

### Separate DIAL Wake from Command Retry
- **DIAL wake** (port 8009): Called when connection fails, one time only
- **Command retry**: After DIAL wake, if still failing, do NOT blindly repeat the same keypress
- **Rationale**: Blind retries after ambiguous timeouts can produce duplicate navigation
- **Policy**: 1 retry after wake; if still failing, raise error and let user investigate

### Idempotent vs Non-Idempotent Commands
- **Non-idempotent**: `key("down", action="hold")` - should not be repeated blindly
- **Idempotent-ish**: `key("select")` - can be retried if no response, but respect user intent
- **Policy**: Distinguish between hold behavior and tap behavior; do not repeat holds

### Wake-Before-Retry Pattern
1. Attempt command
2. On `ConnectionError`:
   a. Call `tv.wake()` (DIAL on port 8009)
   b. Wait 2 seconds
   c. Retry command once
3. If still failing, raise `TVError` with offline guidance

## TLS Policy

### Self-Signed Certificates
- **Never disable TLS verification globally**
- **Scope trust** to the specific Fire TV host using trust-on-first-use (TOFU) or certificate pinning
- **Configuration option**: User can explicitly opt into less strict verification with documented security tradeoff
- **Default**: Verify TLS with `ssl.create_default_context()`, but suppress hostname mismatch for self-signed certs on LAN

### Trust-on-First-Use (TOFU)
- On first connection, accept the certificate fingerprint
- Store fingerprint for subsequent connections
- Alert user if fingerprint changes (possible MITM or device replacement)

### Certificate Pinning
- Optional: Pin the expected certificate or public key
- If pinning fails, raise clear error with remediation steps
- Do not silently accept any certificate

### LAN Security Tradeoff
- If user must disable TLS verification for a self-signed endpoint:
  - Display prominent warning in UI
  - Log warning on each connection
  - Document that this exposes traffic to LAN-level attackers
  - Never make this the default or global setting

## Exit Criterion for Phase 0
The error taxonomy, retry semantics, and TLS policy are documented in ADR-03. The library contract specifies how each error type is raised, handled, and retried.