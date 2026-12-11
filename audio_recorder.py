
import pyaudio
import wave
import threading
from pathlib import Path
from datetime import datetime


def record_audio(
    output_path=None,
    max_duration=1800,
    stop_event=None,
    sample_rate=16000,
    channels=1,
    chunk=1024
):
    """
    Record microphone audio and save it as a WAV file.

    Recording stops when:
    - stop_event is set.
    - max_duration is reached.

    Returns:
        str: Path to the recorded WAV file.
    """

    if max_duration <= 0:
        raise ValueError("max_duration must be positive.")

    # Enforce the 30-minute maximum.
    max_duration = min(max_duration, 1800)

    if stop_event is None:
        stop_event = threading.Event()

    # Generate an output filename if none is provided.
    if output_path is None:
        folder = Path("audio_recordings")
        folder.mkdir(parents=True, exist_ok=True)

        filename = datetime.now().strftime(
            "recording_%Y%m%d_%H%M%S.wav"
        )

        output_path = folder / filename

    else:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

    audio = pyaudio.PyAudio()
    stream = None

    try:
        sample_format = pyaudio.paInt16

        stream = audio.open(
            format=sample_format,
            channels=channels,
            rate=sample_rate,
            input=True,
            frames_per_buffer=chunk
        )

        sample_width = audio.get_sample_size(sample_format)

        print("Recording started...")
        print("Press Enter to stop recording.")

        start_time = datetime.now()

        # Write audio directly to the WAV file.
        # This avoids keeping the entire recording in RAM.
        with wave.open(str(output_path), "wb") as wav_file:

            wav_file.setnchannels(channels)
            wav_file.setsampwidth(sample_width)
            wav_file.setframerate(sample_rate)

            while not stop_event.is_set():

                elapsed = (
                    datetime.now() - start_time
                ).total_seconds()

                if elapsed >= max_duration:
                    break

                data = stream.read(
                    chunk,
                    exception_on_overflow=False
                )

                wav_file.writeframesraw(data)

        print("Recording finished.")
        print(f"Duration: {elapsed:.1f} seconds")
        print(f"Saved to: {output_path}")

        return str(output_path)

    finally:
        if stream is not None:
            if stream.is_active():
                stream.stop_stream()

            stream.close()

        audio.terminate()


if __name__ == "__main__":

    stop_event = threading.Event()

    def wait_for_stop():
        input()
        stop_event.set()

    threading.Thread(
        target=wait_for_stop,
        daemon=True
    ).start()

    recorded_file = record_audio(
        max_duration=1800,
        stop_event=stop_event
    )

    print("Audio file:", recorded_file)
