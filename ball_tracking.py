from collections import deque
import cv2
import imutils
import numpy as np
import time

# --- Camera ---
cap = cv2.VideoCapture(0)

lower = np.array([8, 160, 160])
upper = np.array([18, 255, 255])
buffer = 20

pts = deque(maxlen=buffer)

time.sleep(2.0)

# --- FPS ---
prev_time = time.time()
fps_history = deque(maxlen=10)   # smoothing window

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

    frame = imutils.resize(frame, width=600)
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
            center = (int(x), int(y))
            cv2.circle(frame, center, int(radius), (0, 255, 255), 2)
            cv2.circle(frame, center, 5, (0, 0, 255), -1)
            pts.appendleft(center)

    # loop over tracked points
    for i in range(1, len(pts)):
        if pts[i - 1] is None or pts[i] is None:
            continue
        thickness = int(np.sqrt(buffer / float(i + 1)) * 2.5)
        cv2.line(frame, pts[i - 1], pts[i], (0, 0, 255), thickness)

    # --- Draw smoothed FPS ---
    cv2.putText(frame, f"FPS: {smooth_fps:.1f}", (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)

    cv2.imshow("Frame", frame)
    cv2.imshow("Mask", mask)
    key = cv2.waitKey(1) & 0xFF

    if key == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
