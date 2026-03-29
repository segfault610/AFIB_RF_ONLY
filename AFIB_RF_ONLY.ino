#include "rf_model_split.h"

// Update this to match the actual number of features your model expects
#define NUM_FEATURES 10 

double input_features[NUM_FEATURES];
double rf_probabilities[2] = {0, 0};

void setup() {
  Serial.begin(115200);
  while (!Serial); // Wait for Serial Monitor to open
  delay(2000);
  
  Serial.println("\n========================================");
  Serial.println("   ESP32-S3 AFib Random Forest Core     ");
  Serial.println("========================================");
  Serial.print("Model Complexity: 26 Parts, 100+ Globals\n");
  Serial.println("Ready for input. Send features as: f1,f2,f3...");
  Serial.println("----------------------------------------");
}

void loop() {
  // Check if data is being sent from the laptop
  if (Serial.available() > 0) {
    
    // 1. Parse the incoming serial data
    for (int i = 0; i < NUM_FEATURES; i++) {
      input_features[i] = Serial.parseFloat();
      
      // Consume the comma or newline between numbers
      if (Serial.peek() == ',' || Serial.peek() == '\n' || Serial.peek() == '\r') {
        Serial.read();
      }
    }

    Serial.println("\n>>> Received New Feature Set.");
    Serial.println(">>> Running RF Inference...");

    // 2. Measure Execution Time
    uint32_t startTime = micros(); 
    
    // Execute the chunked Random Forest
    score(input_features, rf_probabilities); 
    
    uint32_t endTime = micros();
    float executionTimeMs = (endTime - startTime) / 1000.0;

    // 3. Output Results
    Serial.println("----------------------------------------");
    Serial.print("  Normal Probability: "); Serial.println(rf_probabilities[0], 4);
    Serial.print("  AFib Probability:   "); Serial.println(rf_probabilities[1], 4);
    Serial.print("  Inference Latency:  "); Serial.print(executionTimeMs, 3); Serial.println(" ms");
    Serial.println("----------------------------------------");

    if (rf_probabilities[1] > 0.5) {
      Serial.println("  RESULT: [ 🚨 AFib Detected ]");
    } else {
      Serial.println("  RESULT: [ ✅ Normal Sinus Rhythm ]");
    }
    
    Serial.println("Waiting for next sample...");
    
    // Clear any remaining junk in the buffer
    while(Serial.available() > 0) Serial.read();
  }
}
