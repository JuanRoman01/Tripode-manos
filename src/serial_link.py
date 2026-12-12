import time

import serial


class ArduinoLink:

    def __init__(self, port, baudrate):
        self._ser = serial.Serial(port, baudrate, timeout=0.01)
        time.sleep(2)                 # el Arduino se reinicia al abrir el puerto
        self._ser.reset_input_buffer()
        self._last_angle = None

    def send_angle(self, angle):
        angle = int(angle)
        if angle == self._last_angle:
            return
        self._ser.write(f"A{angle}\n".encode())
        self._last_angle = angle

    def close(self):
        if self._ser.is_open:
            self._ser.close()
