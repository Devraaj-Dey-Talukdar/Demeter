# Hardware connections — DEMETER v0.2

## Current board

Arduino UNO R3, powered and connected to the monitoring computer over USB. Serial communication is configured for 9600 baud.

## DHT11 3-pin module

| Module marking | Arduino UNO |
|---|---|
| `+` / VCC | 5V |
| `S` / DATA | D2 |
| `-` / GND | GND |

The module shown in the prototype is a 3-pin breakout. Confirm the printed pin markings and module documentation before applying power; physical pin order can differ between manufacturers. Many 3-pin modules include a pull-up resistor on the breakout. Do not assume that every 3-pin board is wired identically.

## Capacitive soil moisture sensor

| Sensor pin | Arduino UNO |
|---|---|
| VCC | 5V |
| GND | GND |
| AOUT | A0 |

## LDR module

| Sensor pin | Arduino UNO |
|---|---|
| VCC | 5V |
| GND | GND |
| AO | A1 |
| DO | Not connected |

All sensor grounds and the Arduino ground must share a common reference. Avoid shorting 5V to GND. Disconnect USB power before changing wiring.
