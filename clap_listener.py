import pyaudio
import struct
import time
import sys
import subprocess
from pathlib import Path

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

CHUNK = 256
FORMAT = pyaudio.paInt16
CHANNELS = 1
RATE = 16000

CLAP_THRESHOLD = 2500

CLAP_INTERVAL = 1.2
CLAP_DEBOUNCE = 0.18
CLAP_COOLDOWN = 3.0

# --------------------------------------------------
# PROJECT PATH
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent
APP_PATH = PROJECT_DIR / "app.py"

# --------------------------------------------------
# AUDIO DETECTION
# --------------------------------------------------


def calculate_volume(data):
    samples = struct.unpack("<" + "h" * (len(data) // 2), data)

    if not samples:
        return 0

    return (sum(sample * sample for sample in samples) / len(samples)) ** 0.5


# --------------------------------------------------
# LAUNCH ENGLISH TUTOR
# --------------------------------------------------

tutor_process = None


def launch_tutor():
    global tutor_process

    if tutor_process is not None and tutor_process.poll() is None:
        print("Tutor is already running!")
        return

    if not APP_PATH.exists():
        print("ERROR: app.py was not found!")
        return

    print("Launching English Tutor...")

    tutor_process = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "app.py"],
        cwd=str(PROJECT_DIR),
        creationflags=subprocess.CREATE_NEW_CONSOLE,
    )

    print("English Tutor launched!")


# --------------------------------------------------
# MICROPHONE INITIALIZATION
# --------------------------------------------------

audio = pyaudio.PyAudio()

stream = audio.open(
    format=FORMAT, channels=CHANNELS, rate=RATE, input=True, frames_per_buffer=CHUNK
)

print("--------------------------------")
print("AVA CLAP LISTENER")
print("--------------------------------")
print("Microphone ready!")
print("Waiting for two claps...")

clap_count = 0
last_clap_time = 0
last_peak_time = 0
last_trigger_time = 0

# --------------------------------------------------
# MAIN LOOP
# --------------------------------------------------

try:
    while True:
        data = stream.read(CHUNK, exception_on_overflow=False)

        volume = calculate_volume(data)
        current_time = time.monotonic()

        if volume > CLAP_THRESHOLD:
            # Prevent counting one clap multiple times
            if current_time - last_peak_time < CLAP_DEBOUNCE:
                continue

            last_peak_time = current_time

            # Prevent repeated activation
            if current_time - last_trigger_time < CLAP_COOLDOWN:
                continue

            # Count two claps
            if current_time - last_clap_time <= CLAP_INTERVAL:
                clap_count += 1
            else:
                clap_count = 1

            last_clap_time = current_time

            print(f"Clap detected! Count: {clap_count}")

            if clap_count >= 2:
                print("Two claps detected!")
                print("AVA is activating...")

                clap_count = 0
                last_trigger_time = current_time

                launch_tutor()

except KeyboardInterrupt:
    print("\nAVA listener stopped.")

finally:
    stream.stop_stream()
    stream.close()
    audio.terminate()
