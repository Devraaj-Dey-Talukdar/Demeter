/*
============================================================
                    DEMETER v0.2
          Environmental Intelligence System
============================================================

Hardware:
    Arduino UNO R3
    DHT11
    Capacitive Soil Moisture Sensor
    LDR Module

Connections:
    DHT11 DATA  -> D2
    DHT11 VCC   -> 5V
    DHT11 GND   -> GND

    Soil AOUT  -> A0
    Soil VCC  -> 5V
    Soil GND  -> GND

    LDR AO     -> A1
    LDR VCC   -> 5V
    LDR GND   -> GND
    LDR DO    -> Not connected

Serial:
    9600 baud

Output:
    JSON

Important:
    light_index is a relative brightness index.
    It is NOT a lux measurement.

============================================================
*/


#include <DHT.h>


// ============================================================
// 1. PIN CONFIGURATION
// ============================================================

#define DHT_PIN 2
#define DHT_TYPE DHT11

#define SOIL_PIN A0
#define LDR_PIN A1

DHT dht(DHT_PIN, DHT_TYPE);


// ============================================================
// 2. SOIL CALIBRATION
// ============================================================

#define SOIL_DRY_REFERENCE 429
#define SOIL_WET_REFERENCE 207

#define SOIL_SAMPLE_COUNT 10


// ============================================================
// 3. LDR CALIBRATION
// ============================================================

/*
    Your measured calibration:

    Darkest tested condition:
        LDR covered with black T-shirt
        Raw ≈ 1023

    Brightest tested condition:
        Sensor directed toward the window
        Two phone flashlights pointed at it
        Raw ≈ 143

    Your circuit behaves inversely:

        Higher raw value → darker
        Lower raw value  → brighter
*/

#define LDR_DARK_REFERENCE 1023
#define LDR_BRIGHT_REFERENCE 143

#define LDR_SAMPLE_COUNT 10


// ============================================================
// 4. TIMING
// ============================================================

#define READ_INTERVAL 2000


// ============================================================
// 5. READ SOIL SENSOR
// ============================================================

int readSoilSensor()
{
    long total = 0;

    for (int i = 0; i < SOIL_SAMPLE_COUNT; i++)
    {
        total += analogRead(SOIL_PIN);
        delay(20);
    }

    return total / SOIL_SAMPLE_COUNT;
}


// ============================================================
// 6. CALCULATE SOIL MOISTURE INDEX
// ============================================================

int calculateMoisture(int raw)
{
    /*
    Experimental calibration curve

    Raw ADC        Approximate moisture index
    --------------------------------------------------------
    429            0
    420            5
    415            10
    373            30
    353            40
    335            50
    294            70
    207            100

    This is a relative soil-moisture index,
    not scientifically measured volumetric water content.
    */

    if (raw >= 429)
        return 0;

    if (raw >= 420)
        return map(raw, 429, 420, 0, 5);

    if (raw >= 415)
        return map(raw, 420, 415, 5, 10);

    if (raw >= 373)
        return map(raw, 415, 373, 10, 30);

    if (raw >= 353)
        return map(raw, 373, 353, 30, 40);

    if (raw >= 335)
        return map(raw, 353, 335, 40, 50);

    if (raw >= 294)
        return map(raw, 335, 294, 50, 70);

    if (raw >= 207)
        return map(raw, 294, 207, 70, 100);

    return 100;
}


// ============================================================
// 7. DETERMINE SOIL CONDITION
// ============================================================

String getSoilCondition(int moisture)
{
    if (moisture <= 15)
        return "DRY";

    else if (moisture <= 35)
        return "DRYISH";

    else if (moisture <= 70)
        return "MOIST";

    else
        return "WET";
}


// ============================================================
// 8. READ LDR
// ============================================================

int readLDR()
{
    long total = 0;

    for (int i = 0; i < LDR_SAMPLE_COUNT; i++)
    {
        total += analogRead(LDR_PIN);
        delay(10);
    }

    return total / LDR_SAMPLE_COUNT;
}


// ============================================================
// 9. CALCULATE RELATIVE LIGHT INDEX
// ============================================================

int calculateLightIndex(int raw)
{
    /*
        Dark reference  = 1023 → index 0
        Bright reference = 143 → index 100

        Because the circuit is inverse, the map input
        range is intentionally written as 1023 to 143.
    */

    int lightIndex = map(
        raw,
        LDR_DARK_REFERENCE,
        LDR_BRIGHT_REFERENCE,
        0,
        100
    );

    lightIndex = constrain(lightIndex, 0, 100);

    return lightIndex;
}


// ============================================================
// 10. DETERMINE LIGHT CONDITION
// ============================================================

String getLightCondition(int lightIndex)
{
    if (lightIndex <= 20)
        return "DARK";

    else if (lightIndex <= 40)
        return "DIM";

    else if (lightIndex <= 70)
        return "MODERATE";

    else
        return "BRIGHT";
}


// ============================================================
// 11. SETUP
// ============================================================

void setup()
{
    Serial.begin(9600);

    dht.begin();

    delay(2000);
}


// ============================================================
// 12. MAIN LOOP
// ============================================================

void loop()
{
    // --------------------------------------------------------
    // Read DHT11
    // --------------------------------------------------------

    float temperature = dht.readTemperature();
    float humidity = dht.readHumidity();

    if (isnan(temperature) || isnan(humidity))
    {
        Serial.println("{\"error\":\"DHT11 read failed\"}");

        delay(READ_INTERVAL);

        return;
    }


    // --------------------------------------------------------
    // Read soil sensor
    // --------------------------------------------------------

    int soilRaw = readSoilSensor();

    int soilMoisture = calculateMoisture(soilRaw);

    String soilCondition = getSoilCondition(soilMoisture);


    // --------------------------------------------------------
    // Read LDR
    // --------------------------------------------------------

    int lightRaw = readLDR();

    int lightIndex = calculateLightIndex(lightRaw);

    String lightCondition = getLightCondition(lightIndex);


    // --------------------------------------------------------
    // Send JSON
    // --------------------------------------------------------

    Serial.print("{");

    Serial.print("\"temperature\":");
    Serial.print(temperature, 1);

    Serial.print(",");

    Serial.print("\"humidity\":");
    Serial.print(humidity, 1);

    Serial.print(",");

    Serial.print("\"soil_raw\":");
    Serial.print(soilRaw);

    Serial.print(",");

    Serial.print("\"soil_moisture\":");
    Serial.print(soilMoisture);

    Serial.print(",");

    Serial.print("\"soil_condition\":\"");
    Serial.print(soilCondition);
    Serial.print("\"");

    Serial.print(",");

    Serial.print("\"light_raw\":");
    Serial.print(lightRaw);

    Serial.print(",");

    Serial.print("\"light_index\":");
    Serial.print(lightIndex);

    Serial.print(",");

    Serial.print("\"light_condition\":\"");
    Serial.print(lightCondition);
    Serial.print("\"");

    Serial.println("}");

    delay(READ_INTERVAL);
}