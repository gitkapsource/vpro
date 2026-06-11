from gtts import gTTS

prompts = {
    "welcome": "Welcome to the automated IVR testing system.",
    "main-menu": "Please listen carefully to the following options.",
}

for filename, text in prompts.items():
    tts = gTTS(text=text, lang='en')
    tts.save(f"{filename}.mp3")
