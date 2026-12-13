"""Async mock Fire TV server for testing grimblewyre-firetv."""

import asyncio
import json
import os
import re
import ssl
import subprocess
import tempfile

from aiohttp import web

TOKEN = "MOCKTOKEN7"
API_KEY = "0987654321"
PIN = "1234"


class FireTVHandler:
    async def _json_body(self, request):
        try:
            return await request.json()
        except Exception:
            return {}

    async def _send_json(self, request, code, obj):
        body = json.dumps(obj).encode()
        resp = web.Response(status=code, body=body)
        resp.headers["Content-Type"] = "application/json"
        return resp

    async def _authed(self, request):
        return request.headers.get("X-Client-Token") == TOKEN

    async def _api_key_ok(self, request):
        return request.headers.get("X-Api-Key") == API_KEY

    # PIN endpoints
    async def handle_pin_display(self, request):
        if not await self._api_key_ok(request):
            return await self._send_json(request, 403, {"description": "bad api key"})
        body = await self._json_body(request)
        print(f"MOCK: PIN showing for {body.get('friendlyName', '')}", flush=True)
        return await self._send_json(request, 200, {"description": "OK"})

    async def handle_pin_verify(self, request):
        if not await self._api_key_ok(request):
            return await self._send_json(request, 403, {"description": "bad api key"})
        body = await self._json_body(request)
        pin = body.get("pin", "")
        if pin == PIN:
            return await self._send_json(request, 200, {"description": TOKEN})
        return await self._send_json(request, 401, {"description": "wrong pin"})

    # Key endpoint
    async def handle_key(self, request):
        if not await self._api_key_ok(request):
            return await self._send_json(request, 403, {"description": "bad api key"})
        if not await self._authed(request):
            return await self._send_json(request, 401, {"description": "authn"})
        return await self._send_json(request, 200, {"description": "OK"})

    # Media endpoint
    async def handle_media(self, request):
        if not await self._api_key_ok(request):
            return await self._send_json(request, 403, {"description": "bad api key"})
        if not await self._authed(request):
            return await self._send_json(request, 401, {"description": "authn"})
        action = request.query.get("action", "")
        if action == "scan":
            body = await self._json_body(request)
            direction = body.get("direction", "") if body else ""
            charset = request.headers.get("Content-Type", "")
            if direction not in ("forward", "back"):
                return await self._send_json(request, 400, {"description": "Bad args"})
            if "charset" not in charset:
                return await self._send_json(request, 400, {"description": "Bad args"})
        return await self._send_json(request, 200, {"description": "OK"})

    # App launch
    async def handle_launch_app(self, request):
        if not await self._api_key_ok(request):
            return await self._send_json(request, 403, {"description": "bad api key"})
        if not await self._authed(request):
            return await self._send_json(request, 401, {"description": "authn"})
        pkg = request.match_info.get("pkg", "")
        if re.fullmatch(r"[A-Za-z0-9_.]{3,120}", pkg or ""):
            return await self._send_json(request, 200, {"description": "OK"})
        return await self._send_json(request, 400, {"description": "Bad package"})

    # Apps list
    async def handle_apps(self, request):
        if not await self._api_key_ok(request):
            return await self._send_json(request, 403, {"description": "bad api key"})
        if not await self._authed(request):
            return await self._send_json(request, 401, {"description": "authn"})
        return await self._send_json(
            request,
            200,
            {
                "apps": [
                    {"packageName": "com.netflix.ninja", "displayName": "Netflix"},
                    {"packageName": "com.plexapp.android", "displayName": "Plex"},
                ]
            },
        )

    # Text input
    async def handle_text(self, request):
        if not await self._api_key_ok(request):
            return await self._send_json(request, 403, {"description": "bad api key"})
        if not await self._authed(request):
            return await self._send_json(request, 401, {"description": "authn"})
        body = await self._json_body(request)
        body.get("text", "")[:500]
        return await self._send_json(request, 200, {"description": "OK"})

    # Status
    async def handle_status(self, request):
        return await self._send_json(
            request,
            200,
            {
                "bridge": True,
                "ip": request.headers.get("X-FireTV-IP", "192.168.1.1"),
                "paired": True,
                "name": "Test TV",
            },
        )


async def main():
    app = web.Application()
    handler = FireTVHandler()

    app.router.add_get("/api/status", handler.handle_status)
    app.router.add_post("/v1/pin/display", handler.handle_pin_display)
    app.router.add_post("/v1/pin/verify", handler.handle_pin_verify)
    app.router.add_post("/v1/FireTV", handler.handle_key)
    app.router.add_post("/v1/media", handler.handle_media)
    app.router.add_post("/v1/FireTV/app/{pkg}", handler.handle_launch_app)
    app.router.add_get("/v1/FireTV/appsV2", handler.handle_apps)
    app.router.add_post("/v1/FireTV/keyboard", handler.handle_text)

    # SSL context
    d = tempfile.mkdtemp()
    crt = os.path.join(d, "c.pem")
    key = os.path.join(d, "k.pem")
    subprocess.run(
        [
            "openssl",
            "req",
            "-x509",
            "-newkey",
            "rsa:2048",
            "-nodes",
            "-keyout",
            key,
            "-out",
            crt,
            "-days",
            "1",
            "-subj",
            "/CN=mock-firetv",
        ],
        check=True,
        capture_output=True,
    )
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(crt, key)

    app = web.AppRunner(app)
    await app.setup()
    site = web.TCPSite(app, "127.0.0.1", 18080, ssl_context=ctx)
    await site.start()

    # DIAL server on port 8009
    dial_app = web.Application()
    dial_app.router.add_post("/apps/FireTVRemote", lambda r: web.Response(status=201))
    dial_app.router.add_get(
        "/apps/FireTVRemote",
        lambda r: web.Response(
            status=200,
            content_type="text/xml",
            body=b"<service><name>FireTVRemote</name><state>running</state></service>",
        ),
    )
    dial_runner = web.AppRunner(dial_app)
    await dial_runner.setup()
    dial_site = web.TCPSite(dial_runner, "127.0.0.1", 8009)
    await dial_site.start()

    print("Mock Fire TV ready:", flush=True)
    print("  HTTPS: https://127.0.0.1:18080", flush=True)
    print("  DIAL:   http://127.0.0.1:8009", flush=True)

    try:
        await asyncio.Event().wait()
    except asyncio.CancelledError:
        pass
    finally:
        await app.cleanup()
        await dial_runner.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
