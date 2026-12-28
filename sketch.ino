
#include <WiFi.h>
#include <HTTPClient.h>
#include <WiFiClientSecure.h>
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <DHT.h>
#include <math.h>

// -----------------------------
// 1. SENSOR CONFIGURATION
// -----------------------------

#define DHTPIN 4
#define DHTTYPE DHT22

#define SDA_PIN 21
#define SCL_PIN 22

// -----------------------------
// 2. WIFI AND THINGSPEAK
// -----------------------------

const char* ssid = "Wokwi-GUEST";
const char* password = "";

String apiKey = "YOUR_API_KEY";

DHT dht(DHTPIN, DHTTYPE);
Adafruit_MPU6050 mpu;

// -----------------------------
// 3. VIBRATION SIMULATION
// -----------------------------

const bool SIMULATE_VIBRATION = true;

// Change this value to test different conditions
float vibrationAmplitude = 0.8;

const int sampleCount = 100;

// -----------------------------
// 4. SETUP
// -----------------------------

void setup() {

    Serial.begin(115200);

    Wire.begin(SDA_PIN, SCL_PIN);
    dht.begin();

    if (!mpu.begin()) {
        Serial.println("MPU6050 not detected!");
        while (1) {
            delay(10);
        }
    }

    WiFi.begin(ssid, password);

    Serial.print("Connecting to WiFi");

    while (WiFi.status() != WL_CONNECTED) {
        delay(500);
        Serial.print(".");
    }

    Serial.println("\nWiFi Connected!");
    Serial.println("Predictive Maintenance Started!");
}

// -----------------------------
// 5. MAIN LOOP
// -----------------------------

void loop() {

    float temperature = dht.readTemperature();

    sensors_event_t accel, gyro, sensorTemp;

    if (isnan(temperature)) {
        Serial.println("Temperature reading failed!");
        delay(20000);
        return;
    }

    float x = 0;
    float y = 0;
    float z = 0;
    float magnitude = 0;

    float sum = 0;
    float sumSquared = 0;

    // -----------------------------
    // 6. COLLECT 100 SAMPLES
    // -----------------------------

    for (int i = 0; i < sampleCount; i++) {

        mpu.getEvent(&accel, &gyro, &sensorTemp);

        x = accel.acceleration.x;
        y = accel.acceleration.y;
        z = accel.acceleration.z;

        magnitude = sqrt(x*x + y*y + z*z);

        float sampleMagnitude = magnitude;

        // Generate controlled vibration for simulation
        if (SIMULATE_VIBRATION) {

            float simulatedSignal =
                vibrationAmplitude *
                sin(2.0 * PI * 5.0 * i / sampleCount);

            sampleMagnitude += simulatedSignal;
        }

        sum += sampleMagnitude;
        sumSquared += sampleMagnitude * sampleMagnitude;

        delay(10);
    }

    // -----------------------------
    // 7. CALCULATE VIBRATION LEVEL
    // -----------------------------

    float mean = sum / sampleCount;

    float variance =
        (sumSquared / sampleCount) - (mean * mean);

    if (variance < 0) {
        variance = 0;
    }

    float vibrationLevel = sqrt(variance);

    // -----------------------------
    // 8. DISPLAY READINGS
    // -----------------------------

    Serial.println("-------------------------");

    Serial.print("Temperature: ");
    Serial.println(temperature);

    Serial.print("Vibration X: ");
    Serial.println(x);

    Serial.print("Vibration Y: ");
    Serial.println(y);

    Serial.print("Vibration Z: ");
    Serial.println(z);

    Serial.print("Acceleration Magnitude: ");
    Serial.println(magnitude);

    Serial.print("Vibration Level: ");
    Serial.println(vibrationLevel);

    if (SIMULATE_VIBRATION) {
        Serial.println("Vibration Source: SOFTWARE SIMULATION");
    }

    // -----------------------------
    // 9. UPLOAD TO THINGSPEAK
    // -----------------------------

    if (WiFi.status() == WL_CONNECTED) {

        WiFiClientSecure client;
        client.setInsecure();

        HTTPClient http;

        String url =
            "https://api.thingspeak.com/update?api_key=" +
            apiKey +
            "&field1=" + String(temperature, 2) +
            "&field2=" + String(x, 2) +
            "&field3=" + String(y, 2) +
            "&field4=" + String(z, 2) +
            "&field5=" + String(vibrationLevel, 4);

        http.setTimeout(15000);
        http.begin(client, url);

        int response = http.GET();

        if (response > 0) {

            Serial.println("HTTP Response: " + String(response));
            Serial.println("ThingSpeak Entry: " + http.getString());

        } else {

            Serial.println(
                "Upload failed: " + http.errorToString(response)
            );
        }

        http.end();

    } else {
        Serial.println("WiFi disconnected!");
    }

    delay(20000);
}
