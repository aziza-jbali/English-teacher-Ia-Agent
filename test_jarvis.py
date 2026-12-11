import asyncio
import edge_tts


async def test_voice(name, voice, text):
    communicate = edge_tts.Communicate(text, voice, rate="-15%", pitch="-15Hz")
    await communicate.save(name)


async def main():
    text = """
    Good evening.
    All systems are operational.
    I am ready to assist you.
    What would you like me to do?
    """

    await test_voice("jarvis_british.mp3", "en-GB-ThomasNeural", text)

    await test_voice("jarvis_american.mp3", "en-US-GuyNeural", text)

    print("Both voice tests are ready!")


asyncio.run(main())
