"""Constants for the Grimblewyre Fire TV Client."""

# API key used by the Fire TV local remote API (community documented)
API_KEY = "0987654321"

# Default User-Agent string (mimics Android OKHTTP client)
USER_AGENT = "okhttp/4.10.0"

# Default ports
FIRETV_PORT = 8080  # HTTPS remote API port
DIAL_PORT = 8009  # HTTP DIAL wake port

# Allowed key names for the key() command
ALLOWED_KEYS = frozenset(
    {
        "dpad_up",
        "dpad_down",
        "dpad_left",
        "dpad_right",
        "select",
        "home",
        "back",
        "menu",
        "sleep",
        "power",
        "backspace",
        "epg",
        "volume_up",
        "volume_down",
        "mute",
    }
)

# Allowed media actions for the media() command
ALLOWED_MEDIA = frozenset({"play", "pause", "scan"})

# Regex for valid Android package names
PACKAGE_NAME_REGEX = r"[A-Za-z0-9_.]{3,120}"

# Default timeouts (in seconds)
DEFAULT_TIMEOUT = 5  # General HTTP request timeout
WAKE_TIMEOUT = 5  # DIAL wake timeout
MEDIA_TIMEOUT = 10  # App launch / media timeout
TEXT_TIMEOUT = 10  # Text input timeout

# PIN length
PIN_LENGTH = 4

# Maximum text length for send_text
MAX_TEXT_LENGTH = 500
