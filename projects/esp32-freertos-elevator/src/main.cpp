#include <Arduino.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "freertos/queue.h"
#include "freertos/semphr.h"

// ===== Pin Definitions =====
const uint8_t BUTTON_PINS[5] = {12, 16, 17, 18, 19};  // Floors 1-5, INPUT_PULLUP
const uint8_t LED_PINS[5]    = {13, 14, 21, 22, 23};  // Floors 1-5, active HIGH

// ===== Timing =====
const TickType_t TRAVEL_MS    = 1000;
const TickType_t DOOR_MS      = 1500;
const TickType_t DEBOUNCE_MS  = 50;
const TickType_t POLL_MS      = 20;

// ===== Direction =====
typedef enum { IDLE = 0, UP, DOWN } Direction;

// ===== Shared State =====
volatile uint8_t   callFlags    = 0;   // bitmask, bit n = floor n requested
volatile uint8_t   currentFloor = 0;   // 0-indexed
volatile Direction direction    = IDLE;

SemaphoreHandle_t xMutex;
QueueHandle_t     xCallQueue;   // floor index (uint8_t) from buttonTask -> requestTask

// ===== Shared state helpers =====
static inline void setCall(uint8_t f) {
    xSemaphoreTake(xMutex, portMAX_DELAY);
    callFlags |= (1 << f);
    xSemaphoreGive(xMutex);
}

static inline void clearCall(uint8_t f) {
    xSemaphoreTake(xMutex, portMAX_DELAY);
    callFlags &= ~(1 << f);
    xSemaphoreGive(xMutex);
}

static inline uint8_t snapFlags() {
    xSemaphoreTake(xMutex, portMAX_DELAY);
    uint8_t f = callFlags;
    xSemaphoreGive(xMutex);
    return f;
}

static inline bool hasAbove(uint8_t floor, uint8_t flags) {
    // Any set bit in flags with index > floor
    return (flags >> (floor + 1)) != 0;
}

static inline bool hasBelow(uint8_t floor, uint8_t flags) {
    // Any set bit in flags with index < floor
    uint8_t mask = (1 << floor) - 1;
    return (flags & mask) != 0;
}

// =====================================================
// Task 1: buttonTask (priority 3)
// Polls buttons with debounce, sends floor index to queue
// =====================================================
void buttonTask(void *pvParameters) {
    bool       lastStable[5] = {true, true, true, true, true};  // HIGH = idle (pull-up)
    bool       lastRead[5]   = {true, true, true, true, true};
    TickType_t lastChange[5] = {0};

    for (;;) {
        TickType_t now = xTaskGetTickCount();

        for (uint8_t i = 0; i < 5; i++) {
            bool reading = (digitalRead(BUTTON_PINS[i]) == HIGH);  // true = not pressed

            if (reading != lastRead[i]) {
                lastRead[i]   = reading;
                lastChange[i] = now;
            }

            if ((now - lastChange[i]) >= pdMS_TO_TICKS(DEBOUNCE_MS)) {
                if (reading != lastStable[i]) {
                    lastStable[i] = reading;

                    if (!reading) {  // falling edge = button pressed
                        uint8_t floor = i;
                        xQueueSend(xCallQueue, &floor, 0);
                        Serial.printf("[BTN] Floor %d call registered\n", i + 1);
                    }
                }
            }
        }

        vTaskDelay(pdMS_TO_TICKS(POLL_MS));
    }
}

// =====================================================
// Task 2: requestTask (priority 2)
// Receives floor calls, writes to callFlags bitmask
// Ignores calls for the floor the elevator is idle at
// =====================================================
void requestTask(void *pvParameters) {
    uint8_t floor;

    for (;;) {
        if (xQueueReceive(xCallQueue, &floor, portMAX_DELAY) == pdTRUE) {
            xSemaphoreTake(xMutex, portMAX_DELAY);
            bool atFloorIdle = (floor == currentFloor && direction == IDLE);
            xSemaphoreGive(xMutex);

            if (!atFloorIdle) {
                setCall(floor);
                Serial.printf("[REQ] Floor %d queued\n", floor + 1);
            } else {
                Serial.printf("[REQ] Floor %d ignored (elevator idle here)\n", floor + 1);
            }
        }
    }
}

