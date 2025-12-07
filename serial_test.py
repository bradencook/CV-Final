import serial
import time


ser = serial.Serial("/dev/cu.usbmodem1101", 115200) 

while True:
    angle = input("Enter servo angles (0-180, 50-135): ")
    ser.write(f"{angle}\n".encode("utf-8"))
    time.sleep(0.1)
