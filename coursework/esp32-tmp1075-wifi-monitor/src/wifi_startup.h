#ifndef WIFI_STARTUP_H
#define WIFI_STARTUP_H

#include <Arduino.h>
#include <WiFi.h>

/**
 * Initializes a WiFi connection to the given SSID.
 *
 * @param ssid        The SSID of the wireless network
 * @param pass        The password for the wireless network
 * @param verbose     If true, prints human-readable status messages to Serial
 * @param ip_address  Pointer to an IPAddress that will be filled with the assigned IP
 * @param tries       Number of connection attempts before giving up (default: 5)
 * @return            WiFi status code (e.g. WL_CONNECTED on success)
 */
extern int wifi_startup(char *ssid, char *pass, bool verbose, IPAddress *ip_address, int tries = 5);

/**
 * Returns a human-readable string for a given WL_ status code.
 */
const char* wifi_status_string(int status);

#endif // WIFI_STARTUP_H
