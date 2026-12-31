import logging
import voluptuous as cv
import homeassistant.helpers.config_validation as cv
from homeassistant.components.climate import ClimateEntity
from homeassistant.components.climate.const import HVACMode, ClimateEntityFeature
from homeassistant.const import ATTR_TEMPERATURE, CONF_NAME, UnitOfTemperature

_LOGGER = logging.getLogger(__name__)

def setup_platform(hass, config, add_entities, discovery_info=None):
    add_entities([HarmonyClimate(hass, config)])

class HarmonyClimate(ClimateEntity):
    def __init__(self, hass, config):
        self.hass = hass
        self._attr_name = config.get(CONF_NAME, "Mitsubishi Airco")
        self._attr_temperature_unit = UnitOfTemperature.CELSIUS
        self._attr_hvac_modes = [HVACMode.OFF, HVACMode.HEAT, HVACMode.COOL, HVACMode.AUTO]
        self._attr_hvac_mode = HVACMode.OFF
        self._attr_supported_features = ClimateEntityFeature.TARGET_TEMPERATURE
        self._attr_min_temp = config.get("min_temp", 16)
        self._attr_max_temp = config.get("max_temp", 30)
        self._attr_target_temperature = config.get("target_temp", 21)
        self._remote = config.get("remote_entity")
        self._device = config.get("device_id")

    def set_hvac_mode(self, hvac_mode):
        self._attr_hvac_mode = hvac_mode
        cmd = "Off" if hvac_mode == HVACMode.OFF else f"{str(hvac_mode).split('.')[-1].capitalize()}Auto{int(self._attr_target_temperature)}"
        self.hass.services.call("remote", "send_command", {"entity_id": self._remote, "device": str(self._device), "command": cmd})
        self.schedule_update_ha_state()

    def set_temperature(self, **kwargs):
        if ATTR_TEMPERATURE in kwargs:
            self._attr_target_temperature = kwargs[ATTR_TEMPERATURE]
            if self._attr_hvac_mode != HVACMode.OFF:
                cmd = f"{str(self._attr_hvac_mode).split('.')[-1].capitalize()}Auto{int(self._attr_target_temperature)}"
                self.hass.services.call("remote", "send_command", {"entity_id": self._remote, "device": str(self._device), "command": cmd})
        self.schedule_update_ha_state()
