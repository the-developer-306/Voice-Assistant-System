# Voice input and output module
# Speech recognition and text-to-speech stay in this file so command
# handling can remain separate.

import datetime
import pyttsx3
import speech_recognition as sr

from modules.activity_log import log_activity


def speak(audio):
    """Speak the given text using the Windows SAPI5 voice."""
    engine = pyttsx3.init("sapi5")
    voices = engine.getProperty("voices")
    engine.setProperty("voice", voices[0].id)
    engine.say(audio)
    engine.runAndWait()
    engine.stop()


def wishme():
    """Greet the user according to the current hour."""
    hour = int(datetime.datetime.now().hour)
    if hour >= 0 and hour < 12:
        speak("Good morning BOSS")
    elif hour >= 12 and hour < 18:
        speak("Good Afternoon BOSS")
    else:
        speak("Good evening BOSS")
    speak("greetings from JAARVIS")


def takeCommand():
    """Listen through the microphone and return a lowercase command string."""
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("Listening...")
        recognizer.pause_threshold = 1
        recognizer.energy_threshold = 800
        audio = recognizer.listen(source)

    try:
        print("Recognizing...")
        query = recognizer.recognize_google(audio, language="en-in")
        query = query.lower().replace(",", "").replace(".", "").strip()
        print("User said:", query)
        print()
        log_activity("Voice command recognised", "Success")
        return query
    except Exception:
        speak("Sir, I am not able to recognise what you said. Say that again please...")
        print("Say that again please...")
        log_activity("Voice command recognition", "Failed")
        return "none"
