#include <DHT.h>

/*
============================================================
                    DEMETER v0.1
             Environmental Intelligence System
============================================================

Hardware:
    Arduino UNO R3
    DHT11
    Capacitive Soil Moisture Sensor

Connections:
    DHT11 DATA  -> D2
    DHT11 VCC   -> 5V
    DHT11 GND   -> GND

    Soil AOUT  -> A0
    Soil VCC   -> 5V
    Soil GND   -> GND

Serial:
    9600 baud

Output:
    JSON

Example:
{
  "temperature":32.1,
  "humidity":47.0,
  "soil_raw":358,
  "soil_moisture":50,
  "soil_condition":"MOIST"
}

============================================================
*/


// ============================================================
// 1. DHT11 CONFIGURATION
// ============================================================

#define DHT_PIN 2
#define DHT_TYPE DHT11

DHT dht(DHT_PIN, DHT_TYPE);


// ============================================================
// 2. SOIL SENSOR CONFIGURATION
// ============================================================

#define SOIL_PIN A0


/*
Our experimentally observed calibration range:

DRY-ISH  ≈ 429
WET      ≈ 207

Higher raw value = drier
Lower raw value  = wetter
*/


#define SOIL_DRY_REFERENCE 429
#define SOIL_WET_REFERENCE 207


// Number of readings used for averaging
#define SOIL_SAMPLE_COUNT 10


// ============================================================
// 3. READING INTERVAL
// ============================================================

#define READ_INTERVAL 2000


// ============================================================
// 4. READ SOIL SENSOR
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
// 5. CONVERT RAW VALUE → MOISTURE %
// ============================================================

int calculateMoisture(int raw)
{
    /*
    --------------------------------------------------------
    Experimental calibration curve

    Raw ADC        Approximate moisture %
    --------------------------------------------------------
    429            0%
    420            5%
    415            10%
    373            30%
    353            40%
    335            50%
    294            70%
    207            100%
    --------------------------------------------------------

    These values represent a relative soil-moisture index,
    NOT laboratory-measured volumetric water content.
    --------------------------------------------------------
    */


    // --------------------------------------------------------
    // DRY END
    // --------------------------------------------------------

    if (raw >= 429)
    {
        return 0;
    }


    // --------------------------------------------------------
    // 420 → 429
    // --------------------------------------------------------

    if (raw >= 420)
    {
        return map(raw, 429, 420, 0, 5);
    }


    // --------------------------------------------------------
    // 415 → 420
    // --------------------------------------------------------

    if (raw >= 415)
    {
        return map(raw, 420, 415, 5, 10);
    }


    // --------------------------------------------------------
    // 373 → 415
    // --------------------------------------------------------

    if (raw >= 373)
    {
        return map(raw, 415, 373, 10, 30);
    }


    // --------------------------------------------------------
    // 353 → 373
    // --------------------------------------------------------

    if (raw >= 353)
    {
        return map(raw, 373, 353, 30, 40);
    }


    // --------------------------------------------------------
    // 335 → 353
    // --------------------------------------------------------

    if (raw >= 335)
    {
        return map(raw, 353, 335, 40, 50);
    }


    // --------------------------------------------------------
    // 294 → 335
    // --------------------------------------------------------

    if (raw >= 294)
    {
        return map(raw, 335, 294, 50, 70);
    }


    // --------------------------------------------------------
    // 207 → 294
    // --------------------------------------------------------

    if (raw >= 207)
    {
        return map(raw, 294, 207, 70, 100);
    }


    // --------------------------------------------------------
    // BELOW WET REFERENCE
    // --------------------------------------------------------

    return 100;
}


// ============================================================
// 6. DETERMINE SOIL CONDITION
// ============================================================

String getSoilCondition(int moisture)
{
    if (moisture <= 15)
    {
        return "DRY";
    }

    else if (moisture <= 35)
    {
        return "DRYISH";
    }

    else if (moisture <= 70)
    {
        return "MOIST";
    }

    else
    {
        return "WET";
    }
}


// ============================================================
// 7. SETUP
// ============================================================

void setup()
{
    Serial.begin(9600);

    dht.begin();

    delay(2000);
}


// ============================================================
// 8. MAIN LOOP
// ============================================================

void loop()
{
    // --------------------------------------------------------
    // READ TEMPERATURE
    // --------------------------------------------------------

    float temperature = dht.readTemperature();


    // --------------------------------------------------------
    // READ HUMIDITY
    // --------------------------------------------------------

    float humidity = dht.readHumidity();


    // --------------------------------------------------------
    // CHECK DHT11
    // --------------------------------------------------------

    if (isnan(temperature) || isnan(humidity))
    {
        Serial.println(
            "{\"error\":\"DHT11 read failed\"}"
        );

        delay(READ_INTERVAL);

        return;
    }


    // --------------------------------------------------------
    // READ SOIL
    // --------------------------------------------------------

    int soilRaw = readSoilSensor();


    // --------------------------------------------------------
    // CALCULATE MOISTURE
    // --------------------------------------------------------

    int soilMoisture =
        calculateMoisture(soilRaw);


    // --------------------------------------------------------
    // DETERMINE CONDITION
    // --------------------------------------------------------

    String soilCondition =
        getSoilCondition(soilMoisture);


    // ========================================================
    // SEND JSON
    // ========================================================

    Serial.print("{");


    // Temperature
    Serial.print("\"temperature\":");
    Serial.print(temperature, 1);


    Serial.print(",");


    // Humidity
    Serial.print("\"humidity\":");
    Serial.print(humidity, 1);


    Serial.print(",");


    // Raw ADC
    Serial.print("\"soil_raw\":");
    Serial.print(soilRaw);


    Serial.print(",");


    // Moisture percentage
    Serial.print("\"soil_moisture\":");
    Serial.print(soilMoisture);


    Serial.print(",");


    // Condition
    Serial.print("\"soil_condition\":\"");
    Serial.print(soilCondition);
    Serial.print("\"");


    Serial.println("}");


    // --------------------------------------------------------
    // WAIT
    // --------------------------------------------------------

    delay(READ_INTERVAL);
}