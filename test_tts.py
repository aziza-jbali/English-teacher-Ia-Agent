# from tts import generate_speech

# test_text = """
# You're doing a great job!

# Don't worry about making mistakes.
# Every mistake is an opportunity to learn.

# Take your time, keep practicing,
# and let's improve your English together!
# """

# try:
#     audio_file = generate_speech(test_text)

#     print("\nSpeech generated successfully!")
#     print("Audio file:", audio_file)

# except Exception as e:
#     print("\nTTS ERROR:", e)


















from tts import generate_speech

text = """
Good morning!

I am JARVIS, your English learning assistant.

Welcome back.
Let's continue improving your English together.
"""

try:
    audio_file = generate_speech(text)

    print("JARVIS is ready!")
    print("Audio:", audio_file)

except Exception as e:
    print("TTS ERROR:", e)
