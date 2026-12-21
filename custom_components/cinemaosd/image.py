"""Authenticated Home Assistant dashboard snapshot."""

from homeassistant.components.image import ImageEntity
from homeassistant.core import callback
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.util import dt

from . import DOMAIN


async def async_setup_entry(hass, entry, async_add_entities):
    async_add_entities([CinemaImage(hass, entry.entry_id)])


class CinemaImage(ImageEntity):
    _attr_name = "CinemaOSD"
    _attr_content_type = "image/png"
    _attr_image_url = None

    def __init__(self, hass, entry_id):
        super().__init__(hass)
        self._attr_unique_id = entry_id
        self.png = None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self.async_on_remove(
            async_dispatcher_connect(self.hass, DOMAIN + "_update", self.update_png)
        )

    @callback
    def update_png(self, png):
        self.png = png
        self._attr_image_last_updated = dt.utcnow()
        self.async_write_ha_state()

    async def async_image(self):
        return self.png
