from config import VALID_TEMP_MIN, VALID_TEMP_MAX
from config import VALID_HUMIDITY_MIN, VALID_HUMIDITY_MAX
from config import VALID_SOIL_MIN, VALID_SOIL_MAX
import math


def validate_reading(temperature, humidity, soil_moisture):
    if temperature < VALID_TEMP_MIN:
        return False, f"Temp too low: {temperature}"
    if temperature > VALID_TEMP_MAX:
        return False, f"Temp too high: {temperature}"
    if humidity < VALID_HUMIDITY_MIN:
        return False, f"Humidity too low: {humidity}"
    if humidity > VALID_HUMIDITY_MAX:
        return False, f"Humidity too high: {humidity}"
    if soil_moisture < VALID_SOIL_MIN:
        return False, f"Soil too low: {soil_moisture}"
    if soil_moisture > VALID_SOIL_MAX:
        return False, f"Soil too high: {soil_moisture}"
    if math.isnan(temperature) or math.isnan(humidity):
        return False, "NaN value"
    return True, None