"""Exception hierarchy for the Grimblewyre Fire TV Client.

All exceptions carry `status` (int or None) and `detail` (str or None) attributes.
Tokens and PINs are redacted from `detail` and log messages.

Integration code should map these to Home Assistant error domains:
- AuthenticationError -> reauth
- ConnectionError -> abort
- ValidationError -> abort
- DeviceError -> abort
"""

from typing import Optional


class TVError(Exception):
    """Base exception for all Fire TV client errors.

    Attributes:
        message: Human-readable error message
        status: HTTP status code, or None for network-level errors
        detail: Additional error detail from the device (redacted of tokens/PINs)
    """

    def __init__(
        self, message: str, status: Optional[int] = None, detail: Optional[str] = None
    ):
        super().__init__(message)
        self.message = message
        self.status = status
        self.detail = detail


class ConnectionError(TVError):
    """Raised when a network connection cannot be established.

    This includes DNS failures, connection refused, timeouts, and
    Fire TV being unreachable on the network.

    Example:
        >>> try:
        ...     await tv.key("select")
        ... except ConnectionError as e:
        ...     print(f"Cannot reach Fire TV: {e.detail}")
    """


class AuthenticationError(TVError):
    """Raised when the TV no longer accepts this remote's token.

    This occurs when:
    - The pairing token has been revoked on the Fire TV
    - The pairing has expired (e.g., after a Fire TV restart without persistence)
    - An incorrect token is provided

    After raising this error, the integration should trigger re-pairing.
    """

    def __init__(
        self,
        message: str = "The TV no longer accepts this remote. Pair again.",
        detail: Optional[str] = None,
        *,
        status: Optional[int] = 401,
    ):
        super().__init__(message, status=status, detail=detail)


class ValidationError(TVError):
    """Raised when a command cannot be validated.

    This includes:
    - Unknown key name
    - Invalid action type (down/up/tap)
    - Bad package name for launch_app
    - Empty or invalid text for send_text

    After raising this error, the command should not be retried.
    """

    def __init__(
        self,
        message: str = "Invalid command for this device.",
        status: Optional[int] = 400,
        detail: Optional[str] = None,
    ):
        super().__init__(message, status=status, detail=detail)


class DeviceError(TVError):
    """Raised when the Fire TV device returns an error HTTP status.

    This includes 5xx responses from the device, or 404/403/401 that
    are not authentication-related.

    The `detail` attribute contains the device's error message (redacted).
    """

    def __init__(
        self,
        message: str = "Fire TV returned an error.",
        status: Optional[int] = None,
        detail: Optional[str] = None,
    ):
        super().__init__(message, status=status, detail=detail)


class NotFoundError(TVError):
    """Raised when a requested endpoint is not found on the device.

    This typically means the firmware version does not support that
    particular API endpoint.
    """
