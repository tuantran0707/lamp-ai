// Lamp-AI ESP32 lamp controller
// Board: ESP32S3 Dev Module (Arduino-ESP32 core 3.x).  Library: ArduinoJson 7.x
// Protocol: newline-delimited JSON with the Raspberry Pi (see pi/lamp_ai/lamp.py)
#include <Arduino.h>
#include <ArduinoJson.h>
#include <Preferences.h>
#include "config.h"

#if defined(DRIVER_PWM) == defined(DRIVER_TOUCHSIM)
#error "Enable exactly one of DRIVER_PWM / DRIVER_TOUCHSIM in config.h"
#endif

#define FW_VERSION "1.0"
static const char* MODE_NAMES[3] = {"warm", "neutral", "cool"};

struct LampState {
  bool power = true;
  int bright = 60;
  int mode = 0;
  bool estimated = false;
};
static LampState st;
static Preferences prefs;
static String rx;
static bool dirty = false;
static uint32_t lastChange = 0;

static int modeFromName(const char* s) {
  if (!s) return -1;
  for (int i = 0; i < 3; i++)
    if (strcmp(s, MODE_NAMES[i]) == 0) return i;
  return -1;
}

static void sendJson(JsonDocument& d) {
  serializeJson(d, LINK);
  LINK.print('\n');
}

static bool driverBusy();  // still pressing out a command: the Pi holds its next one back

static void sendState(const char* src) {
  JsonDocument d;
  d["evt"] = "state";
  d["power"] = st.power;
  d["bright"] = st.bright;
  d["mode"] = MODE_NAMES[st.mode];
  d["src"] = src;
  d["estimated"] = st.estimated;
  d["busy"] = driverBusy();
  sendJson(d);
}

static void sendLog(const char* msg) {
  JsonDocument d;
  d["evt"] = "log";
  d["msg"] = msg;
  sendJson(d);
}

static void markChanged(const char* src) {
  dirty = true;
  lastChange = millis();
  sendState(src);
}

// ============================================================================
#ifdef DRIVER_PWM
// Option A: PWM LEDs + capacitive touch on the spring
static float outW = 0, outC = 0;
static uint32_t lastFade = 0, touchBase = 0, downAt = 0, lastRamp = 0, stableSince = 0;
static bool touchDown = false, holding = false, rampUp = true, rawPrev = false;

static void targets(float& w, float& c) {
  if (!st.power) { w = c = 0; return; }
  float b = powf(st.bright / 100.0f, 2.2f);  // perceptual (gamma) curve
  w = b * MODE_MIX[st.mode][0];
  c = b * MODE_MIX[st.mode][1];
}

static void writePwm() {
  const uint32_t maxd = (1u << PWM_BITS) - 1;
  ledcWrite(PIN_WARM, (uint32_t)(outW * maxd + 0.5f));
  ledcWrite(PIN_COOL, (uint32_t)(outC * maxd + 0.5f));
}

static bool isTouched(uint32_t v) {
#if CONFIG_IDF_TARGET_ESP32
  return v < touchBase * TOUCH_RATIO;   // ESP32 classic: reading drops when touched
#else
  return v > touchBase / TOUCH_RATIO;   // ESP32-S2/S3: reading rises when touched
#endif
}

static const char* driverName() { return "pwm"; }
static bool driverBusy() { return false; }  // fades never block a new command

static void driverBegin() {
  st.power = prefs.getBool("power", true);
  st.bright = prefs.getInt("bright", 60);
  st.mode = constrain(prefs.getInt("mode", 0), 0, 2);
  ledcAttach(PIN_WARM, PWM_FREQ, PWM_BITS);
  ledcAttach(PIN_COOL, PWM_FREQ, PWM_BITS);
  writePwm();
  uint32_t s = 0;
  for (int i = 0; i < 32; i++) { s += touchRead(PIN_TOUCH); delay(5); }
  touchBase = s / 32;
  lastFade = millis();
}

