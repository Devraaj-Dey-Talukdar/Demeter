# Demeter Field Validation Logbook

Use one copy of this logbook per site or sampling session. Retain raw observations alongside processed data.

> **Prototype limitation:** DSMI and the LDR light index are relative device-specific measurements, not volumetric water content, lux, PAR, or PPFD. Current hardware does not measure pH or NPK.

## 1. Session metadata

| Field | Record |
|---|---|
| Session ID | |
| Date and local time (include timezone) | |
| Site code (avoid personal identifiers) | |
| Operator | |
| Crop / plant context | |
| Soil description and visible condition | |
| Recent rainfall / irrigation | |
| Weather and shade conditions | |
| Device / firmware revision | |
| Sensor labels | |
| Calibration record reference | |

## 2. Pre-deployment checks

- [ ] Inspect cables, connectors, enclosure, and power supply.
- [ ] Confirm firmware and serial-port configuration.
- [ ] Confirm system clock and timestamp timezone.
- [ ] Check the soil probe is clean before sampling.
- [ ] Check the LDR is uncovered; note shade and direct sunlight.
- [ ] Keep the DHT sensor exposed to ambient air.
- [ ] Record sensor replacements or configuration changes.
- [ ] Verify a sample record is received and stored.

| Check | Result | Notes |
|---|---|---|
| Power / connectivity | | |
| Serial JSON stream | | |
| Temperature / humidity | | |
| Soil sensor response | | |
| Light sensor response | | |
| Database persistence | | |

## 3. Sampling procedure

1. Assign a session ID before collecting data.
2. Use a site code rather than a person's name or precise home address.
3. Keep probe depth, orientation, insertion method, and sampling duration consistent.
4. Record irrigation, rainfall, shade, and probe repositioning.
5. Take repeated readings at documented positions; do not select only plausible-looking values.
6. Record interruptions, loose connections, resets, and manual interventions.
7. Preserve raw readings. Never overwrite raw values with rounded or corrected values.

## 4. Observation log

| Timestamp (ISO 8601 with offset) | Sample / position | DSMI | Light index | Temperature (°C) | Relative humidity (%) | Notes |
|---|---|---:|---:|---:|---:|---|
| | | | | | | |
| | | | | | | |
| | | | | | | |

Use the exact field names emitted by the current firmware. Keep units and index definitions with each dataset.

## 5. Data-quality flags

Flag observations affected by malformed serial payloads, non-finite or out-of-range values, repeated identical values, unexpected jumps, duplicated or out-of-order timestamps, or environmental changes that make samples non-comparable.

Retain the original row and record the exclusion reason separately. Do not silently delete questionable observations.

## 6. Calibration and repeatability

- Link the calibration procedure and record its version.
- Record reference materials, water additions, soil type, sample mass or volume, and equilibration time where applicable.
- Do not transfer thresholds between probes or soil types without validation.
- Repeat measurements under the same conditions to estimate within-session variation.
- Recalibrate after sensor replacement, major wiring changes, or unexplained drift.

## 7. Session close-out

| Item | Result / reference |
|---|---|
| Number of attempted samples | |
| Number of valid samples | |
| Number flagged for review | |
| Data file / storage reference | |
| Calibration version | |
| Known limitations | |
| Follow-up action | |

## 8. Interpretation rules

- Report DSMI as a relative prototype index, not volumetric water content.
- Report LDR output as a relative light index, not a photometric measurement.
- Treat AI text as interpretation of recorded inputs, not a laboratory soil report or agronomic diagnosis.
- Do not infer pH, NPK, disease, or nutrient deficiency from uninstalled or unvalidated sensors.
- Separate measured observations, operator notes, and model-generated interpretations.

## 9. Suggested dataset columns

session_id, timestamp, site_code, device_revision, firmware_revision, calibration_id, sample_position, soil_moisture_index, light_index, temperature_c, humidity_percent, quality_flag, quality_note, operator_note

Keep a data dictionary with each export. Document schema changes before combining files from different firmware revisions.
