#define RELAY_PIN 7
bool initialized = false;

void setup() {
  Serial.begin(9600);
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, LOW); // Start locked
  delay(2000);                   // Wait for serial to stabilize
  initialized = true;            // Ready to accept commands
}

void loop() {
  if (initialized && Serial.available() > 0) {
    char data = Serial.read();
    if (data == 'a') {          // Only unlock if 'a' is received
      digitalWrite(RELAY_PIN, HIGH); // Unlock
      delay(5000);                   // Keep unlocked for 5 seconds
      digitalWrite(RELAY_PIN, LOW);  // Lock again
    }
  }
}