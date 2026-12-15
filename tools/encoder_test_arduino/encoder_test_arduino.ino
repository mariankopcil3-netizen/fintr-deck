// Test obou enkoderu EC11 pro Arduino IDE (ESP32 Dev Module)
// Piny odpovidaji firmware Fintr Deck:
//   E1: CLK=32, DT=33, SW=25
//   E2: CLK=26, DT=27, SW=14
// Board: ESP32 Dev Module, Serial Monitor 115200 baud.
// Zadne knihovny nejsou potreba (interni pull-up je zapnuty).

#include <Arduino.h>

#define E1_CLK 32
#define E1_DT  33
#define E1_SW  25

#define E2_CLK 26
#define E2_DT  27
#define E2_SW  14

#define STEPS_PER_DETENT 4
#define SW_DEBOUNCE_MS   30

struct Encoder {
  const char *name;
  uint8_t clk, dt, sw;
  uint8_t lastState;
  int8_t accum;
  long position;
  bool swLast;
  bool swStable;
  uint32_t swChangedAt;
};

// Index = (previousState << 2) | currentState, state = (CLK << 1) | DT.
static const int8_t ENC_TABLE[16] = {
   0, -1,  1,  0,
   1,  0,  0, -1,
  -1,  0,  0,  1,
   0,  1, -1,  0
};

Encoder e1 = {"E1", E1_CLK, E1_DT, E1_SW, 0, 0, 0, true, true, 0};
Encoder e2 = {"E2", E2_CLK, E2_DT, E2_SW, 0, 0, 0, true, true, 0};

void initEncoder(Encoder &e) {
  pinMode(e.clk, INPUT_PULLUP);
  pinMode(e.dt,  INPUT_PULLUP);
  pinMode(e.sw,  INPUT_PULLUP);
  delay(10);
  e.lastState = (uint8_t)((digitalRead(e.clk) << 1) | digitalRead(e.dt));
  e.swLast = digitalRead(e.sw);
  e.swStable = e.swLast;
  e.swChangedAt = millis();
  Serial.printf("[%s] init: CLK=%d DT=%d SW=%d (piny CLK=%d DT=%d SW=%d)\n",
                e.name, digitalRead(e.clk), digitalRead(e.dt), digitalRead(e.sw),
                e.clk, e.dt, e.sw);
}

void pollEncoder(Encoder &e) {
  // --- rotace (quadrature) ---
  uint8_t clk = (uint8_t)digitalRead(e.clk);
  uint8_t dt  = (uint8_t)digitalRead(e.dt);
  uint8_t state = (uint8_t)((clk << 1) | dt);
  if (state != e.lastState) {
    int8_t delta = ENC_TABLE[(e.lastState << 2) | state];
    e.accum += delta;
    Serial.printf("[%s] RAW CLK=%d DT=%d  table=%+d  accum=%d\n",
                  e.name, clk, dt, delta, e.accum);
    e.lastState = state;

    if (e.accum >= STEPS_PER_DETENT) {
      e.accum = 0;
      e.position++;
      Serial.printf("[%s] >>> POSITION = %ld\n", e.name, e.position);
    } else if (e.accum <= -STEPS_PER_DETENT) {
      e.accum = 0;
      e.position--;
      Serial.printf("[%s] <<< POSITION = %ld\n", e.name, e.position);
    }
  }

  // --- tlacitko (debounce) ---
  bool sw = (bool)digitalRead(e.sw);
  if (sw != e.swLast) {
    e.swLast = sw;
    e.swChangedAt = millis();
  }
  if ((millis() - e.swChangedAt) >= SW_DEBOUNCE_MS && sw != e.swStable) {
    e.swStable = sw;
    Serial.printf("[%s] SW %s\n", e.name, sw ? "RELEASED" : "PRESSED");
  }
}

void setup() {
  Serial.begin(115200);
  delay(600);
  Serial.println();
  Serial.println("=== ENCODER TEST: E1 (32/33/25), E2 (26/27/14) ===");
  Serial.println("Otacej obema enkodery a stiskej jejich tlacitka.");
  Serial.println("RAW = kazda zmena pinu; POSITION = celkove cvaknuti (+/-).");
  Serial.println();
  initEncoder(e1);
  initEncoder(e2);
}

void loop() {
  pollEncoder(e1);
  pollEncoder(e2);
}
