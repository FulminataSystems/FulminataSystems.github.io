#include "wifi_startup.h"

// ------------------------------------------------------------
// Returns a human-readable description of a WL_ status code
// ------------------------------------------------------------
const char* wifi_status_string(int status) {
    switch (status) {
        case WL_IDLE_STATUS:      return "WL_IDLE_STATUS: WiFi is idle";
        case WL_NO_SSID_AVAIL:    return "WL_NO_SSID_AVAIL: SSID not found";
        case WL_SCAN_COMPLETED:   return "WL_SCAN_COMPLETED: Network scan complete";
        case WL_CONNECTED:        return "WL_CONNECTED: Successfully connected";
        case WL_CONNECT_FAILED:   return "WL_CONNECT_FAILED: Connection failed";
        case WL_CONNECTION_LOST:  return "WL_CONNECTION_LOST: Connection lost";
        case WL_DISCONNECTED:     return "WL_DISCONNECTED: Disconnected";
        default:                  return "UNKNOWN STATUS";
    }
}

// ------------------------------------------------------------
// wifi_startup: attempts to connect to WiFi up to `tries` times
// Returns the final WL_ status code
// ------------------------------------------------------------
int wifi_startup(char *ssid, char *pass, bool verbose, IPAddress *ip_address, int tries) {
    if (verbose) {
        Serial.println("=== WiFi Startup ===");
        Serial.print("Connecting to SSID: ");
        Serial.println(ssid);
    }

    WiFi.mode(WIFI_STA);
    WiFi.begin(ssid, pass);

    int status = WiFi.status();
    int attempt = 0;

    while (status != WL_CONNECTED && attempt < tries) {
        attempt++;

        if (verbose) {
            Serial.print("Attempt ");
            Serial.print(attempt);
            Serial.print("/");
            Serial.print(tries);
            Serial.print(" - Status: ");
            Serial.println(wifi_status_string(status));
        } else {
            Serial.println(status);
        }

        // Wait up to 4 seconds per attempt, checking every 500ms
        for (int i = 0; i < 8; i++) {
            delay(500);
            status = WiFi.status();
            if (status == WL_CONNECTED) break;
        }
    }

    if (status == WL_CONNECTED) {
        *ip_address = WiFi.localIP();
        if (verbose) {
            Serial.println("WiFi connected successfully!");
            Serial.print("IP Address: ");
            Serial.println(*ip_address);
        }
    } else {
        if (verbose) {
            Serial.print("Failed to connect after ");
            Serial.print(tries);
            Serial.println(" attempts.");
            Serial.print("Final status: ");
            Serial.println(wifi_status_string(status));
        } else {
            Serial.println(status);
        }
    }

    return status;
}
