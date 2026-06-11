import os
from gtts import gTTS
from pydub import AudioSegment

# =========================================================
# CONFIGURATION
# =========================================================

OUTPUT_DIR = "ivr_audio_prompts"

os.makedirs(OUTPUT_DIR, exist_ok=True)

# =========================================================
# PROMPTS
# =========================================================

prompts = {
    "welcome.wav": "Welcome to the automated IVR testing system.",

    "main-menu.wav":
        "Please listen carefully to the following options.",

    "main-options.wav":
        "Press 1 for account information. "
        "Press 2 for technical support. "
        "Press 3 for payment services. "
        "Press 9 to repeat this menu. "
        "Press 0 to exit.",

    "no-input.wav":
        "We did not receive any input. Please try again.",

    "invalid-option.wav":
        "The option entered is invalid. Please try again.",

    "account-menu.wav":
        "You have selected account information.",

    "account-options.wav":
        "Press 1 to hear your account balance. "
        "Press 2 to hear your last payment information.",

    "your-balance.wav":
        "Your current account balance is.",

    "rupees.wav":
        "Rupees.",

    "last-payment.wav":
        "Your last payment was received on.",

    "support-menu.wav":
        "You have selected technical support.",

    "support-options.wav":
        "Press 1 for internet issues. "
        "Press 2 for television issues. "
        "Press 3 to speak with an agent.",

    "restart-router.wav":
        "Please restart your router and wait for two minutes before reconnecting.",

    "check-cable.wav":
        "Please check your television cable connection and try again.",

    "connecting-agent.wav":
        "Please wait while we connect your call to the next available agent.",

    "agents-busy.wav":
        "All our agents are currently busy. Please try again later.",

    "payment-menu.wav":
        "You have selected payment services.",

    "payment-options.wav":
        "Press 1 to make a card payment.",

    "enter-card.wav":
        "Please enter the last four digits of your card number.",

    "card-confirm.wav":
        "You entered card digits.",

    "press-1-confirm.wav":
        "Press 1 to confirm your payment.",

    "payment-success.wav":
        "Your payment has been processed successfully.",

    "post-action.wav":
        "What would you like to do next?",

    "post-options.wav":
        "Press 1 to return to the main menu. "
        "Press 2 to end the call.",

    "thank-you.wav":
        "Thank you for calling. Goodbye."
}

# =========================================================
# GENERATE AUDIO FILES
# =========================================================

for wav_filename, text in prompts.items():

    print(f"Generating: {wav_filename}")

    # Temporary MP3 filename
    mp3_filename = wav_filename.replace(".wav", ".mp3")

    mp3_path = os.path.join(OUTPUT_DIR, mp3_filename)
    wav_path = os.path.join(OUTPUT_DIR, wav_filename)

    # Generate TTS
    tts = gTTS(text=text, lang="en")
    tts.save(mp3_path)

    # Convert MP3 to WAV
    audio = AudioSegment.from_mp3(mp3_path)

    # Convert to telephony-compatible format
    audio = audio.set_frame_rate(8000)
    audio = audio.set_channels(1)

    audio.export(wav_path, format="wav")

    # Remove temporary MP3
    os.remove(mp3_path)

print("\nAll IVR audio prompts generated successfully!")
print(f"Output directory: {OUTPUT_DIR}")
