from app import elevenlabs

audio = elevenlabs.text_to_speech.convert(
    voice_id="JBFqnCBsd6RMkjVDRZzb",
    text="Welcome to VidSnapAI. Let's create something amazing.",
    model_id="eleven_multilingual_v2"
)

with open("test_elevenlabs.mp3", "wb") as f:
    for chunk in audio:
        f.write(chunk)

print("ElevenLabs test audio created!")