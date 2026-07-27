import numpy as np
import sounddevice as sd
import threading
import argparse
from scipy.io.wavfile import write
import time
import os
from itertools import product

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
    stream = sd.OutputStream(
        samplerate=samplerate,
        channels=signal.shape[1],
        device=device_id,
        dtype="float32"
    )
    stream.start()
    stream.write(signal.astype(np.float32))
    stream.stop()
    stream.close()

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

def record(duration, filename, samplerate, device_id):
    recorded = []
    def callback(indata, frames, time_info, status):
        if status:
            print(status)
        recorded.append(indata.copy())
    stream = sd.InputStream(
        samplerate=samplerate,
        channels= 1,
        device=device_id,
        dtype="float32",
        callback=callback
    )
    print("✓ Recording...")
    t0 = time.perf_counter()
    stream.start()
    time.sleep(duration)
    stream.stop()
    stream.close()
    audio = np.concatenate(recorded, axis=0)
    t1 = time.perf_counter()
    print(f"Recording lasted {t1 - t0:.3f} s")
    write(filename, samplerate, audio)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Multi-Speaker Spatialiser with FIXED Device Selection')
    parser.add_argument("--duration", type=float, default=10, help="Total duration of recording in seconds")
    parser.add_argument("--samplerate", type=int, default=48000, help="sampling rate of recording in Hz (96000 by default)")
    parser.add_argument("--channel", type=int, default = 1, help="Channel")
    parser.add_argument("--amplitude", type=float, default= 0.4, help="Amplitude")
    args = parser.parse_args()


    # experiments = [{"freq": f, "amp": 0.1} for f in range(15, 250, 20)]
    frequencies = range(15, 501, 5)
    amplitudes = [0.01, 0.02, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5]
    repetitions = range(1, 4)

    experiments = [
        {"freq": f, "amp": a, "rep": r}
        for f, a, r in product(frequencies, amplitudes, repetitions)
    ]

    #for i, exp in enumerate(experiments):
    for exp in experiments:
        print("freq", exp["freq"], "amp", exp["amp"], "ch", args.channel)
        matrix = generate_pure_sine(
            tone_duration=args.duration,
            amp=float(exp["amp"]),
            freq=float(exp["freq"]),
            channel=args.channel,
            sample_rate=args.samplerate
        )
        # # prepare to save files into a folder
        # folder = f"data/16July_b6/{exp["freq"]}Hz_amp{exp['amp']*10}"
        # if not os.path.exists(folder):
        #     os.makedirs(folder)
        # filename = os.path.join(
        #     folder,
        #     f"{exp['freq']}Hz_amp{exp['amp']*10}_rep{i}.wav"
        # )
        folder = os.path.join(
            "data",
            "16July_b1",
            f"{exp['freq']:03d}Hz",
            f"amp_{exp['amp']:.2f}"
        )
        os.makedirs(folder, exist_ok=True)

        filename = os.path.join(
            folder,
            f"rep{exp['rep']}.wav"
        )

        extra_time = 1.0
        # recording
        record_device = find_h4()
        if record_device is not None:
            record_thread = threading.Thread(
                target=record,
                args=(args.duration+2*extra_time, filename, args.samplerate, record_device)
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

        # wait for 10s for the next recording
        time.sleep(10)
#
# folders = [
#     "data/4July_b8",
#     "data/4July_b9"
# ]
#
# experiments = [{"freq": f, "amp": 0.75} for f in range(20, 252, 2)]
#
# extra_time = 1.0
#
# for root_folder in folders:
#     os.makedirs(root_folder, exist_ok=True)
#     print(f"\n========== Starting sweep: {root_folder} ==========\n")
#     for exp in experiments:
#         freq = exp["freq"]
#         amp = exp["amp"]
#         print(f"freq={freq} Hz, amp={amp}, ch={args.channel}")
#         matrix = generate_pure_sine(
#             tone_duration=args.duration,
#             amp=float(amp),
#             freq=float(freq),
#             channel=args.channel,
#             sample_rate=args.samplerate
#         )
#         folder = os.path.join(
#             root_folder,
#             f"{freq}Hz_amp{int(amp * 10)}"
#         )
#         os.makedirs(folder, exist_ok=True)
#         filename = os.path.join(
#             folder,
#             f"{freq}Hz_amp{int(amp * 10)}.wav"
#         )
#         record_device = find_h4()
#         if record_device is not None:
#             record_thread = threading.Thread(
#                 target=record,
#                 args=(
#                     args.duration + 2 * extra_time,
#                     filename,
#                     args.samplerate,
#                     record_device,
#                 ),
#             )
#             record_thread.start()
#         else:
#             print("✗ Zoom H4 not connected. Playing without recording.")
#         time.sleep(extra_time)
#         # Play vibration
#         haptic_device = find_haptic_device()
#         if haptic_device is None:
#             raise RuntimeError("No 16-channel playback device found.")
#         play_tone(
#             matrix,
#             samplerate=args.samplerate,
#             device_id=haptic_device
#         )
#
#         time.sleep(extra_time)
#         if record_device is not None:
#             record_thread.join()
#
#         print(f"✓ Saved: {filename}")
#         time.sleep(10)
#
#     print(f"\n========== Finished sweep: {root_folder} ==========\n")
#

