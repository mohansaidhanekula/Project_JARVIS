import os
import time
import subprocess
import speech_recognition as sr
import pyttsx3
from dotenv import load_dotenv

# Initialize TTS Engine for Wake Word Notification
engine = pyttsx3.init()
def set_voice():
    voices = engine.getProperty('voices')
    for voice in voices:
        if "male" in voice.name.lower() or "male" in str(voice.gender).lower():
             engine.setProperty('voice', voice.id)
             return
set_voice()

def listen_for_wake_word():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        print("[WAKE_LISTENER] Adjusting for ambient noise... Please wait.")
        r.adjust_for_ambient_noise(source)
        print("[WAKE_LISTENER] Online. Say 'Jarvis' to wake up.")
        
        while True:
            try:
                # We use a short phrase list to slightly bias offline recognizers if we were using sphinx,
                # but with google, we just keep timeouts short to reduce hanging.
                audio = r.listen(source, timeout=2, phrase_time_limit=3)
                query = r.recognize_google(audio).lower()
                print(f"[HEARD] {query}")
                
                if "jarvis" in query:
                    print("[WAKE_LISTENER] Wake word detected! Launching JARVIS...")
                    
                    # Speak acknowledgment before blocking to launch
                    engine.say("Jarvis is online.")
                    engine.runAndWait()
                    
                    # Launch main.py
                    # Using subprocess.Popen completely detaches it
                    # We pass the sys executable to make sure it runs under the same python env
                    subprocess.Popen([r"venv\Scripts\python.exe", "main.py"], 
                                     creationflags=subprocess.CREATE_NEW_CONSOLE)
                    
                    # Optional: sleep for a few seconds to prevent multiple launches
                    time.sleep(10)
                    print("[WAKE_LISTENER] Resuming background listening...")

            except sr.WaitTimeoutError:
                # Expected if no speech is detected within timeout
                pass
            except sr.UnknownValueError:
                # Expected if speech is garbled
                pass
            except Exception as e:
                # Some other error (network drop, etc)
                print(f"[WAKE_LISTENER] Error: {e}")
                time.sleep(2)

if __name__ == "__main__":
    load_dotenv()
    listen_for_wake_word()
