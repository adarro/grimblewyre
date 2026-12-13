import ssl

import aiohttp
import pytest

from firetv_client import FireTV
from firetv_client.const import ALLOWED_KEYS, ALLOWED_MEDIA
from firetv_client.errors import AuthenticationError, ValidationError

MOCK_BASE = "https://127.0.0.1:18080"
MOCK_TOKEN = "MOCKTOKEN7"


@pytest.fixture
async def mock_session():
    """Provide an aiohttp session for the mock server."""
    async with aiohttp.ClientSession() as session:
        yield session


@pytest.fixture
def mock_tv():
    """FireTV client with SSL verification disabled for mock server."""
    tv = FireTV(
        {
            "ip": "127.0.0.1",
            "port": 18080,
            "token": MOCK_TOKEN,
        }
    )
    # Disable SSL verification for mock
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    tv._cfg["ssl_context"] = ctx
    return tv


@pytest.mark.asyncio
async def test_firetv_creation():
    tv = FireTV(
        {
            "ip": "127.0.0.1",
            "port": 18080,
            "token": MOCK_TOKEN,
        }
    )
    assert tv.ip == "127.0.0.1"
    assert tv.port == 18080
    assert tv.dial_port == 8009
    assert tv.token == MOCK_TOKEN
    print("PASS: test_firetv_creation")


@pytest.mark.asyncio
async def test_key_invalid(mock_tv):
    with pytest.raises(ValidationError):
        await mock_tv.key("nonexistent_key")
    print("PASS: test_key_invalid")


@pytest.mark.asyncio
async def test_key(mock_tv):
    result = await mock_tv.key("select")
    assert result["ok"] is True


@pytest.mark.asyncio
async def test_media_scan(mock_tv):
    result = await mock_tv.media("scan", "forward")
    assert result["ok"] is True


@pytest.mark.asyncio
async def test_launch_app(mock_tv):
    result = await mock_tv.launch_app("com.netflix.ninja")
    assert result["ok"] is True
    print("PASS: test_launch_app")


@pytest.mark.asyncio
async def test_apps(mock_tv):
    result = await mock_tv.apps()
    assert result["ok"] is True
    print("PASS: test_apps")


@pytest.mark.asyncio
async def test_send_text(mock_tv):
    result = await mock_tv.send_text("Hello Fire TV")
    assert result["ok"] is True
    print("PASS: test_send_text")


@pytest.mark.asyncio
async def test_wake(mock_tv):
    result = await mock_tv.wake()
    assert isinstance(result, bool)
    print("PASS: test_wake")


@pytest.mark.asyncio
async def test_error_authentication():
    tv_bad = FireTV({"ip": "127.0.0.1", "port": 18080, "token": "WRONG"})
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    tv_bad._cfg["ssl_context"] = ctx
    with pytest.raises(AuthenticationError) as exc:
        await tv_bad.key("select")
    assert exc.value.status == 401
    print("PASS: test_error_authentication")


@pytest.mark.asyncio
async def test_constants():
    assert "select" in ALLOWED_KEYS
    assert "play" in ALLOWED_MEDIA
    print("PASS: test_constants")


if __name__ == "__main__":
    import sys

    sys.exit(pytest.main([__file__, "-v"]))
