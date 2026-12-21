"""One display, transient in-memory images, no external process."""

import asyncio
import secrets
from collections import OrderedDict
from time import monotonic

from aiohttp import web
from homeassistant.components.http import HomeAssistantView
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.dispatcher import async_dispatcher_send

from .render import adapt, render

DOMAIN = "cinemaosd"


class Frames(HomeAssistantView):
    url = "/api/cinemaosd/{token}.png"
    name = "api:cinemaosd:frame"
    requires_auth = False

    def __init__(self):
        self.images = OrderedDict()

    def add(self, png, ttl):
        token = secrets.token_urlsafe(32)
        self.images[token] = (monotonic() + ttl, png)
        while len(self.images) > 8:
            self.images.popitem(last=False)
        asyncio.get_running_loop().call_later(ttl, self.images.pop, token, None)
        return token

    async def get(self, request, **kwargs):
        token = request.match_info["token"]
        frame = self.images.get(token)
        if not frame or frame[0] <= monotonic():
            raise web.HTTPNotFound
        return web.Response(
            body=frame[1],
            content_type="image/png",
            headers={"Cache-Control": "private, no-store"},
        )


async def async_setup(hass, config):
    view = Frames()
    hass.http.register_view(view)
    hass.data[DOMAIN] = view
    return True


async def async_setup_entry(hass, entry):
    from .config_flow import OPTIONAL, REQUIRED

    opts = entry.data
    frames = hass.data[DOMAIN]
    await hass.config_entries.async_forward_entry_setups(entry, ["image"])
    lock = asyncio.Lock()

    async def show(call):
        if lock.locked():
            return
        async with lock:
            data = {}
            for k in REQUIRED + OPTIONAL:
                if k not in opts:
                    continue
                s = hass.states.get(opts[k])
                data[k] = dict(s.attributes, state=s.state) if s else {}
            state = adapt(data, opts)
            png = await hass.async_add_executor_job(
                render, state, int(opts["width"]), opts["language"]
            )
            if not hass.services.has_service(DOMAIN, "show"):
                raise HomeAssistantError("CinemaOSD unloaded")
            async_dispatcher_send(hass, DOMAIN + "_update", png)
            if not opts.get("receiver"):
                return
            duration = int(opts["duration"])
            key = frames.add(png, duration + 30)
            url = opts["base_url"].rstrip("/") + "/api/cinemaosd/" + key + ".png"
            hass.bus.async_fire(
                "quickbars.notify",
                {
                    "id": opts["receiver"].strip(),
                    "title": "",
                    "message": "",
                    "image_url": url,
                    "duration": duration,
                    "position": opts["position"],
                    "actions": [],
                    "interrupt": True,
                    "transparency": 1,
                    "color": [0, 0, 0],
                    "cid": "cinemaosd-" + secrets.token_hex(8),
                },
            )

    hass.services.async_register(DOMAIN, "show", show)
    return True


async def async_unload_entry(hass, entry):
    if not await hass.config_entries.async_unload_platforms(entry, ["image"]):
        return False
    hass.services.async_remove(DOMAIN, "show")
    hass.data[DOMAIN].images.clear()
    return True
