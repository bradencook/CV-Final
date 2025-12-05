#!/usr/bin/env python3
from collections import deque
import cv2
import imutils
import numpy as np
import pigpio
import time

# ---------------------------------------
# Servo configuration (YOUR VALUES)
# ---------------------------------------
PAN_PIN = 14
TILT_PIN = 15

MIN_PAN  = 600
MAX_PAN  = 2400

MIN_TILT = 1300
MAX_TILT = 1900

# Start at midpoint
pan_pw  = (MIN_PAN  + MAX_PAN)  // 2
tilt_pw = (MIN_TILT + MAX_TILT) // 2

# Adjust how fast servos move toward target
PAN_STEP  = 5      # μs per frame
TILT_STEP = 5

# Dead zone: ball must leave this box before servos move
DEAD_ZONE = 25

# ---------------------------------------
# Initialize pigpio
# ---------------------------------------
pi = pigpio.pi()
if not pi.connected:
    print("Failed to connect to pigpio daemon.")
    exit(1)

pi.set_servo_pulsewidth(PAN_PIN, pan_pw)
pi.set_servo_pulsewidth(TILT_PIN, tilt_pw)

# ---------------------------------------
# Camera setup (optimized for Pi Zero)
# ---------------------------------------
cap = cv2.VideoCapture(0)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 320)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 240)

FRAME_W = 320
FRAME_H = 240
center_x = FRAME_W // 2
center_y = FRAME_H // 2

# ---------------------------------------
# Ball color HSV range
# ---------------------------------------
lower = np.array([8, 160, 160])
upper = np.array([18, 255, 255])

pts = deque(maxlen=20)

time.sleep(2.0)

print("Tracking started... press 'q' to quit")

# ---------------------------------------
# Main Loop
# ---------------------------------------
while True:
    ret, frame = cap.read()
    if not ret:
        continue

    # Lightweight blur → faster on Pi Zero
    blurred = cv2.GaussianBlur(frame, (5, 5), 0)
    hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)

    mask = cv2.inRange(hsv, lower, upper)
    mask = cv2.erode(mask, None, iterations=1)
    mask = cv2.dilate(mask, None, iterations=1)

    cnts = cv2.findContours(mask.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cnts = imutils.grab_contours(cnts)

    ball_found = False

    if len(cnts) > 0:
        c = max(cnts, key=cv2.contourArea)
        (x, y), radius = cv2.minEnclosingCircle(c)

        if radius > 5:
            ball_found = True
            x = int(x)
            y = int(y)
            pts.appendleft((x, y))

            cv2.circle(frame, (x, y), int(radius), (0, 255, 255), 2)
            cv2.circle(frame, (x, y), 5, (0, 0, 255), -1)

            # ---------------------------------------
            # Servo control logic
            # ---------------------------------------

            dx = x - center_x
            dy = y - center_y

            # -------- PAN (left/right) --------
            # Your servo was inverted → match manual script
            if abs(dx) > DEAD_ZONE:
                if dx < 0:         # ball is LEFT → decrease pulse
                    pan_pw = max(MIN_PAN, pan_pw - PAN_STEP)
                else:              # ball is RIGHT → increase pulse
                    pan_pw = min(MAX_PAN, pan_pw + PAN_STEP)

            # -------- TILT (up/down) --------
            # (Leave unchanged unless you found tilt inverted too)
            if abs(dy) > DEAD_ZONE:
                if dy < 0:         # ball is ABOVE center → tilt up
                    tilt_pw = min(MAX_TILT, tilt_pw + TILT_STEP)
                else:              # ball is BELOW center → tilt down
                    tilt_pw = max(MIN_TILT, tilt_pw - TILT_STEP)

            # Apply servo movements
            pi.set_servo_pulsewidth(PAN_PIN, pan_pw)
            pi.set_servo_pulsewidth(TILT_PIN, tilt_pw)

    # Draw tracking line (optional)
    for i in range(1, len(pts)):
        if pts[i - 1] is None or pts[i] is None:
            continue
        cv2.line(frame, pts[i - 1], pts[i], (0, 0, 255), 2)

    # Display
    cv2.imshow("Frame", frame)
    cv2.imshow("Mask", mask)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# ---------------------------------------
# Cleanup
# ---------------------------------------
cap.release()
cv2.destroyAllWindows()
pi.set_servo_pulsewidth(PAN_PIN, 0)
pi.set_servo_pulsewidth(TILT_PIN, 0)
pi.stop()
print("Tracking stopped.")
