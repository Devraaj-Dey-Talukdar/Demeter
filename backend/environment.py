"""Deterministic environmental classification and conservative AI prompt."""

def analyze_environment(
    temperature,
    humidity,
    soil_moisture,
    light_index
):
    # --------------------------------------------------------
    # Temperature status
    # --------------------------------------------------------

    if temperature >= 35:
        temp_status = "HIGH"
    elif temperature >= 30:
        temp_status = "ELEVATED"
    elif temperature < 15:
        temp_status = "LOW"
    else:
        temp_status = "NORMAL"

    # --------------------------------------------------------
    # Humidity status
    # --------------------------------------------------------

    if humidity >= 80:
        hum_status = "VERY HIGH"
    elif humidity >= 60:
        hum_status = "HIGH"
    elif humidity < 30:
        hum_status = "LOW"
    else:
        hum_status = "NORMAL"

    # --------------------------------------------------------
    # Soil status
    # Must remain consistent with Arduino classification.
    # --------------------------------------------------------

    if soil_moisture <= 15:
        soil_status = "DRY"
    elif soil_moisture <= 35:
        soil_status = "DRYISH"
    elif soil_moisture <= 70:
        soil_status = "MOIST"
    else:
        soil_status = "WET"

    # --------------------------------------------------------
    # Light status
    #
    # light_index:
    # 0   = darkest tested condition
    # 100 = brightest tested condition
    #
    # This is a relative index, not lux.
    # --------------------------------------------------------

    if light_index <= 20:
        light_status = "DARK"
    elif light_index <= 40:
        light_status = "DIM"
    elif light_index <= 70:
        light_status = "MODERATE"
    else:
        light_status = "BRIGHT"

    # --------------------------------------------------------
    # Overall status
    #
    # Light is intentionally not included as a direct
    # CONCERNING/ELEVATED trigger yet.
    #
    # Light interpretation depends heavily on:
    # crop, plant type, time of day, shade requirements,
    # season, and sensor placement.
    # --------------------------------------------------------

    if (
        temperature >= 35
        or humidity >= 80
        or soil_moisture <= 15
    ):
        overall = "CONCERNING"

    elif (
        temperature >= 30
        or humidity >= 60
        or soil_moisture <= 35
    ):
        overall = "ELEVATED"

    else:
        overall = "NORMAL"

    return {
        "temperature": temperature,
        "humidity": humidity,
        "soil_moisture": soil_moisture,
        "light_index": light_index,

        "temperature_status": temp_status,
        "humidity_status": hum_status,
        "soil_status": soil_status,
        "light_status": light_status,

        "overall_status": overall
    }


def build_ai_prompt(env):
    return f"""
You are Demeter, an environmental intelligence system.

Your task is to interpret validated environmental sensor data
and explain it clearly.

Python has already validated the readings and calculated their
classifications. Treat the supplied measurements,
classifications, and overall status as the source of truth.

CURRENT SENSOR DATA:

- Ambient temperature: {env['temperature']} °C
- Temperature status: {env['temperature_status']}

- Relative humidity: {env['humidity']} %
- Humidity status: {env['humidity_status']}

- Demeter soil moisture index: {env['soil_moisture']}
- Soil condition: {env['soil_status']}

- Demeter light index: {env['light_index']}
- Light condition: {env['light_status']}

- Overall status: {env['overall_status']}


IMPORTANT CONTEXT:

The soil value is a relative Demeter Soil Moisture Index
produced by a calibrated capacitive sensor.

It is not laboratory-measured volumetric water content and
must not be treated as a universal soil-water percentage.

The light value is a relative Demeter Light Index produced
by an LDR sensor.

It is not a lux measurement, PAR measurement, or PPFD
measurement. It represents brightness relative to the
current calibration references.

The light classification depends on sensor placement,
orientation, time of day, shading, and the calibration setup.


YOUR TASK:

Provide:

1. Observed facts
   - State only what the supplied measurements and
     classifications actually show.

2. Interpretation
   - Explain what the readings may indicate.
   - Use cautious language when crop type, plant type,
     soil type, drainage, recent rainfall, recent watering,
     time of day, and light requirements are unknown.

3. Practical recommendations
   - Give one or two reasonable next steps.
   - Recommend monitoring or checking the environment
     when certainty is limited.

4. Limitations
   - Briefly mention important missing context.


STRICT RULES:

- Do not invent, modify, or contradict any supplied measurement.
- Do not contradict the Python classifications.
- Do not recalculate the soil moisture index.
- Do not recalculate the light index.
- Do not call the soil index actual volumetric water content.
- Do not call the light index lux, PAR, or PPFD.
- Do not diagnose plant diseases from these readings alone.
- Do not claim that a plant is dying, dehydrated, overwatered,
  or suffering from root rot without sufficient evidence.
- Do not prescribe an exact amount of water without crop,
  soil, container, and drainage information.
- Do not assume that WET soil is automatically unhealthy.
- Do not assume that MOIST soil is automatically ideal
  for every crop.
- Do not assume that BRIGHT light is ideal for every crop.
- Do not assume that DARK light is harmful for every crop.
- Do not infer plant stress from these readings alone.
- Clearly distinguish observed facts from possible concerns.
- If the data is insufficient to make a strong conclusion,
  say so.
- Keep the response concise and under 150 words.
- Use plain, understandable language.
- Do not use "saturated" unless saturation has been
  independently established.
- Do not use "waterlogged" unless waterlogging is directly
  observed or independently established.
- Do not diagnose fungal disease.
- Only discuss humidity-related fungal risk when
  humidity_status is VERY HIGH.
- If humidity_status is NORMAL, do not mention fungal growth,
  fungal risk, or fungal disease.
- High temperature alone must not be connected to fungal growth.
- For HIGH temperature, discuss possible increased evaporation
  or evapotranspiration, not increased moisture retention.
- Do not introduce environmental factors that are not supplied,
  such as wind, evaporation rate, or plant water demand.
- Recommendations must remain limited to monitoring readings,
  checking recent rainfall or irrigation, checking drainage,
  and checking light exposure when relevant.
- Do not claim that the light level is suitable or optimal
  for a crop without crop-specific information.
- Do not claim that the soil moisture is adequate, sufficient,
  or optimal without crop-specific information.


RESPONSE FORMAT:

Observed:
...

Interpretation:
...

Recommendation:
...

Limitations:
...
"""
