import serial
import time

PORT = "COM7"
BAUD = 115200

print(f"Opening {PORT} at {BAUD} baud...")

with serial.Serial(PORT, BAUD, timeout=1) as ser:
    print("Serial port opened successfully.")
    print("Press RESET on STM32 now if no data appears.\n")

    start_time = time.time()

    while time.time() - start_time < 15:
        line = ser.readline().decode("utf-8", errors="replace").strip()

        if line:
            print(line)

print("\nConnection test completed.")