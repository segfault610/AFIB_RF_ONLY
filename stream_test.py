import serial
import pandas as pd
import time
import sys

# --- CONFIGURATION ---
PORT = '/dev/ttyACM0'  # Check with 'arduino-cli board list'
BAUD = 115200
CSV_FILE = 'test_data.csv'  # Your dataset file
NUM_SAMPLES = 50           # Number of rows to test
# ---------------------

def run_test():
    try:
        # 1. Load your test data
        df = pd.read_csv(CSV_FILE)
        # Assuming last column is the 'label' (0 for Normal, 1 for AFib)
        features = df.iloc[:, :-1]
        labels = df.iloc[:, -1]
        
        print(f"--- Loaded {len(df)} samples from {CSV_FILE} ---")
    except Exception as e:
        print(f"Error loading CSV: {e}")
        return

    try:
        # 2. Open Serial Connection
        ser = serial.Serial(PORT, BAUD, timeout=2)
        time.sleep(2) # Wait for ESP32 to reboot
        ser.flushInput()
        print(f"--- Connected to ESP32 on {PORT} ---")
    except Exception as e:
        print(f"Could not open serial port: {e}")
        return

    correct_predictions = 0
    
    print("\nStarting On-Device Validation...\n")
    print(f"{'Sample':<8} | {'True Label':<12} | {'ESP32 Pred':<12} | {'Latency':<10}")
    print("-" * 55)

    for i in range(min(NUM_SAMPLES, len(features))):
        # Convert row to comma-separated string
        row_data = ",".join(map(str, features.iloc[i].values)) + "\n"
        
        # 3. Send to ESP32
        ser.write(row_data.encode())
        
        # 4. Wait for response
        response = ""
        while "RESULT:" not in response:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line:
                response += line + " "
            if "Latency:" in line:
                latency = line.split("Latency:")[1].strip()

        # 5. Parse Prediction
        true_label = "AFib" if labels.iloc[i] == 1 else "Normal"
        esp32_pred = "AFib" if "AFib Detected" in response else "Normal"
        
        if true_label == esp32_pred:
            correct_predictions += 1
            status = "✅"
        else:
            status = "❌"

        print(f"{i+1:<8} | {true_label:<12} | {esp32_pred:<12} | {latency:<10} {status}")
        
        # Small delay to let the ESP32 breathe
        time.sleep(0.1)

    # 6. Final Report
    accuracy = (correct_predictions / NUM_SAMPLES) * 100
    print("-" * 55)
    print(f"\nFINAL ON-DEVICE ACCURACY: {accuracy:.2f}%")
    ser.close()

if __name__ == "__main__":
    run_test()
