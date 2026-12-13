"""Grimblewyre Fire TV Client - Asynchronous Python library for Fire TV remote control.

A framework-agnostic async library for controlling Fire TV devices via the local
HTTPS remote API. No Home Assistant dependencies. Designed to be embedded in
Home Assistant integrations or used as a standalone PyPI package.

Key features:
- Async/await with aiohttp session injection
- Typed models and command objects
- Bounded timeouts and cancellation-safe operations
- Typed exception hierarchy (connection, auth, validation, device errors)
- DIAL wake on port 8009
- PIN-based pairing with token persistence
- Command hold/release behavior
- Configurable TLS verification (strict by default, explicit opt-in for self-signed)
"""

from .client import FireTV

__version__ = "0.1.0.dev1"
