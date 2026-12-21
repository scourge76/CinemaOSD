import asyncio
import shutil
import tempfile
from pathlib import Path
from unittest.mock import patch

import aiohttp
import ifaddr
from homeassistant import bootstrap
from homeassistant.runner import RuntimeConfig


async def main():
    from json import loads

    SNAP = loads(Path("tests/snapshot.json").read_text())

    def options():
        return {
            **{
                k: "media_player." + k if k in ["avr", "tv"] else "sensor." + k
                for k in SNAP
            },
            "receiver": "DEMO",
            "preset": "sensor.preset",
            "subs": 2,
            "width": 960,
            "position": "bottom_right",
            "language": "en",
            "duration": 6,
            "tv_source": "TV Audio",
        }

    with tempfile.TemporaryDirectory() as d:
        shutil.copytree("custom_components", Path(d) / "custom_components")
        (Path(d) / "configuration.yaml").write_text(
            "homeassistant:\n  name: Lab\n  time_zone: UTC\nhttp:\n  server_host: 127.0.0.1\n  server_port: 18123\n"
        )
        ha = await bootstrap.async_setup_hass(
            RuntimeConfig(config_dir=d, skip_pip=True)
        )
        await ha.async_start()
        try:
            flow = ha.config_entries.flow
            r = await flow.async_init("cinemaosd", context={"source": "user"})
            print(r["type"])
            opt = dict(options(), base_url="http://127.0.0.1:18123")
            r = await flow.async_configure(r["flow_id"], opt)
            print(r["type"], r.get("errors"))
            entry = r["result"]
            await ha.async_block_till_done()
            print(entry.state)
            for k, v in SNAP.items():
                ha.states.async_set(opt[k], v["state"], v)
            ha.states.async_set("sensor.preset", "2")
            events = []
            ha.bus.async_listen("quickbars.notify", events.append)
            await ha.services.async_call("cinemaosd", "show", {}, blocking=True)
            await ha.async_block_till_done()
            async with aiohttp.ClientSession() as session:
                async with session.get(events[0].data["image_url"]) as res:
                    body = await res.read()
                    assert res.status == 200 and body.startswith(b"\x89PNG"), res.status
                    Path("docs/tv-v020/live.png").write_bytes(body)
            picture = ha.states.get("image.cinemaosd")
            assert picture and picture.state != "unknown", picture
            async with (
                aiohttp.ClientSession() as session,
                session.get(
                    opt["base_url"] + picture.attributes["entity_picture"]
                ) as resp,
            ):
                assert await resp.read() == body, resp.status
            assert await ha.config_entries.async_reload(entry.entry_id)
            r = await flow.async_init(
                "cinemaosd",
                context={"source": "reconfigure", "entry_id": entry.entry_id},
            )
            del opt["receiver"], opt["base_url"]
            r = await flow.async_configure(r["flow_id"], dict(opt, language="de"))
            assert r["reason"] == "reconfigure_successful", r
            await ha.async_block_till_done()
            await ha.services.async_call("cinemaosd", "show", {}, blocking=True)
            await ha.async_block_till_done()
            assert len(events) == 1
            picture = ha.states.get("image.cinemaosd")
            async with (
                aiohttp.ClientSession() as session,
                session.get(
                    "http://127.0.0.1:18123" + picture.attributes["entity_picture"]
                ) as resp,
            ):
                assert resp.status == 200
                Path("docs/tv-v020/dashboard.png").write_bytes(await resp.read())
            print("PASS")
        finally:
            await ha.async_stop()


lo = ifaddr.Adapter("lo", "lo", [ifaddr.IP("127.0.0.1", 8, "lo")], 1)
with (
    patch("ifaddr.get_adapters", return_value=[lo]),
    patch("homeassistant.components.image.get_async_client", return_value=None),
):
    asyncio.run(main())
