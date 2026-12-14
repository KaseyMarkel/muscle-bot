// muscle_finger.ino: drive one nitinol (shape memory alloy, SMA) muscle from an ESP32.
//
// Hardware (see ../../docs/parts-list.md):
//   ESP32 GPIO MUSCLE_PIN -> signal input of an Adafruit MOSFET Driver (product 5648)
//   MOSFET driver output   -> both Flexinol strands in parallel, other end to +5 V
//   Optional: 10 kOhm pot as the knuckle hinge, wiper -> POT_PIN (3.3 V and GND on the ends)
//
// Written for the Arduino-ESP32 core 3.x (ledcAttach/ledcWrite API). Not yet compiled
// against the real core or run on hardware: treat it as a first draft and watch the
// wire the first time you power it.
//
// Serial commands at 115200 baud, one per line:
//   f [ms]   flex: full power for ms (default FLEX_MS), then hold at HOLD_DUTY
//   r        relax: power off
//   h <0-100> hold at this duty % (manual test)
//   p <0-100> position target % (only with USE_POT; closed loop on the knuckle pot)
//   s        print status
//
// Safety: a simple heat estimate caps how long the wire can run hot, and a hard
// timeout turns the muscle off if it has been powered too long. These are software
// limits only; use a fused supply and never leave it powered unattended.

#define USE_POT 0          // set to 1 once a knuckle potentiometer is fitted

const int MUSCLE_PIN = 27;        // change for your board
const int POT_PIN = 34;           // ADC1 pin (works alongside Wi-Fi)
const uint32_t PWM_HZ = 20000;    // above hearing, so the wire does not whine
const uint8_t PWM_BITS = 10;      // duty 0..1023
const uint32_t FLEX_MS = 1200;    // full-power pulse to contract
const float HOLD_DUTY = 0.35f;    // guess: enough to stay contracted without overheating; tune it
const float MAX_DUTY = 1.0f;

// Heat budget in "seconds of full power". It rises with duty and leaks away with
// time constant COOL_TAU_S (roughly the datasheet off-time for 0.008 in HT wire).
const float COOL_TAU_S = 2.2f;
// Full power forever would settle at heat = COOL_TAU_S (2.2), so the limit must sit below that.
const float HEAT_LIMIT = 1.6f;    // above this, power is cut until it falls to HEAT_RESUME
const float HEAT_RESUME = 0.8f;
const uint32_t MAX_POWERED_MS = 20000;  // hard stop after 20 s powered continuously

enum Mode { RELAXED, FLEXING, HOLDING, POSITION };
Mode mode = RELAXED;
float heat = 0.0f;
bool cooling_lockout = false;
float hold_duty = HOLD_DUTY;
float target_pct = 0.0f;
float integ = 0.0f;
uint32_t flex_until = 0;
uint32_t powered_since = 0;
uint32_t last_ms = 0;
float applied = 0.0f;

void setDuty(float d) {
  if (d < 0) d = 0;
  if (d > MAX_DUTY) d = MAX_DUTY;
  applied = d;
  ledcWrite(MUSCLE_PIN, (uint32_t)(d * ((1 << PWM_BITS) - 1)));
}

float readPositionPct() {
#if USE_POT
  // Calibrate these two raw readings with the finger straight and fully curled.
  const int RAW_STRAIGHT = 900, RAW_CURLED = 3000;
  float pct = 100.0f * (analogRead(POT_PIN) - RAW_STRAIGHT) / (RAW_CURLED - RAW_STRAIGHT);
  return constrain(pct, 0.0f, 100.0f);
#else
  return -1.0f;
#endif
}

void relax(const char* why) {
  mode = RELAXED;
  integ = 0;
  setDuty(0);
  Serial.printf("relaxed (%s)\n", why);
}

void printStatus() {
  const char* names[] = {"relaxed", "flexing", "holding", "position"};
  Serial.printf("mode=%s duty=%.0f%% heat=%.2f/%.1f lockout=%d pos=%.0f%%\n",
                names[mode], applied * 100, heat, HEAT_LIMIT, cooling_lockout,
                readPositionPct());
}

void handleLine(String line) {
  line.trim();
  if (line.length() == 0) return;
  char c = line.charAt(0);
  long arg = line.length() > 1 ? line.substring(1).toInt() : -1;
  uint32_t now = millis();
  switch (c) {
    case 'f':
      mode = FLEXING;
      flex_until = now + (arg > 0 ? (uint32_t)arg : FLEX_MS);
      if (powered_since == 0) powered_since = now;
      Serial.println("flexing");
      break;
    case 'r':
      relax("command");
      break;
    case 'h':
      hold_duty = constrain(arg, 0, 100) / 100.0f;
      mode = HOLDING;
      if (powered_since == 0) powered_since = now;
      Serial.printf("holding at %.0f%%\n", hold_duty * 100);
      break;
    case 'p':
#if USE_POT
      target_pct = constrain(arg, 0, 100);
      mode = POSITION;
      if (powered_since == 0) powered_since = now;
      Serial.printf("target %.0f%%\n", target_pct);
#else
      Serial.println("p needs USE_POT 1 and a knuckle pot");
#endif
      break;
    case 's':
      printStatus();
      break;
    default:
      Serial.println("commands: f [ms] | r | h <0-100> | p <0-100> | s");
  }
}

void setup() {
  Serial.begin(115200);
  ledcAttach(MUSCLE_PIN, PWM_HZ, PWM_BITS);
  setDuty(0);
#if USE_POT
  analogReadResolution(12);
#endif
  last_ms = millis();
  Serial.println("muscle_finger ready. Type ? for commands.");
}

void loop() {
  static String buf;
  while (Serial.available()) {
    char ch = (char)Serial.read();
    if (ch == '\n' || ch == '\r') { handleLine(buf); buf = ""; }
    else buf += ch;
  }

  uint32_t now = millis();
  float dt = (now - last_ms) / 1000.0f;
  last_ms = now;

  // Decide what the wire should get this tick.
  float want = 0.0f;
  switch (mode) {
    case RELAXED: want = 0; break;
    case FLEXING:
      want = MAX_DUTY;
      if ((int32_t)(now - flex_until) >= 0) { mode = HOLDING; hold_duty = HOLD_DUTY; }
      break;
    case HOLDING: want = hold_duty; break;
    case POSITION: {
      // PI control on the pot. Gains are guesses; start low.
      float err = target_pct - readPositionPct();
      integ = constrain(integ + err * dt, -200.0f, 200.0f);
      want = 0.02f * err + 0.004f * integ;
      break;
    }
  }

  // Heat budget and hard timeout.
  heat += (applied - heat / COOL_TAU_S) * dt;
  if (heat < 0) heat = 0;
  if (heat > HEAT_LIMIT) cooling_lockout = true;
  if (cooling_lockout && heat < HEAT_RESUME) cooling_lockout = false;
  if (cooling_lockout) want = 0;

  if (mode == RELAXED) powered_since = 0;
  if (powered_since && now - powered_since > MAX_POWERED_MS) relax("20 s limit");
  else setDuty(want);

  delay(5);
}
