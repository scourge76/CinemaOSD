import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from aiohttp import web
from aiohttp.test_utils import TestClient, TestServer
from homeassistant.core import HomeAssistant

from custom_components.cinemaosd import (
    Frames,
    async_setup,
    async_setup_entry,
    async_unload_entry,
)
from custom_components.cinemaosd.config_flow import check, form
from custom_components.cinemaosd.render import adapt, render

SNAP = json.loads(Path(__file__).with_name("snapshot.json").read_text())


def options():
    return form()(
        {
            **{
                k: "media_player." + k if k in ["avr", "tv"] else "sensor." + k
                for k in SNAP
            },
            "base_url": "http://ha.example:8123",
            "receiver": "DEMO",
            "subs": 2,
        }
    )


class Tests(unittest.TestCase):
    def test_input(self):
        view = adapt(SNAP, options())
        self.assertEqual(view["source"], "YouTube")
        self.assertEqual(view["input"], ["FL", "FR"])
        self.assertEqual(view["output"][-2:], ["SW1", "SW2"])
        self.assertEqual(view["video"], "")
        self.assertEqual(view["volume"], "-42.5 dB")

    def test_missing(self):
        self.assertFalse(adapt({}, {})["output"])
        self.assertFalse(adapt(dict(SNAP, power={"state": "off"}), {})["input"])
        self.assertTrue(render(adapt({}, {})).startswith(b"\x89PNG"))

    def test_route(self):
        s = adapt(
            dict(
                SNAP,
                avr={"source": "Blu-ray", "state": "on"},
                video={"state": "4K 24 Hz"},
            ),
            {},
        )
        self.assertEqual((s["source"], s["video"]), ("Blu-ray", "4K 24 Hz"))

    def test_url(self):
        self.assertTrue(check(options()))
        for url in [
            "bad",
            "file:///abc",
            "http://name:password@ha.example",
            "http://x:bad",
        ]:
            self.assertFalse(check(dict(options(), base_url=url)))


class Runtime(unittest.IsolatedAsyncioTestCase):
    async def test_event(self):
        with tempfile.TemporaryDirectory() as path:
            ha = HomeAssistant(path)
            from unittest.mock import AsyncMock

            ha.config_entries = AsyncMock()
            app = web.Application()

            def register(view):
                app.router.add_get(view.url, view.get)

            ha.http = SimpleNamespace(register_view=register)
            entry = SimpleNamespace(data=options())
            await async_setup(ha, {})
            await async_setup_entry(ha, entry)
            for k, v in SNAP.items():
                ha.states.async_set(entry.data[k], v["state"], v)
            events = []
            ha.bus.async_listen("quickbars.notify", events.append)
            await ha.services.async_call("cinemaosd", "show", {}, blocking=True)
            await ha.async_block_till_done()
            self.assertEqual(len(events), 1)
            event = events[0].data
            self.assertEqual(event["id"], "DEMO")
            url = event["image_url"].removeprefix(entry.data["base_url"])
            async with TestClient(TestServer(app)) as client:
                r = await client.get(url)
                self.assertEqual(r.status, 200)
                self.assertEqual(await r.read(), render(adapt(SNAP, options())))
                self.assertEqual(
                    (await client.get("/api/cinemaosd/wrong.png")).status, 404
                )
                await async_unload_entry(ha, entry)
                self.assertEqual((await client.get(url)).status, 404)
                self.assertFalse(ha.services.has_service("cinemaosd", "show"))
                await async_setup_entry(ha, entry)
                self.assertTrue(ha.services.has_service("cinemaosd", "show"))
                await async_unload_entry(ha, entry)

    async def test_expiry(self):
        v = Frames()
        key = v.add(b"x", 0)
        with self.assertRaises(web.HTTPNotFound):
            await v.get(SimpleNamespace(match_info={"token": key}))
        for _ in range(10):
            v.add(b"x", 10)
        self.assertEqual(len(v.images), 8)


class TelevisionLayout(unittest.TestCase):
    def test_original_grid(self):
        from io import BytesIO
        from PIL import Image

        frame = Image.open(BytesIO(render(adapt(SNAP, options()), 960, "de")))
        self.assertEqual(frame.size, (960, 410))
        pixels = set(frame.getdata())
        for rgb in [
            (255, 225, 90, 255),
            (112, 179, 43, 255),
            (56, 61, 68, 255),
            (255, 0, 51, 255),
        ]:
            self.assertIn(rgb, pixels)

    def test_video_size(self):
        from io import BytesIO
        from PIL import Image

        for source in ["PS5 Pro", "Sky HDMI 2", "Apple TV", "Shield TV", "Blu-ray"]:
            s = adapt(
                dict(
                    SNAP,
                    avr=dict(state="on", source=source),
                    video=dict(state="4K · 120 Hz · VRR"),
                    hdr=dict(state="HDR10+"),
                    audio=dict(state="Dolby Atmos"),
                ),
                options(),
            )
            self.assertEqual(Image.open(BytesIO(render(s, 720))).size, (720, 308))

    def test_preset(self):
        self.assertEqual(adapt(dict(SNAP, preset={"state": "2"}), {})["preset"], "2")
        self.assertEqual(
            adapt(dict(SNAP, preset={"state": "unknown"}), {})["preset"], ""
        )
