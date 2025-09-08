from gtts import gTTS
import os

def text_to_speech(text, filename="output.mp3"):
    tts = gTTS(text=text, lang='en')
    tts.save(filename)
    os.system(f"start {filename}")  # For Windows; use "open" on macOS or "xdg-open" on Linux

if __name__ == "__main__":
    user_input = input("Enter text to convert to speech: ")
    text_to_speech(user_input)
