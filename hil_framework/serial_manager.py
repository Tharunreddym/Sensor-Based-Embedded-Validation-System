"""
serial_manager.py

Handles live UART communication with STM32 hardware using pyserial.
This replaces manual Tera Term capture for the embedded validation framework.
"""

from pathlib import Path
from typing import List, Optional
import time

import serial


class SerialManager:
    def __init__(self, port: str, baud_rate: int = 115200, timeout: float = 1.0) -> None:
        self.port = port
        self.baud_rate = baud_rate
        self.timeout = timeout

    def capture_lines(
            self,
            duration_seconds: int,
            save_path: Optional[str | Path] = None,
    ) -> List[str]:
        lines: List[str] = []

        print(f"Opening serial port: {self.port}")
        print(f"Baud rate: {self.baud_rate}")
        print(f"Capture duration: {duration_seconds} seconds")

        start_time = time.time()

        with serial.Serial(
                port=self.port,
                baudrate=self.baud_rate,
                timeout=self.timeout,
        ) as ser:
            time.sleep(1)

            while time.time() - start_time < duration_seconds:
                raw_line = ser.readline()

                if not raw_line:
                    continue

                decoded_line = raw_line.decode("utf-8", errors="replace").strip()

                if decoded_line:
                    print(decoded_line)
                    lines.append(decoded_line)

        if save_path:
            path = Path(save_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
            print(f"\nSaved UART capture to: {path}")

        return lines