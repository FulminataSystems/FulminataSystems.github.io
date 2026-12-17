#include <Arduino.h>
#include <WiFi.h>
#include <WiFiClient.h>
#include <WebServer.h>
#include "wifi_startup.h"
#include "tmp1075.h"

// ============================================================
// CONFIGURATION - fill in your credentials here
// Do not commit real credentials to GitHub.
// ============================================================
char ssid[] = "YOUR_SSID_HERE";
char pass[] = "YOUR_PASSWORD_HERE";

// Search term for the HTTP client demo
const char* YOUR_NAME = "Your Name Here";

#define TELNET_PORT 23
#define HTTP_PORT   80

// ============================================================
// Global objects
// ============================================================
WebServer   httpServer(HTTP_PORT);
WiFiServer  telnetServer(TELNET_PORT);
WiFiClient  telnetClient;
IPAddress   myIP;

// ============================================================
// HTTP CLIENT DEMO
// Connects to google.com, searches for YOUR_NAME,
// then dumps the raw HTTP response to the Serial monitor.
// ============================================================
void google_search(const char* name) {
    Serial.println("\n=== Google Search ===");

    WiFiClient client;
    const char* host = "www.google.com";
    const int   port = 80;

    Serial.print("Connecting to ");
    Serial.println(host);

    if (!client.connect(host, port)) {
        Serial.println("Connection to Google failed!");
        return;
    }

    // Build the search query string (spaces become '+')
    String query = String(name);
    query.replace(" ", "+");

    // Send HTTP GET request
    client.print(String("GET /search?q=") + query + " HTTP/1.1\r\n" +
                 "Host: " + host + "\r\n" +
                 "User-Agent: ESP32HTTPClient/1.0\r\n" +
                 "Connection: close\r\n\r\n");

    Serial.println("Request sent. Reading response...\n");

    // Read and print raw response to Serial
    unsigned long timeout = millis();
    while (client.connected() || client.available()) {
        if (client.available()) {
            String line = client.readStringUntil('\n');
            Serial.println(line);
            timeout = millis();
        }
        if (millis() - timeout > 5000) {
            Serial.println("Timeout waiting for data.");
            break;
        }
    }

    client.stop();
    Serial.println("\n=== End of Google Response ===\n");
}

// ============================================================
// HTTP SERVER - serves temperature page at http://<ip>/
// ============================================================
void handle_root() {
    float celsius    = tmp1075_read_celsius();
    float fahrenheit = tmp1075_read_fahrenheit();

    String html = "<!DOCTYPE html><html><head>";
    html += "<meta charset='UTF-8'>";
    html += "<meta http-equiv='refresh' content='5'>";  // auto-refresh every 5s
    html += "<title>ESP32 Temperature</title>";
    html += "<style>"
            "body { font-family: Arial, sans-serif; text-align: center; margin-top: 60px; background:#f4f4f4; }"
            "h1 { color: #333; }"
            ".temp { font-size: 3em; color: #e74c3c; margin: 20px; }"
            ".sub  { font-size: 1.5em; color: #555; }"
            "</style></head><body>";
    html += "<h1>ESP32 TMP1075 Temperature</h1>";
    html += "<div class='temp'>" + String(celsius, 2) + " &deg;C</div>";
    html += "<div class='sub'>"  + String(fahrenheit, 2) + " &deg;F</div>";
    html += "<p style='color:#999;font-size:0.9em'>Auto-refreshes every 5 seconds</p>";
    html += "</body></html>";

    httpServer.send(200, "text/html", html);
}

void handle_data() {
    // Plain text endpoint, useful for phone apps or curl
    float celsius    = tmp1075_read_celsius();
    float fahrenheit = tmp1075_read_fahrenheit();
    String response = "celsius=" + String(celsius, 4) +
                      "&fahrenheit=" + String(fahrenheit, 4);
    httpServer.send(200, "text/plain", response);
}

void handle_not_found() {
    httpServer.send(404, "text/plain", "404: Not found");
}

// ============================================================
// TELNET SERVER - handles one connected client at a time
// Sends temperature readings every 2 seconds
// ============================================================
void telnet_loop() {
    // Accept new connection if no client currently connected
    if (!telnetClient || !telnetClient.connected()) {
        WiFiClient newClient = telnetServer.available();
        if (newClient) {
            if (telnetClient) telnetClient.stop();  // drop old client
            telnetClient = newClient;
            Serial.println("Telnet client connected.");
            telnetClient.println("=== ESP32 TMP1075 Telnet Server ===");
            telnetClient.println("Temperature readings every 2 seconds. Press Ctrl+C to quit.\r\n");
        }
    }

    // If a client is connected, stream temperature data
    if (telnetClient && telnetClient.connected()) {
        float celsius    = tmp1075_read_celsius();
        float fahrenheit = tmp1075_read_fahrenheit();

        telnetClient.print("Temp: ");
        telnetClient.print(celsius, 2);
        telnetClient.print(" C  |  ");
        telnetClient.print(fahrenheit, 2);
        telnetClient.println(" F");
    }
}

// ============================================================
// SETUP
// ============================================================
void setup() {
    Serial.begin(115200);
    delay(1000);
    Serial.println("\n\n===== ESP32 I2C + WiFi Temperature Monitor =====\n");

    // --- Step 1: Connect to WiFi ---
    int status = wifi_startup(ssid, pass, /*verbose=*/true, &myIP, /*tries=*/10);
    if (status != WL_CONNECTED) {
        Serial.println("Could not connect to WiFi. Halting.");
        while (true) delay(1000);
    }

    // --- Step 2: HTTP client demo ---
    google_search(YOUR_NAME);

    // --- Step 3: Initialize TMP1075 sensor ---
    if (!tmp1075_init()) {
        Serial.println("Warning: TMP1075 sensor not found. Check wiring.");
        Serial.println("Continuing anyway, readings will return 0.");
    }

    // --- Step 4: Start HTTP server ---
    httpServer.on("/",      handle_root);
    httpServer.on("/data",  handle_data);   // plain text endpoint
    httpServer.onNotFound(handle_not_found);
    httpServer.begin();
    Serial.print("HTTP server started. Open http://");
    Serial.print(myIP);
    Serial.println("/ in a browser.");

    // --- Step 5: Start Telnet server ---
    telnetServer.begin();
    telnetServer.setNoDelay(true);
    Serial.print("Telnet server started. Connect with:  telnet ");
    Serial.print(myIP);
    Serial.println(" 23");

    Serial.println("\n=== Setup complete. Entering loop. ===\n");
}

// ============================================================
// LOOP
// ============================================================
unsigned long lastPrintTime   = 0;
unsigned long lastTelnetTime  = 0;

void loop() {
    // Handle incoming HTTP requests
    httpServer.handleClient();

    // Print temperature to Serial every 2 seconds
    unsigned long now = millis();
    if (now - lastPrintTime >= 2000) {
        lastPrintTime = now;
        float c = tmp1075_read_celsius();
        float f = tmp1075_read_fahrenheit();
        Serial.print("Temperature: ");
        Serial.print(c, 2);
        Serial.print(" C  /  ");
        Serial.print(f, 2);
        Serial.println(" F");
    }

    // Send telnet data every 2 seconds
    if (now - lastTelnetTime >= 2000) {
        lastTelnetTime = now;
        telnet_loop();
    }
}
