"""Config flow for Tibber Pricing DE integration."""

import logging
from typing import Any

import httpx
import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_NAME
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.httpx_client import get_async_client

from .const import CONF_POSTALCODE, DOMAIN, TIBBER_API_URL

_LOGGER = logging.getLogger(__name__)


class TibberPricingConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a Tibber Pricing DE config flow."""

    VERSION = 2

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        if user_input is None:
            return self.async_show_form(step_id="user", data_schema=self._get_data_schema())

        try:
            url: str = TIBBER_API_URL.format(user_input[CONF_POSTALCODE])
            response = await get_async_client(self.hass).get(url, timeout=5)
            _LOGGER.debug("Response status from the Tibber API: %s", response.status_code)
        except httpx.TimeoutException:
            _LOGGER.error("Timeout occurred while trying to connect to the Tibber API")
            return self.async_show_form(step_id="user", errors={"base": "timeout"})
        except httpx.RequestError:
            _LOGGER.error("Cannot connect to the Tibber API")
            return self.async_show_form(step_id="user", errors={"base": "cannot_connect"})
        except Exception as err:  # noqa: BLE001
            _LOGGER.error(
                "Unknown error occurred while downloading data from the Tibber API: %s", err
            )
            return self.async_show_form(step_id="user", errors={"base": "unknown"})

        return self.async_create_entry(title=user_input[CONF_NAME], data=user_input)

    def _get_data_schema(self) -> vol.Schema:
        """Return the data schema for the config flow."""
        return vol.Schema(
            {
                vol.Required(CONF_NAME, default="Tibber Pricing DE"): str,
                vol.Required(CONF_POSTALCODE): cv.string,
            }
        )
