
import whisper


class SpeechToText:

    def __init__(self, model_name="tiny"):
        print(f"Loading Whisper model: {model_name}")
        self.model = whisper.load_model(model_name)
        print("Whisper model loaded successfully.")

    def transcribe(self, audio_path):
        result = self.model.transcribe(
            audio_path,
            fp16=False
        )

        return result["text"].strip()


if __name__ == "__main__":

    stt = SpeechToText(model_name="tiny")

    audio_file = r"C:\Users\Admin\Downloads\cvdfe.mp3"

    transcription = stt.transcribe(audio_file)

    print("\nTRANSCRIPTION:")
    print(transcription)

if __name__ == "__main__":

    audio_path = "audio_recordings/recording_20261209_121114.wav"

    speech = SpeechToText(model_name="tiny")

    text = speech.transcribe(audio_path)

    print("\nTranscription:")
    print(text)