import numpy as np
import sounddevice as sd
import threading
import argparse
from scipy.io.wavfile import write
import time

num_channels = 16
haptic_device_id = 0

# generate sine wave
def generate_pure_sine(tone_duration, amp, freq, channel, sample_rate):
    N = int(tone_duration * sample_rate)
    t = np.arange(N) / sample_rate
    tone = amp* np.sin(2 * np.pi * freq * t)
    peak = np.max(np.abs(tone))
    if peak > 0:
        tone /= peak # prevent distortion
    tone *= amp
    output = np.zeros((N, num_channels))
    output[:, channel-1] = tone
    return output

# produce vibration
def play_tone(signal, samplerate, device_id=None):
    sd.play(signal, samplerate=samplerate, device=device_id)
    sd.wait()

def find_h4():
    for i, dev in enumerate(sd.query_devices()):
        if "H4" in dev["name"]:
            print(f"✓ Found recorder: {dev['name']}")
            return i
    return None

def find_haptic_device():
    for i, dev in enumerate(sd.query_devices()):
        if "MCHStreamer" in dev["name"]:
            print(f"✓ Found haptic device: {dev['name']}")
            return i
    print("✗ MCHStreamer Lite TDM16 not connected.")
    return None

def record(duration, filename, samplerate, channel, device_id):
    print("✓ Recording...")
    audio = sd.rec(int(duration*samplerate),
                   samplerate=samplerate,
                   channels=channel,
                   device=device_id,
                   dtype="float32")
    sd.wait()
    write(filename, samplerate, audio)
    print(f"✓ Recording saved to {filename}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Multi-Speaker Spatialiser with FIXED Device Selection')
    parser.add_argument("--duration", type=float, default=10, help="Total duration of recording in seconds")
    parser.add_argument("--samplerate", type=int, default=48000, help="sampling rate of recording in Hz (96000 by default)")
    #parser.add_argument("--frequency", type=float, help="Frequency of recording in Hz")
    parser.add_argument("--channel", type=int, default = 1, help="Channel")
    parser.add_argument("--amplitude", type=float, default= 0.4, help="Amplitude")
    #parser.add_argument("--saved_filename", type=str, required=True, help="Filename of recording")
    args = parser.parse_args()

    experiments = [
        {"freq": 50, "amp": 0.2},
        {"freq": 50, "amp": 0.4},
        {"freq": 60, "amp": 0.2},
    ]

    for exp in experiments:
        matrix = generate_pure_sine(
            tone_duration=args.duration,
            amp=float(exp["amp"]),
            freq=float(exp["freq"]),
            channel=args.channel,
            sample_rate=args.samplerate
        )

        filename = f"data/1July/{exp["freq"]}Hz_amp{int(exp["amp"] * 10)}/{exp["freq"]}Hz_amp{int(exp["amp"]*10)}.wav"
        extra_time = 0.5
        # recording
        record_device = find_h4()
        if record_device is not None:
            record_thread = threading.Thread(
                target=record,
                #args=(args.duration, args.filename, args.samplerate, record_device)
                args=(args.duration+2*extra_time, filename, args.samplerate, args.channel, record_device)
            )
            record_thread.start()
        else:
            print("✗ Zoom H4 not connected. Playing without recording.")
        time.sleep(extra_time)
        # play vibration
        haptic_device = find_haptic_device()
        if haptic_device is None:
            raise RuntimeError("No 16-channel playback device found.")

        play_tone(matrix, samplerate=args.samplerate, device_id=haptic_device)
        time.sleep(extra_time)

        if record_device is not None:
            record_thread.join()






