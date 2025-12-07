import time
import board
import pwmio
from adafruit_motor import servo
import usb_cdc

# Setup two servos
pwm_x = pwmio.PWMOut(board.GP2, frequency=90)  # Servo for X axis
pwm_y = pwmio.PWMOut(board.GP3, frequency=90)  # Servo for Y axis

servo_x = servo.Servo(pwm_x)
servo_y = servo.Servo(pwm_y)

print("Pico ready, waiting for commands...")

while True:
    if usb_cdc.console.in_waiting > 0:
        line = usb_cdc.console.readline().decode("utf-8").strip()
        try:
            x_angle, y_angle = map(int, line.split(","))
            servo_x.angle = x_angle
            servo_y.angle = y_angle
        except Exception as e:
            print("Invalid command:", line)