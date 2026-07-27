import argparse
import time
import serial
import glob
import os


def find_serial_port():
    ports = sorted(glob.glob("/dev/cu.usbmodem*"))
    if not ports:
        raise Exception("No USB modem found")
    return ports[0]
# change to hardcoded value to automatic detection

def measure_sample_rate(serial, duration=5):
    serial.reset_input_buffer()
    count = 0
    t0 = None
    while True:
        line = serial.readline().decode("utf-8", errors="ignore").strip()
        if not line:
            continue
        if t0 is None:
            t0 = time.perf_counter()
        count += 1
        elapsed = time.perf_counter() - t0
        if elapsed >= duration:
            fs = count / elapsed
            print(f"Sample rate = {fs:.1f} Hz")
            return fs

def record_pressure(serial, filename, duration):
    serial.reset_input_buffer()
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    t0 = None
    with open(filename, "w") as f:
        while True:
            line = ser.readline().decode("utf-8", errors="ignore").strip()
            if not line:
                continue
            if t0 is None:
                t0 = time.perf_counter()
            elapsed = time.perf_counter() - t0
            if elapsed >= duration:
                break
            f.write(f"{line}\n")
            f.flush()
    print(f"Saved to {filename}")



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Record output voltage triggered by pressing pressure sensors')
    parser.add_argument("--duration", type=float, default=5, help="Total duration of recording in seconds")
    parser.add_argument("--filepath", required=True, help="Path to output file")
    parser.add_argument("--baudrate", type=int, default=115200)
    args = parser.parse_args()

    port = find_serial_port()

    print(f"Connecting to {port}...")
    ser = serial.Serial(port, args.baudrate, timeout=1)
    time.sleep(2)
    #measure_sample_rate(ser)
    input("Press Enter to start recording...")
    record_pressure(ser, args.filepath, args.duration)
    ser.close()
