#!/usr/bin/env python3
import pigpio
import sys

# Servo GPIO pins
PAN_PIN = 14
TILT_PIN = 15

# Servo pulse range
MIN_TILT = 1300      # microseconds
MAX_TILT = 1900

MIN_PAN = 600
MAX_PAN = 2400



# Step size per command
STEP = 50         # microseconds

pi = pigpio.pi()
if not pi.connected:
    print("Failed to connect to pigpio daemon.")
    sys.exit(1)

# Start centered
pan_pw = (MAX_PAN + MIN_PAN) // 2
tilt_pw = (MAX_TILT + MIN_TILT) // 2

pi.set_servo_pulsewidth(PAN_PIN, pan_pw)
pi.set_servo_pulsewidth(TILT_PIN, tilt_pw)

print("Manual Pan/Tilt Control")
print("Controls:")
print("  a = pan left")
print("  d = pan right")
print("  w = tilt up")
print("  s = tilt down")
print("  c = center both")
print("  q = quit")
print("-------------------------")

while True:
    key = input("> ").strip().lower()

    if key == "a":
        pan_pw = min(MAX_PAN, pan_pw + STEP)
        pi.set_servo_pulsewidth(PAN_PIN, pan_pw)
        print(f"Pan: {pan_pw}")

    elif key == "d":
        pan_pw = max(MIN_PAN, pan_pw - STEP)
        pi.set_servo_pulsewidth(PAN_PIN, pan_pw)
        print(f"Pan: {pan_pw}")

    elif key == "w":
        tilt_pw = min(MAX_TILT, tilt_pw + STEP)
        pi.set_servo_pulsewidth(TILT_PIN, tilt_pw)
        print(f"Tilt: {tilt_pw}")

    elif key == "s":
        tilt_pw = max(MIN_TILT, tilt_pw - STEP)
        pi.set_servo_pulsewidth(TILT_PIN, tilt_pw)
        print(f"Tilt: {tilt_pw}")

    elif key == "c":
        pan_pw = (MAX_PAN + MIN_PAN) // 2
        tilt_pw = (MAX_TILT + MIN_TILT) // 2
        pi.set_servo_pulsewidth(PAN_PIN, pan_pw)
        pi.set_servo_pulsewidth(TILT_PIN, tilt_pw)
        print("Centered.")

    elif key == "q":
        break

    else:
        print("Invalid key")

# Cleanup
pi.set_servo_pulsewidth(PAN_PIN, 0)
pi.set_servo_pulsewidth(TILT_PIN, 0)
pi.stop()
print("Exiting.")