// =====================================================
// Task 3: elevatorTask (priority 1)
// Directional collective FSM: moves one floor per iteration,
// services any call at the current floor before continuing
// =====================================================
void elevatorTask(void *pvParameters) {
    for (;;) {
        uint8_t flags = snapFlags();

        // Nothing pending: stay put
        if (flags == 0) {
            xSemaphoreTake(xMutex, portMAX_DELAY);
            direction = IDLE;
            xSemaphoreGive(xMutex);
            vTaskDelay(pdMS_TO_TICKS(100));
            continue;
        }

        // Read current state atomically
        xSemaphoreTake(xMutex, portMAX_DELAY);
        uint8_t   floor = currentFloor;
        Direction dir   = direction;
        xSemaphoreGive(xMutex);

        // Pick direction when idle
        if (dir == IDLE) {
            if      (hasAbove(floor, flags)) dir = UP;
            else if (hasBelow(floor, flags)) dir = DOWN;
            // else: call is at current floor, service it without moving

            xSemaphoreTake(xMutex, portMAX_DELAY);
            direction = dir;
            xSemaphoreGive(xMutex);
        }

        // Service current floor if it has a pending call
        if (flags & (1 << floor)) {
            Serial.printf("[ELEV] Arrived Floor %d, door opening\n", floor + 1);
            clearCall(floor);
            digitalWrite(LED_PINS[floor], HIGH);
            vTaskDelay(pdMS_TO_TICKS(DOOR_MS));
            digitalWrite(LED_PINS[floor], LOW);
            Serial.printf("[ELEV] Floor %d, door closed\n", floor + 1);

            // Re-evaluate direction after servicing
            flags = snapFlags();
            xSemaphoreTake(xMutex, portMAX_DELAY);
            if (direction == UP && !hasAbove(currentFloor, flags)) {
                direction = hasBelow(currentFloor, flags) ? DOWN : IDLE;
                if (direction != UP) Serial.printf("[ELEV] Reversing -> %s\n",
                    direction == DOWN ? "DOWN" : "IDLE");
            } else if (direction == DOWN && !hasBelow(currentFloor, flags)) {
                direction = hasAbove(currentFloor, flags) ? UP : IDLE;
                if (direction != DOWN) Serial.printf("[ELEV] Reversing -> %s\n",
                    direction == UP ? "UP" : "IDLE");
            }
            xSemaphoreGive(xMutex);
            continue;
        }

        // Move one floor in current direction
        if (dir == UP && floor < 4) {
            Serial.printf("[ELEV] Moving UP: Floor %d -> %d\n", floor + 1, floor + 2);
            vTaskDelay(pdMS_TO_TICKS(TRAVEL_MS));
            xSemaphoreTake(xMutex, portMAX_DELAY);
            currentFloor++;
            xSemaphoreGive(xMutex);
        } else if (dir == DOWN && floor > 0) {
            Serial.printf("[ELEV] Moving DOWN: Floor %d -> %d\n", floor + 1, floor);
            vTaskDelay(pdMS_TO_TICKS(TRAVEL_MS));
            xSemaphoreTake(xMutex, portMAX_DELAY);
            currentFloor--;
            xSemaphoreGive(xMutex);
        }
    }
}

// =====================================================
// setup()
// =====================================================
void setup() {
    Serial.begin(115200);
    vTaskDelay(pdMS_TO_TICKS(500));
    Serial.println("\n=== ESP32 Elevator, FreeRTOS ===");

    for (uint8_t i = 0; i < 5; i++) {
        pinMode(BUTTON_PINS[i], INPUT_PULLUP);
        pinMode(LED_PINS[i], OUTPUT);
        digitalWrite(LED_PINS[i], LOW);
    }

    xMutex     = xSemaphoreCreateMutex();
    xCallQueue = xQueueCreate(10, sizeof(uint8_t));

    if (!xMutex || !xCallQueue) {
        Serial.println("FATAL: RTOS primitive creation failed");
        while (1);
    }

    xTaskCreatePinnedToCore(buttonTask,   "Button",   2048, NULL, 3, NULL, 1);
    xTaskCreatePinnedToCore(requestTask,  "Request",  2048, NULL, 2, NULL, 1);
    xTaskCreatePinnedToCore(elevatorTask, "Elevator", 4096, NULL, 1, NULL, 1);

    Serial.println("Ready, elevator at Floor 1\n");
}

void loop() {
    vTaskDelete(NULL);
}
