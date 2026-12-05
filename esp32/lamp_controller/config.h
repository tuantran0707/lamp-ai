#pragma once
// ============================================================================
// Lamp-AI ESP32 firmware configuration
// ============================================================================

// ----- choose ONE driver ------------------------------------------------------
// #define DRIVER_PWM       // A: ESP32 drives the LEDs (MOSFETs) and reads the touch spring itself
#define DRIVER_TOUCHSIM     // B: keep the original lamp board; ESP32 "touches" the spring (no lamp modification)

// ----- link to the Raspberry Pi ----------------------------------------------
// Recommended: USB cable ESP32 <-> Pi (power + data, shows up as /dev/ttyUSB0 or /dev/ttyACM0).
#define LINK Serial
#define LINK_BAUD 115200
// For a GPIO UART instead (Pi GPIO14/15), use Serial2 and set the pins:
// #undef LINK
// #define LINK Serial2
// #define LINK_RX_PIN 16
// #define LINK_TX_PIN 17

// Privacy LED: on while a parent watches the camera stream (GPIO2 = onboard LED on most DevKits)
#define PIN_LED_WATCH 2

// ----- DRIVER_PWM (option A) ---------------------------------------------------
#define PIN_TOUCH 4          // touch pin T0 -> wire to the spring (keep it short). Others: 13,14,27,32,33
#define PIN_WARM 25          // -> gate of logic-level MOSFET (AO3400 / IRLZ44N) for the warm LED string
#define PIN_COOL 26          // -> gate of MOSFET for the cool LED string
#define PWM_FREQ 20000       // 20 kHz: flicker-free for the eyes, inaudible
#define PWM_BITS 10
#define TOUCH_RATIO 0.80f    // touched when the reading drops below 80% of the idle baseline (ESP32 classic)
#define HOLD_MS 450          // press longer than this = brightness ramp
#define RAMP_STEP_MS 25      // 1% per 25 ms  (about 2.4 s from min to max)
#define FADE_MS 300          // smooth transitions
#define MIN_BRIGHT 5
#define TAP_CYCLE_INCLUDES_OFF true   // tap: warm -> neutral -> cool -> off -> warm
// channel weights {warm, cool} for each mode
static const float MODE_MIX[3][2] = {{1.0f, 0.0f}, {0.6f, 0.6f}, {0.0f, 1.0f}};

// ----- DRIVER_TOUCHSIM (option B) ----------------------------------------------
// Variant 0 (no need to open the lamp; the only safe choice for lamps plugged straight into 220V mains.
//   The Sunhouse APE-01LED runs from a 12V adapter, so variants 0 and 1 both work for it):
//   copper tape pad stuck OUTSIDE on the touch icon -> short wire -> PC817 pin 4 (C);
//   PC817 pin 3 (E) -> ESP32 GND; LED side as in variant 1. No capacitor (the plastic is the dielectric).
//                                                                  => SIM_OPEN_DRAIN false
// Variant 1 (low-voltage lamps only): PhotoMOS (TLP222A / AQY212) or PC817 optocoupler
//   GPIO27 -> 330R -> LED(+) ; LED(-) -> GND ; 10k GPIO27 -> GND (stay released while booting)
//   switch output: spring -> 220pF..1nF -> output -> lamp GND
// Variant 2: N-MOSFET 2N7002 (needs common GND with the lamp): gate <- GPIO27 (+10k to GND),
//   drain -> capacitor -> spring, source -> GND.                    => SIM_OPEN_DRAIN false
// Variant 3 (quick test, no parts, needs common GND): GPIO27 -> capacitor -> spring.
//   touch = drive LOW, release = high impedance input.                => SIM_OPEN_DRAIN true
#define PIN_SIM 27
#define SIM_OPEN_DRAIN false       // true only for variant 3
#define SIM_ACTIVE_LOW false       // true for opto modules wired VCC->LED->IN (LED lights when IN is LOW)
#define SIM_TAP_MS 150
#define SIM_RELEASE_MS 350
#define SIM_HOLD_DETECT_MS 500     // how long the original lamp waits before ramping
#define SIM_RAMP_FULL_MS 3300      // min to max while holding. APE-01LED (2026-12-06): a 3 s hold falls
                                   // short, 4 s reaches the end, so wait + ramp is about 3.5-4 s
#define SIM_FIRST_HOLD_UP false    // first hold after power-on: APE-01LED dims (measured 2026-12-06)
// The order a tap steps through, as states: 0 warm, 1 neutral, 2 cool, 3 off.
// Sunhouse APE-01LED (measured 2026-12-06): off -> cool -> warm -> neutral -> off.
// Leave 3 out if tapping never turns the lamp off.
#define SIM_CYCLE {3, 2, 0, 1}
#define SIM_BOOT_POWER false       // the lamp comes up off when its 12 V is applied
#define SIM_BOOT_BRIGHT 60         // brightness it turns on at (it remembers the last one)
// Touch pad on top of the 3D-printed base: a TTP223 module under the dimple (VCC 3V3, GND, OUT -> PIN_PAD).
// The ESP32 passes the finger through to the lamp, so taps by hand keep the estimated state right.
// -1 disables it. Unconnected is safe: the pin is pulled to the released level.
#define PIN_PAD 32
#define PAD_ACTIVE_HIGH true       // TTP223 default: OUT goes HIGH while touched
