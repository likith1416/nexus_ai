#!/usr/bin/env python3
"""
=============================================================================
AI SMART HOME - ARDUINO USB SERIAL BRIDGE
=============================================================================
This bridge listens to device state changes on the local Smart Home Backend
(http://localhost:8080/api/devices) and sends commands over USB Serial to the
connected Arduino Uno / Nano / Mega.

Usage:
    1. Connect Arduino via USB cable to your Mac/PC.
    2. Upload arduino_smart_home.ino via Arduino IDE.
    3. Install pyserial:
         pip install pyserial requests
    4. Run this bridge:
         python3 hardware-optional/serial_bridge.py
=============================================================================
"""

import sys
import time
import glob
import json

try:
    import serial
    import requests
except ImportError:
    print("=" * 65)
    print("MISSING DEPENDENCIES")
    print("Please install pyserial and requests to run the hardware bridge:")
    print("    pip3 install pyserial requests")
    print("=" * 65)
    sys.exit(1)

API_URL = "http://localhost:8080/api/devices"
BAUD_RATE = 9600

def find_arduino_port():
    """Detect common Arduino serial ports on macOS, Linux, and Windows."""
    if sys.platform.startswith('darwin'):
        # macOS
        ports = glob.glob('/dev/cu.usbmodem*') + glob.glob('/dev/cu.usbserial*')
    elif sys.platform.startswith('linux'):
        # Linux / Raspberry Pi
        ports = glob.glob('/dev/ttyACM*') + glob.glob('/dev/ttyUSB*')
    elif sys.platform.startswith('win'):
        # Windows
        import serial.tools.list_ports
        ports = [p.device for p in serial.tools.list_ports.comports()]
    else:
        ports = []
    
    return ports[0] if ports else None

def main():
    print("=" * 65)
    print("🔌 AI SMART HOME -> ARDUINO USB SERIAL BRIDGE")
    print("=" * 65)

    port = None
    if len(sys.argv) > 1:
        port = sys.argv[1]
    else:
        print("[*] Scanning for connected Arduino USB device...")
        port = find_arduino_port()

    if not port:
        print("[!] No Arduino port automatically detected.")
        print("[!] Please specify your port manually, for example:")
        print("    python3 serial_bridge.py /dev/cu.usbmodem1101   (macOS)")
        print("    python3 serial_bridge.py COM3                  (Windows)")
        sys.exit(1)

    print(f"[+] Found Arduino port: {port}")
    print(f"[+] Connecting at {BAUD_RATE} baud...")

    try:
        ser = serial.Serial(port, BAUD_RATE, timeout=1)
        time.sleep(2) # Wait for Arduino auto-reset
        print("[✓] Arduino connected and synchronized!")
    except Exception as e:
        print(f"[✕] Could not open port {port}: {e}")
        sys.exit(1)

    # Track last known states to only send commands on change
    last_states = {'LIGHT': None, 'FAN': None}

    print(f"[+] Polling Smart Home API at {API_URL}...")
    print("[+] Perform hand gestures in front of webcam or click dashboard controls.\n")

    try:
        while True:
            try:
                resp = requests.get(API_URL, timeout=1.5)
                if resp.status_code == 200:
                    devices = resp.json()
                    current_states = {}
                    for d in devices:
                        current_states[d.get('deviceType')] = d.get('status')

                    # Check LIGHT
                    light_status = current_states.get('LIGHT')
                    if light_status and light_status != last_states['LIGHT']:
                        cmd = f"LIGHT_{light_status}\n"
                        ser.write(cmd.encode('utf-8'))
                        ser.flush()
                        print(f"⚡ [HARDWARE] Light -> {light_status} (Sent: {cmd.strip()})")
                        last_states['LIGHT'] = light_status

                    # Check FAN
                    fan_status = current_states.get('FAN')
                    if fan_status and fan_status != last_states['FAN']:
                        cmd = f"FAN_{fan_status}\n"
                        ser.write(cmd.encode('utf-8'))
                        ser.flush()
                        print(f"🌀 [HARDWARE] Fan/Motor -> {fan_status} (Sent: {cmd.strip()})")
                        last_states['FAN'] = fan_status

            except requests.RequestException:
                pass # Backend temporarily restarting or busy

            # Read any serial replies from Arduino
            if ser.in_waiting > 0:
                line = ser.readline().decode('utf-8', errors='ignore').strip()
                if line:
                    print(f"    [Arduino ACK] {line}")

            time.sleep(0.15) # Poll every 150ms for responsive hardware reaction

    except KeyboardInterrupt:
        print("\n[*] Bridge stopped by user.")
        ser.close()

if __name__ == "__main__":
    main()
