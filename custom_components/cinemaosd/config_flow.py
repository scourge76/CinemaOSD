from urllib.parse import urlsplit

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector

from . import DOMAIN

REQUIRED = ["avr", "tv", "audio", "mode", "input", "output"]
OPTIONAL = ["power", "video", "tv_video", "hdr", "preset", "external"]
POSITIONS = ["top_left", "top_right", "bottom_left", "bottom_right"]


def form():
    fields = {vol.Optional("receiver"): str, vol.Optional("base_url"): str}
    for k in REQUIRED + OPTIONAL:
        domain = "media_player" if k in ("avr", "tv") else None
        sel = (
            selector.EntitySelectorConfig(domain=domain)
            if domain
            else selector.EntitySelectorConfig()
        )
        fields[(vol.Required if k in REQUIRED else vol.Optional)(k)] = (
            selector.EntitySelector(sel)
        )
    fields.update(
        {
            vol.Required("tv_source", default="TV Audio"): str,
            vol.Required("position", default="top_left"): selector.SelectSelector(
                selector.SelectSelectorConfig(options=POSITIONS)
            ),
            vol.Required("language", default="en"): selector.SelectSelector(
                selector.SelectSelectorConfig(options=["en", "de"])
            ),
        }
    )
    for key, default, lo, hi in [
        ("duration", 6, 1, 60),
        ("width", 720, 360, 1200),
        ("subs", 0, 0, 4),
    ]:
        fields[vol.Required(key, default=default)] = selector.NumberSelector(
            selector.NumberSelectorConfig(
                min=lo, max=hi, step=1, mode=selector.NumberSelectorMode.BOX
            )
        )
    return vol.Schema(fields)


def check(values):
    if not values.get("receiver") and not values.get("base_url"):
        return True
    if not values.get("receiver") or not values.get("base_url"):
        return False
    try:
        url = urlsplit(values["base_url"])
        if (
            url.scheme not in ("http", "https")
            or not url.hostname
            or url.username is not None
            or url.query
            or url.fragment
            or url.path.strip("/")
            or url.port == 0
            or any(c.isspace() for c in values["base_url"])
        ):
            return False
    except ValueError:
        return False
    return bool(values["receiver"].strip())


class Flow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        if self._async_current_entries():
            return self.async_abort(reason="single_instance_allowed")
        return await self._form("user", user_input, None)

    async def async_step_reconfigure(self, user_input=None):
        return await self._form(
            "reconfigure", user_input, self._get_reconfigure_entry()
        )

    async def _form(self, step, values, entry):
        if values and check(values):
            if entry:
                return self.async_update_reload_and_abort(entry, data=values)
            return self.async_create_entry(title="CinemaOSD", data=values)
        old = values or (entry.data if entry else {})
        return self.async_show_form(
            step_id=step,
            data_schema=self.add_suggested_values_to_schema(form(), old),
            errors={"base": "invalid"} if values else {},
        )
