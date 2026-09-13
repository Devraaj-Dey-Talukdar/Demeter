# DEMETER v0.2

### Environmental Monitoring and AI-Assisted Agricultural Intelligence System

Demeter is a modular, low-cost environmental monitoring system designed to collect and interpret environmental conditions relevant to agriculture and plant growth.

The system combines an Arduino-based sensor layer, Python data processing, SQLite storage, and an AI analysis layer to provide real-time environmental insights and practical recommendations.

---

## Current Version

**Version:** v0.2  
**Status:** Working prototype  
**Platform:** Arduino UNO + Python + SQLite + Ollama/Gemma  
**Communication:** USB Serial at 9600 baud

---

## Features

- Real-time temperature and humidity monitoring
- Capacitive soil-moisture measurement
- Relative light-intensity measurement using an LDR
- Sensor-data averaging and normalization
- Environmental condition classification
- Structured JSON communication between Arduino and Python
- SQLite-based historical data storage
- AI-assisted environmental interpretation
- Automatic handling of invalid sensor readings
- Configurable monitoring interval and AI cooldown
- Modular architecture for future sensor expansion

---

## Hardware Components

### Main Controller

- Arduino UNO R3

### Sensors

- DHT11 temperature and humidity sensor
- Capacitive soil-moisture sensor
- LDR light sensor module

### Planned Sensor

- DS18B20 waterproof temperature probe

The DS18B20 is not included in the current v0.2 implementation.

---

## Hardware Connections

### DHT11 — 3-Pin Module

| DHT11 Pin | Arduino |
|---|---|
| VCC / `+` | 5V |
| DATA / `S` | D2 |
| GND / `-` | GND |

The current 3-pin DHT11 module includes its pull-up circuitry, so no external resistor is used.

> A bare 4-pin DHT11 generally requires an external pull-up resistor between DATA and VCC. The 3-pin module used in this version already provides that circuitry.

### Capacitive Soil-Moisture Sensor

| Sensor Pin | Arduino |
|---|---|
| VCC | 5V |
| GND | GND |
| AOUT | A0 |

### LDR Module

| LDR Pin | Arduino |
|---|---|
| VCC | 5V |
| GND | GND |
| AO | A1 |
| DO | Not connected |

---

## System Architecture

```text
DHT11
Soil-Moisture Sensor
LDR Module
       │
       ▼
Arduino UNO
       │
       │ USB Serial / JSON
       ▼
Python Serial Reader
       │
       ▼
Data Validation
       │
       ▼
Environmental Classification
       │
       ├──────────────► SQLite Database
       │
       ▼
AI Analysis using Ollama/Gemma
       │
       ▼
Environmental Recommendations
