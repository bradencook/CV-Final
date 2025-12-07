import cv2
import imutils
import numpy as np
import time
import serial
from collections import deque

# Serial connection configuration

ser = serial.Serial("/dev/cu.usbmodem1101", 115200) 

# Servo configuration
MIN_PAN  = 0
MAX_PAN  = 180

MIN_TILT = 45
MAX_TILT = 135

# Start at midpoint
pan_pw  = (MIN_PAN  + MAX_PAN)  // 2
tilt_pw = (MIN_TILT + MAX_TILT) // 2
ser.write(f"{pan_pw, tilt_pw}\n".encode("utf-8"))

# Adjust how fast servos move toward target
PAN_STEP  = 1      
TILT_STEP = 1

# Dead zone: ball must leave this box before servos move
DEAD_ZONE = 25

# Camera setup 
FRAME_W = 640
FRAME_H = 480


cap = cv2.VideoCapture(0)

# Wait for camera to initialize
time.sleep(1)

# Get frame dimensions from camera
cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_W)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)


center_x = FRAME_W // 2
center_y = FRAME_H // 2

# Ball color HSV range
lower = np.array([8, 130, 160])
upper = np.array([20, 255, 255])

# --- FPS ---
prev_time = time.time()
fps_history = deque(maxlen=10)   # smoothing window

print("Tracking started... press 'q' to quit")

# Main Loop
while True:
    ret, frame = cap.read()
    if not ret:
        continue

    # --- Compute instantaneous FPS ---
    now = time.time()
    dt = now - prev_time
    prev_time = now
    fps = 1 / dt if dt > 0 else 0

    # --- Add to smoothing buffer ---
    fps_history.append(fps)
    smooth_fps = sum(fps_history) / len(fps_history)

    # create threshold mask
    blurred = cv2.GaussianBlur(frame, (11, 11), 0)
    hsv = cv2.cvtColor(blurred, cv2.COLOR_BGR2HSV)

    mask = cv2.inRange(hsv, lower, upper)
    mask = cv2.erode(mask, None, iterations=1)
    mask = cv2.dilate(mask, None, iterations=1)

    cnts = cv2.findContours(mask.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cnts = imutils.grab_contours(cnts)

    if len(cnts) > 0:
        c = max(cnts, key=cv2.contourArea)
        (x, y), radius = cv2.minEnclosingCircle(c)

        if radius > 2:
            x = int(x)
            y = int(y)

            cv2.circle(frame, (x, y), int(radius), (0, 255, 255), 2)

            # Servo control logic
            dx = x - center_x
            dy = y - center_y

            if abs(dx) > DEAD_ZONE:
                # scale factor: max step = 5, proportional to distance from center
                step = int((abs(dx) / (FRAME_W // 2)) * 10)  # 10 is max step size
                step = max(1, min(step, 10))  # clamp lateral step between 1 and 10
                if dx > 0:
                    pan_pw = max(MIN_PAN, pan_pw - step)
                else:
                    pan_pw = min(MAX_PAN, pan_pw + step)

            if abs(dy) > DEAD_ZONE:
                step = int((abs(dy) / (FRAME_H // 2)) * 8) # max vertical step size of 8
                step = max(1, min(step, 8))
                if dy < 0:
                    tilt_pw = min(MAX_TILT, tilt_pw + step)
                else:
                    tilt_pw = max(MIN_TILT, tilt_pw - step)

            # Apply servo movements
            ser.write(f"{pan_pw}, {tilt_pw}\n".encode("utf-8"))

    # Display
    # --- Draw smoothed FPS ---
    cv2.putText(frame, f"FPS: {smooth_fps:.1f}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
    cv2.imshow("Frame", frame)
    cv2.imshow("Mask", mask)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# Cleanup
cap.release()
cv2.destroyAllWindows()
print("Tracking stopped.")