static void driverApply(int power, int bright, int mode, const char* src) {
  if (power >= 0) st.power = power;
  if (bright >= 0) st.bright = constrain(bright, MIN_BRIGHT, 100);
  if (mode >= 0) st.mode = mode;
  markChanged(src);
}

static void driverLoop() {
  uint32_t now = millis();
  float tw, tc;
  targets(tw, tc);
  float step = (now - lastFade) / (float)FADE_MS;
  lastFade = now;
  outW += constrain(tw - outW, -step, step);
  outC += constrain(tc - outC, -step, step);
  writePwm();

  uint32_t v = touchRead(PIN_TOUCH);
  bool raw = isTouched(v);
  if (!raw && !touchDown) touchBase = (touchBase * 63 + v) / 64;  // follow slow drift
  if (raw != rawPrev) { rawPrev = raw; stableSince = now; }
  if (now - stableSince < 30) return;  // debounce

  if (raw && !touchDown) {
    touchDown = true; holding = false; downAt = now;
  } else if (raw && touchDown) {
    if (!holding && now - downAt > HOLD_MS) {
      holding = true;
      lastRamp = now;
      if (!st.power) { st.power = true; st.bright = MIN_BRIGHT; rampUp = true; }
    }
    if (holding && now - lastRamp >= RAMP_STEP_MS) {
      lastRamp = now;
      st.bright = constrain(st.bright + (rampUp ? 1 : -1), MIN_BRIGHT, 100);
    }
  } else if (!raw && touchDown) {
    touchDown = false;
    if (holding) {
      rampUp = !rampUp;  // next hold goes the other way, like the original lamp
    } else if (!st.power) {
      st.power = true;
    } else if (TAP_CYCLE_INCLUDES_OFF && st.mode == 2) {
      st.power = false; st.mode = 0;
    } else {
      st.mode = (st.mode + 1) % 3;
    }
    markChanged("touch");
  }
}
#endif

// ============================================================================
#ifdef DRIVER_TOUCHSIM
// Option B: press the original touch board through an optocoupler; state is estimated.
struct Step { uint16_t pressMs, releaseMs; };
static Step q[24];
static int qHead = 0, qLen = 0;
static bool pressing = false, nextUp = SIM_FIRST_HOLD_UP;
static uint32_t stepT = 0;
static bool padPassing = false;  // the user's finger on the base's pad is driving the opto

static const char* driverName() { return "touchsim"; }
static bool driverBusy() { return pressing || qLen > 0 || padPassing; }

// The lamp's tap cycle (config SIM_CYCLE). A state is a mode 0..2, or 3 for off.
static const int8_t CYCLE[] = SIM_CYCLE;
static const int CYCLE_N = sizeof(CYCLE) / sizeof(CYCLE[0]);
static int cyclePos(int s) {
  for (int i = 0; i < CYCLE_N; i++)
    if (CYCLE[i] == s) return i;
  return -1;
}
static int curState() { return st.power ? st.mode : 3; }
static void setState(int s) { st.power = s != 3; if (s != 3) st.mode = s; }
static int nextState(int s) { return CYCLE[(cyclePos(s) + 1) % CYCLE_N]; }  // -1 + 1 = first

static void simPress(bool on) {
#if SIM_OPEN_DRAIN
  if (on) { pinMode(PIN_SIM, OUTPUT); digitalWrite(PIN_SIM, LOW); }  // "finger" = pull to GND
  else pinMode(PIN_SIM, INPUT);                                       // released = floating
#else
  digitalWrite(PIN_SIM, (on != SIM_ACTIVE_LOW) ? HIGH : LOW);         // opto / PhotoMOS / MOSFET on
#endif
}

static void push(uint32_t press, uint32_t rel) {
  if (qLen < 24) { q[(qHead + qLen) % 24] = {(uint16_t)press, (uint16_t)rel}; qLen++; }
}

