#include <Arduino.h>
#include <EEPROM.h>
#include <BluetoothSerial.h>

// Function declarations
void updateRelay();
void saveState();
void printMessage(String msg, bool toSerial);
void processCommand(char cmd, bool isSerial);

#define RELAY_PIN 13
#define LED_PIN 2
#define EEPROM_ADDR 0

BluetoothSerial SerialBT;
bool relayState = false;

void setup() {
  Serial.begin(115200);
  delay(2000);

  // Wait for serial to be ready
  while (!Serial) {
    delay(10);
  }
  delay(500);

  Serial.println("\n\nStarting Bluetooth initialization...");

  if (SerialBT.begin("ESP32_Relay")) {
    Serial.println("Bluetooth STARTED successfully");
    Serial.println("Device name: ESP32_Relay");
  } else {
    Serial.println("ERROR: Bluetooth FAILED to start");
  }

  EEPROM.begin(512);
  Serial.println("EEPROM initialized");

  pinMode(RELAY_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  Serial.println("Pins initialized");

  relayState = EEPROM.read(EEPROM_ADDR);
  updateRelay();

  Serial.println("\n\n========== RELAY CONTROL ==========");
  Serial.println("Send via Serial Monitor or Bluetooth Terminal:");
  Serial.println("  '1' = Turn relay ON");
  Serial.println("  '0' = Turn relay OFF");
  Serial.println("  'S' = Show current state");
  Serial.println("Current State: " + String(relayState ? "ON" : "OFF"));
  Serial.println("====================================\n");
  Serial.println("Waiting for commands...\n");
}

void loop() {
  if (Serial.available()) {
    char cmd = Serial.read();
    if (cmd != '\n' && cmd != '\r') {
      processCommand(cmd, true);
    }
  }

  if (SerialBT.available()) {
    char cmd = SerialBT.read();
    if (cmd != '\n' && cmd != '\r') {
      processCommand(cmd, false);
    }
  }

  delay(100);
}

void processCommand(char cmd, bool isSerial) {
  String source = isSerial ? "[SERIAL]" : "[BT]";

  if (cmd == '1') {
    relayState = true;
    updateRelay();
    saveState();
    printMessage(source + " Relay ON", isSerial);
  }
  else if (cmd == '0') {
    relayState = false;
    updateRelay();
    saveState();
    printMessage(source + " Relay OFF", isSerial);
  }
  else if (cmd == 'S' || cmd == 's') {
    String status = "Status: " + String(relayState ? "ON" : "OFF");
    printMessage(status, isSerial);
  }
}

void updateRelay() {
  digitalWrite(RELAY_PIN, relayState ? HIGH : LOW);
  digitalWrite(LED_PIN, relayState ? HIGH : LOW);
}

void saveState() {
  EEPROM.write(EEPROM_ADDR, relayState);
  EEPROM.commit();
  printMessage("State saved to EEPROM", true);
}

void printMessage(String msg, bool toSerial) {
  if (toSerial) {
    Serial.println(msg);
  }
  SerialBT.println(msg);
}
