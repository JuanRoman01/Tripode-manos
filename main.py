import time

import cv2
import yaml

from src.gesture import HandPointDetector
from src.pid import PID, clamp
from src.serial_link import ArduinoLink
from src.video import FrameGrabber

MAX_DT = 0.1   

def load_config(path="config.yaml"):
    with open(path, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)

def draw_overlay(frame, state, angle, fps):
    height, width = frame.shape[:2]
    color = (0, 255, 0) if state.pointing else (0, 0, 255)
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(frame, f"Gesto: {state.direction}", (10, 30), font, 0.8, color, 2)
    cv2.putText(frame, f"Error: {state.error:+.2f}", (10, 60), font, 0.7, color, 2)
    cv2.putText(frame, f"Servo: {angle:.0f} deg", (10, 90), font, 0.7, (255, 255, 0), 2)
    cv2.putText(frame, f"FPS: {fps:.1f}", (10, 120), font, 0.7, (255, 255, 255), 2)

    center_x, bar_y, half = width // 2, height - 30, 150
    cv2.line(frame, (center_x - half, bar_y), (center_x + half, bar_y), (255, 255, 255), 2)
    cv2.circle(frame, (center_x + int(state.error * half), bar_y), 8, color, -1)


def main():
    cfg = load_config()
    width, height = cfg["img_width"], cfg["img_height"]
    angle_min, angle_max = cfg["angulo_min"], cfg["angulo_max"]
    direction_sign = -1.0 if cfg["invertir_giro"] else 1.0

    grabber = link = detector = None
    try:
        detector = HandPointDetector(cfg["deadzone"], cfg["suavizado_alpha"])
        link = ArduinoLink(cfg["serial_port"], cfg["baudrate"])
        grabber = FrameGrabber(cfg["camera_url"])
        pid = PID(**cfg["pid"])

        angle = float(cfg["angulo_inicial"])
        link.send_angle(angle)
        last_time = time.perf_counter()
        fps = 0.0

        while True:
            frame = grabber.read()
            if frame is None:
                if cv2.waitKey(1) == 27:
                    break
                continue

            frame = cv2.resize(frame, (width, height))
           # frame = cv2.flip(frame, 1)                     # vista tipo espejo
            filtered = cv2.GaussianBlur(frame, (5, 5), 0)

            state = detector.process(filtered)

            now = time.perf_counter()
            dt = min(now - last_time, MAX_DT)
            last_time = now
            if dt > 0:
                fps = 0.9 * fps + 0.1 / dt if fps else 1.0 / dt

            if not state.pointing:
                pid.reset()
            velocity = pid.update(state.error, dt) * direction_sign  
            angle = clamp(angle + velocity * dt, angle_min, angle_max)
            link.send_angle(round(angle))

            detector.draw(frame, state)
            draw_overlay(frame, state, angle, fps)
            cv2.imshow("Tripode Inteligente - Control gestual", frame)
            if cv2.waitKey(1) == 27:
                break
    except (RuntimeError, OSError) as error:
        print(f"Error: {error}")
    except KeyboardInterrupt:
        pass
    finally:
        if grabber is not None:
            grabber.release()
        if link is not None:
            link.close()
        if detector is not None:
            detector.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
