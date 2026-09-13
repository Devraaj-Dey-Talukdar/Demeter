import time
import sys
from datetime import datetime
import requests

from config import POLL_INTERVAL, OLLAMA_URL, OLLAMA_MODEL, AI_COOLDOWN
from serial_reader import connect_arduino, read_sensor_data
from validator import validate_reading
from database import init_database, save_reading


# ============================================================
# ENVIRONMENT ANALYSIS
# ============================================================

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


# ============================================================
# AI PROMPT
# ============================================================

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


# ============================================================
# CALL LOCAL AI
# ============================================================

def call_ai(prompt):
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": 0.1,
                    "num_predict": 300
                }
            },
            timeout=180
        )

        if response.status_code != 200:
            return (
                f"[ERROR] Ollama returned HTTP status "
                f"{response.status_code}"
            )

        result = response.json()

        ai_response = result.get("response", "")

        if not isinstance(ai_response, str) or not ai_response.strip():
            return "[ERROR] Ollama returned an empty response."

        return ai_response.strip()

    except requests.exceptions.ConnectionError:
        return "[ERROR] Ollama is not running. Start Ollama first."

    except requests.exceptions.Timeout:
        return "[ERROR] Ollama request timed out."

    except ValueError:
        return "[ERROR] Ollama returned invalid JSON."

    except Exception as e:
        return f"[ERROR] AI request failed: {e}"


# ============================================================
# MONITOR LOOP
# ============================================================

def run_monitor():
    print("=" * 70)
    print("          DEMETER v0.2 - Environmental Monitor")
    print("=" * 70)
    print(
        f"Port: COM9 | Poll: {POLL_INTERVAL}s | "
        f"AI cooldown: {AI_COOLDOWN}s"
    )
    print("Press Ctrl+C to stop")
    print("=" * 70)

    init_database()

    ser = connect_arduino()

    if not ser:
        print("[FATAL] Cannot connect to Arduino. Check COM9.")
        sys.exit(1)

    last_status = None
    last_ai_time = 0
    first_reading = True
    error_count = 0

    try:
        while True:
            ts = datetime.now().strftime("%H:%M:%S")

            data = read_sensor_data(ser)

            if data is None:
                error_count += 1

                print(
                    f"[{ts}] [WARN] Read failed "
                    f"({error_count}/5)"
                )

                if error_count >= 5:
                    print("[FATAL] Too many errors. Stopping.")
                    break

                time.sleep(POLL_INTERVAL)
                continue

            error_count = 0

            # ------------------------------------------------
            # Validate basic environmental readings
            # ------------------------------------------------

            valid, err = validate_reading(
                data["temperature"],
                data["humidity"],
                data["soil_moisture"]
            )

            if not valid:
                print(f"[{ts}] [INVALID] {err}")
                time.sleep(POLL_INTERVAL)
                continue

            # ------------------------------------------------
            # Read LDR values
            # ------------------------------------------------

            light_raw = data.get("light_raw")
            light_index = data.get("light_index")
            light_condition_from_arduino = data.get(
                "light_condition"
            )

            if light_raw is None or light_index is None:
                print(
                    f"[{ts}] [INVALID] Missing LDR fields "
                    f"from Arduino JSON."
                )

                time.sleep(POLL_INTERVAL)
                continue

            # ------------------------------------------------
            # Validate light range
            # ------------------------------------------------

            if not isinstance(light_raw, (int, float)):
                print(
                    f"[{ts}] [INVALID] light_raw is not numeric."
                )

                time.sleep(POLL_INTERVAL)
                continue

            if not isinstance(light_index, (int, float)):
                print(
                    f"[{ts}] [INVALID] light_index is not numeric."
                )

                time.sleep(POLL_INTERVAL)
                continue

            if light_raw < 0 or light_raw > 1023:
                print(
                    f"[{ts}] [INVALID] light_raw outside ADC range: "
                    f"{light_raw}"
                )

                time.sleep(POLL_INTERVAL)
                continue

            if light_index < 0 or light_index > 100:
                print(
                    f"[{ts}] [INVALID] light_index outside range: "
                    f"{light_index}"
                )

                time.sleep(POLL_INTERVAL)
                continue

            # ------------------------------------------------
            # Analyze environment
            # ------------------------------------------------

            env = analyze_environment(
                data["temperature"],
                data["humidity"],
                data["soil_moisture"],
                light_index
            )

            # ------------------------------------------------
            # Display readings
            # ------------------------------------------------

            print(
                f"[{ts}] "
                f"{env['temperature']:.1f}C "
                f"({env['temperature_status']}) | "
                f"{env['humidity']:.1f}% "
                f"({env['humidity_status']}) | "
                f"Soil Index: {env['soil_moisture']} "
                f"({env['soil_status']}) | "
                f"Light Raw: {light_raw} | "
                f"Light Index: {env['light_index']} "
                f"({env['light_status']}) | "
                f"Overall: {env['overall_status']}"
            )

            # ------------------------------------------------
            # Event-driven AI
            # ------------------------------------------------

            current_time = time.time()
            ai_triggered = False
            ai_response = None

            if first_reading:
                ai_triggered = True
                first_reading = False

                print(
                    f"[{ts}] [AI] First reading analysis..."
                )

            elif env["overall_status"] != last_status:
                if current_time - last_ai_time >= AI_COOLDOWN:
                    ai_triggered = True

                    print(
                        f"[{ts}] [AI] Status changed: "
                        f"{last_status} -> "
                        f"{env['overall_status']}"
                    )

                else:
                    cooldown_left = int(
                        AI_COOLDOWN
                        - (current_time - last_ai_time)
                    )

                    print(
                        f"[{ts}] [AI SKIP] Cooldown: "
                        f"{cooldown_left}s left"
                    )

            if ai_triggered:
                prompt = build_ai_prompt(env)

                ai_response = call_ai(prompt)

                last_ai_time = current_time

                print(f"[{ts}] [AI] {'=' * 50}")
                print(ai_response)
                print(f"[{ts}] [AI] {'=' * 50}")

            last_status = env["overall_status"]

            # ------------------------------------------------
            # Save to database
            # ------------------------------------------------

            save_reading(
                data["temperature"],
                data["humidity"],
                data["soil_raw"],
                data["soil_moisture"],
                env["temperature_status"],
                env["humidity_status"],
                env["soil_status"],
                env["overall_status"],
                ai_triggered,
                ai_response,

                # New v0.2 light fields
                light_raw,
                light_index,
                env["light_status"]
            )

            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:
        print("\n[OK] Stopped by user.")

    finally:
        ser.close()
        print("[OK] Disconnected.")


if __name__ == "__main__":
    run_monitor()