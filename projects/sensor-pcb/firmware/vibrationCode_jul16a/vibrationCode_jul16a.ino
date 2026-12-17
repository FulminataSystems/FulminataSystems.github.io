#include "arduino_secrets.h"
#include "thingProperties.h"       // Your cloud properties
#include "Arduino_LED_Matrix.h"    // Built-in LED matrix library

// ------------------------------
// Pin assignments and variables
// ------------------------------
const int sensorPin = 2;
const int greenLED = 12;
const int redLED = 13;

bool generatorState = false;
int highCount = 0;
int lowCount = 0;

bool generatorStateOff = false;
int highCountOff = 0;
int lowCountOff = 0;

const int requiredHighs = 5;
const int requiredLows = 5;

const int checkInterval = 3000;
unsigned long lastCheckTime = 0;

ArduinoLEDMatrix matrix;

// ------------------------------
// Matrix frames: top half lit (ON) and full lit (OFF)
// ------------------------------
const uint32_t ON_FRAME[8] = {
  0xFF, // Row 0 - all LEDs ON
  0xFF, // Row 1
  0xFF, // Row 2
  0xFF, // Row 3
  0x00, // Row 4 - all LEDs OFF
  0x00, // Row 5
  0x00, // Row 6
  0x00  // Row 7
};

const uint32_t OFF_FRAME[8] = {
  0xFF, // Row 0 - all LEDs ON
  0xFF, // Row 1
  0xFF, // Row 2
  0xFF, // Row 3
  0xFF, // Row 4
  0xFF, // Row 5
  0xFF, // Row 6
  0xFF  // Row 7
};

// ------------------------------
// Setup Function
// ------------------------------
void setup() {
  Serial.begin(9600);
  delay(1500);

  pinMode(sensorPin, INPUT);
  pinMode(greenLED, OUTPUT);
  pinMode(redLED, OUTPUT);

  digitalWrite(greenLED, LOW);
  digitalWrite(redLED, HIGH);

  initProperties();
  ArduinoCloud.begin(ArduinoIoTPreferredConnection);

  matrix.begin();
  matrix.loadFrame(OFF_FRAME);  // Start with OFF display

  Serial.println("System ready. Waiting for stable vibration detection...");
}

// ------------------------------
// Loop Function
// ------------------------------
void loop() {
  ArduinoCloud.update();

  unsigned long currentTime = millis();

  if (currentTime - lastCheckTime >= checkInterval) {
    lastCheckTime = currentTime;

    int sensorValue = digitalRead(sensorPin);

    Serial.print("Sensor: ");
    Serial.print(sensorValue);
    Serial.print(" | HighCount: ");
    Serial.print(highCount);
    Serial.print(" | LowCount: ");
    Serial.print(lowCount);
    Serial.print(" | Vibration ON State: ");
    Serial.print(generatorState);
    Serial.print(" | Vibration OFF State: ");
    Serial.println(generatorStateOff);

    // VIBRATION ON Detection
    if (sensorValue == HIGH) {
      highCount++;
      lowCount = 0;

      if (!generatorState && highCount >= requiredHighs) {
        generatorState = true;
        vibration = true;
        Serial.println("✅ VIBRATION DETECTED (ON)");
        matrix.loadFrame(ON_FRAME);
      }
    } else {
      lowCount++;
      highCount = 0;

      if (generatorState && lowCount >= requiredLows) {
        generatorState = false;
        vibration = false;
        Serial.println("🛑 VIBRATION STOPPED (OFF)");
        matrix.loadFrame(OFF_FRAME);
      }
    }

    // VIBRATION OFF extended detection
    if (sensorValue == LOW) {
      highCountOff++;
      lowCountOff = 0;

      if (!generatorStateOff && highCountOff >= requiredHighs) {
        generatorStateOff = true;
        vibrationOff = true;
        Serial.println("✅ VIBRATION OFF DETECTED (ON)");
      }
    } else {
      lowCountOff++;
      highCountOff = 0;

      if (generatorStateOff && lowCountOff >= requiredLows) {
        generatorStateOff = false;
        vibrationOff = false;
        Serial.println("🛑 VIBRATION OFF DETECTED (OFF)");
      }
    }

    // Update green/red LEDs
    digitalWrite(greenLED, generatorState);
    digitalWrite(redLED, !generatorState);
  }
}
