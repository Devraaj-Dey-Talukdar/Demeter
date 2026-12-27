"""Range and finite-number validation for sensor readings."""
import math

from .config import (
    VALID_TEMP_MIN, VALID_TEMP_MAX,
    VALID_HUMIDITY_MIN, VALID_HUMIDITY_MAX,
    VALID_SOIL_MIN, VALID_SOIL_MAX,
    VALID_ADC_MIN, VALID_ADC_MAX,
    VALID_LIGHT_MIN, VALID_LIGHT_MAX,
)


def _is_finite_number(value):
    """Accept real numeric sensor values, but never booleans."""
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def validate_reading(
    temperature, humidity, soil_moisture,
    soil_raw=None, light_raw=None, light_index=None,
):
    values = {
        "temperature": temperature,
        "humidity": humidity,
        "soil_moisture": soil_moisture,
    }
    for name, value in values.items():
        if not _is_finite_number(value):
            return False, f"{name} must be a finite number"

    if not VALID_TEMP_MIN <= temperature <= VALID_TEMP_MAX:
        return False, f"Temperature outside valid range: {temperature}"
    if not VALID_HUMIDITY_MIN <= humidity <= VALID_HUMIDITY_MAX:
        return False, f"Humidity outside valid range: {humidity}"
    if not VALID_SOIL_MIN <= soil_moisture <= VALID_SOIL_MAX:
        return False, f"Soil moisture index outside valid range: {soil_moisture}"

    for name, value in (("soil_raw", soil_raw), ("light_raw", light_raw)):
        if value is not None and (
            not isinstance(value, int) or isinstance(value, bool)
            or not VALID_ADC_MIN <= value <= VALID_ADC_MAX
        ):
            return False, f"{name} outside ADC range: {value}"

    if light_index is not None and (
        not isinstance(light_index, int) or isinstance(light_index, bool)
        or not VALID_LIGHT_MIN <= light_index <= VALID_LIGHT_MAX
    ):
        return False, f"Light index outside valid range: {light_index}"

    return True, None