static uint32_t holdFor(int deltaPct) {
  return SIM_HOLD_DETECT_MS + (uint32_t)(abs(deltaPct) * (SIM_RAMP_FULL_MS / 99.0f));
}

static void planBright(int target) {
  target = constrain(target, 1, 100);
  int cur = st.bright;
  if (target == cur) return;
  if ((target > cur) != nextUp) {  // wrong direction: ramp to the end first, then come back
    push(SIM_HOLD_DETECT_MS + SIM_RAMP_FULL_MS + 300, SIM_RELEASE_MS);
    cur = nextUp ? 100 : 1;
    nextUp = !nextUp;
  }
  if (target != cur) {
    push(holdFor(target - cur), SIM_RELEASE_MS);
    nextUp = !nextUp;
  }
  st.bright = target;
}

static void driverBegin() {
#if SIM_OPEN_DRAIN
  pinMode(PIN_SIM, INPUT);
#else
  pinMode(PIN_SIM, OUTPUT);
#endif
  simPress(false);
#if PIN_PAD >= 0
  pinMode(PIN_PAD, PAD_ACTIVE_HIGH ? INPUT_PULLDOWN : INPUT_PULLUP);
#endif
  st.bright = SIM_BOOT_BRIGHT;
  st.mode = nextState(3) == 3 ? 0 : nextState(3);  // the colour a tap turns it on in
  st.power = SIM_BOOT_POWER;
  st.estimated = true;
}

// Raw press for measuring the lamp: {"cmd":"press","ms":2000}
static void driverRawPress(uint32_t ms) { push(ms, SIM_RELEASE_MS); }

// Re-sync the estimate after someone touched the lamp by hand:
// {"cmd":"assume","power":true,"bright":100,"mode":"warm","next_up":false}
static void driverAssume(JsonDocument& d) {
  if (d["power"].is<bool>()) st.power = d["power"].as<bool>();
  if (d["bright"].is<int>()) st.bright = constrain(d["bright"].as<int>(), 1, 100);
  const char* m = d["mode"].is<const char*>() ? d["mode"].as<const char*>() : nullptr;
  if (modeFromName(m) >= 0) st.mode = modeFromName(m);
  if (d["next_up"].is<bool>()) nextUp = d["next_up"].as<bool>();
  sendState("assume");
}

static void driverApply(int power, int bright, int mode, const char* src) {
  int cur = curState();
  int tgt = mode >= 0 ? mode : cur;
  if (power == 0) tgt = 3;
  else if (power == 1 && cur == 3 && mode < 0) tgt = nextState(3);  // on, in the colour it comes up in
  if (tgt != cur) {
    int pc = cyclePos(cur), pt = cyclePos(tgt);
    if (pc < 0 || pt < 0) {
      sendLog(tgt == 3 ? "power off is not supported by this lamp in touchsim mode"
                       : "state not reachable by tapping (check SIM_CYCLE)");
    } else {
      int taps = (pt - pc + CYCLE_N) % CYCLE_N;
      for (int i = 0; i < taps; i++) push(SIM_TAP_MS, SIM_RELEASE_MS);
      setState(tgt);
    }
  }
  if (bright >= 0 && st.power) planBright(bright);
  markChanged(src);
}

#if PIN_PAD >= 0
// Touch pad on the base: while the queue is idle, the finger goes straight through to the lamp
// (press while touched), then the estimate follows the lamp's rules: a short touch is a tap (next
// mode), a long one a brightness ramp. Touches during a queued Pi command are ignored.
static bool padDown = false;
static uint32_t padAt = 0;

