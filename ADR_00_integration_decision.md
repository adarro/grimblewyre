# ADR-00: Integration-First Decision for Fire TV Remote

## Status
Accepted

## Date
2024

## Context
The project aims to provide Fire TV remote control from Home Assistant automations, scripts, and dashboards without requiring ADB, Bluetooth hardware, developer mode, or the Home Assistant App. Two implementation approaches were considered:

### Approach A: Synchronous Python library wrapping the existing bridge.py
- Pros: Reuse existing code, minimal new code
- Cons: Not async-compatible with Home Assistant, blocking operations, harder to test, doesn't match HA patterns

### Approach B: New asynchronous Python library with Home Assistant integration
- Pros: Native async/aiohttp compatibility, testable, follows HA patterns, proper error handling, typed models
- Cons: More initial development effort

## Decision
Choose **Approach B: New asynchronous Python library**. The existing `bridge.py` serves as a proof-of-concept and standalone browser relay, but the Home Assistant integration requires an async library compatible with HA's aiohttp model, proper typing, testable contracts, and HA-native error handling.

## Consequences
- The new library will not simply wrap `bridge.py` but will extract and reimplement the protocol logic asynchronously.
- The `bridge.py` remains as the standalone browser relay and POC reference.
- Configuration, token persistence, and pairing flows live in the integration, not the library.
- The library can be published to PyPI and used by other systems beyond Home Assistant.

## Related ADRs
- ADR-01: Library contract and unique-ID strategy (Phase 0 exit criterion)
- ADR-02: Capability matrix and supported commands (Phase 0 exit criterion)
- ADR-03: TLS policy and certificate trust (Phase 0 exit criterion)