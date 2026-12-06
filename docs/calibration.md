# Prototype calibration notes

These values are the current prototype's empirical references. They should be rechecked when the sensor, wiring, supply voltage, soil sample, enclosure, or placement changes.

## Capacitive soil moisture sensor

The Arduino sketch uses a piecewise calibration curve with these anchors:

| Raw ADC | Demeter Soil Moisture Index |
|---:|---:|
| 429 | 0 |
| 420 | 5 |
| 415 | 10 |
| 373 | 30 |
| 353 | 40 |
| 335 | 50 |
| 294 | 70 |
| 207 | 100 |

The index is relative to the calibration setup. It is not a universal percentage of volumetric water content.

Current classifications:

- 0–15: `DRY`
- 16–35: `DRYISH`
- 36–70: `MOIST`
- 71–100: `WET`

## LDR relative light index

The current measured references recorded in the sketch are:

- Dark reference: raw ADC 1023 (sensor covered with a black T-shirt).
- Bright reference: raw ADC 143 (sensor pointed toward a window with two phone flashlights).

The circuit is inverse: higher raw ADC means darker conditions. The mapped index is clamped from 0 (dark reference) to 100 (bright reference).

Current classifications:

- 0–20: `DARK`
- 21–40: `DIM`
- 41–70: `MODERATE`
- 71–100: `BRIGHT`

The index is relative brightness, not lux, PAR, or PPFD. For quantitative light measurements, use a calibrated light sensor such as a suitable digital lux sensor and validate its measurement range and placement.

## Environmental status

The current overall status logic in `backend/environment.py` uses temperature, relative humidity and the soil moisture index. Light is classified and displayed, but it is not currently a direct trigger for `ELEVATED` or `CONCERNING`. This avoids making crop-specific assumptions without crop and placement context.