static void padLoop() {
  uint32_t now = millis();
  bool raw = digitalRead(PIN_PAD) == (PAD_ACTIVE_HIGH ? HIGH : LOW);
  if (raw && !padDown) {
    padDown = true;
    padAt = now;
    padPassing = !pressing && qLen == 0;
    if (padPassing) simPress(true);
  } else if (!raw && padDown) {
    padDown = false;
    if (!padPassing) return;
    simPress(false);
    padPassing = false;
    stepT = now + SIM_RELEASE_MS;  // a queued press waits as after any release
    uint32_t held = now - padAt;
    if (held < 40) return;         // glitch, not a touch
    if (held < SIM_HOLD_DETECT_MS) {
      setState(nextState(curState()));
    } else {
      int d = (int)((held - SIM_HOLD_DETECT_MS) * (99.0f / SIM_RAMP_FULL_MS));
      st.bright = constrain(st.bright + (nextUp ? d : -d), 1, 100);
      nextUp = !nextUp;
    }
    markChanged("touch");
  }
}
#endif

static void driverLoop() {
  uint32_t now = millis();
#if PIN_PAD >= 0
  padLoop();
  if (padPassing) return;  // the user's finger owns the opto until released
#endif
  if (!pressing && qLen > 0 && (int32_t)(now - stepT) >= 0) {
    simPress(true);
    pressing = true;
    stepT = now + q[qHead].pressMs;
  } else if (pressing && (int32_t)(now - stepT) >= 0) {
    simPress(false);
    pressing = false;
    stepT = now + q[qHead].releaseMs;
    qHead = (qHead + 1) % 24;
    qLen--;
    if (qLen == 0) sendState("done");  // the Pi may send its next command now
  }
}
#endif

// ============================================================================
static void handleLine(const String& s) {
  if (!s.startsWith("{")) return;
  JsonDocument d;
  if (deserializeJson(d, s)) return;
  const char* cmd = d["cmd"] | "";
  if (!strcmp(cmd, "ping")) {
    JsonDocument r;
    r["evt"] = "pong";
    r["fw"] = FW_VERSION;
    r["driver"] = driverName();
    sendJson(r);
  } else if (!strcmp(cmd, "get")) {
    sendState("get");
  } else if (!strcmp(cmd, "set")) {
    int power = d["power"].is<bool>() ? (d["power"].as<bool>() ? 1 : 0) : -1;
    int bright = d["bright"].is<int>() ? d["bright"].as<int>() : -1;
    const char* m = d["mode"].is<const char*>() ? d["mode"].as<const char*>() : nullptr;
    driverApply(power, bright, modeFromName(m), "pi");
#ifdef DRIVER_TOUCHSIM
  } else if (!strcmp(cmd, "press")) {
    driverRawPress(constrain(d["ms"] | 150, 20, 15000));
  } else if (!strcmp(cmd, "assume")) {
    driverAssume(d);
#endif
  } else if (!strcmp(cmd, "indicator")) {
    const char* name = d["name"] | "";
    if (!strcmp(name, "watching")) digitalWrite(PIN_LED_WATCH, d["on"].as<bool>() ? HIGH : LOW);
  }
}

void setup() {
#ifdef LINK_RX_PIN
  LINK.begin(LINK_BAUD, SERIAL_8N1, LINK_RX_PIN, LINK_TX_PIN);
#else
  LINK.begin(LINK_BAUD);
#endif
  pinMode(PIN_LED_WATCH, OUTPUT);
  digitalWrite(PIN_LED_WATCH, LOW);
  prefs.begin("lamp", false);
  driverBegin();
  JsonDocument d;
  d["evt"] = "hello";
  d["fw"] = FW_VERSION;
  d["driver"] = driverName();
  sendJson(d);
  sendState("boot");
}

void loop() {
  while (LINK.available()) {
    char c = LINK.read();
    if (c == '\n') { handleLine(rx); rx = ""; }
    else if (c != '\r' && rx.length() < 300) rx += c;
  }
  driverLoop();
#ifdef DRIVER_PWM
  if (dirty && millis() - lastChange > 3000) {  // persist (power-loss safe) without wearing flash
    prefs.putBool("power", st.power);
    prefs.putInt("bright", st.bright);
    prefs.putInt("mode", st.mode);
    dirty = false;
  }
#endif
  delay(2);
}
