import speech_recognition as sr
import webbrowser
import pyttsx3
import musicLibrary
import requests
from openai import OpenAI
from gtts import gTTS
import pygame
import os

recognizer = sr.Recognizer()
engine = pyttsx3.init() 
newsapi = "<Your Key Here>"

def speak_old(text):
    engine.say(text)
    engine.runAndWait()

def speak(text):
    tts = gTTS(text)
    tts.save('temp.mp3') 
    pygame.mixer.init()
    pygame.mixer.music.load('temp.mp3')
    pygame.mixer.music.play()
    while pygame.mixer.music.get_busy():
        pygame.time.Clock().tick(10)
    pygame.mixer.music.unload()
    os.remove("temp.mp3") 

def aiProcess(command):
    client = OpenAI(api_key="<Your Key Here>")
    completion = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[
            {"role": "system", "content": "You are a virtual assistant named Orion skilled in general tasks like Alexa and Google Cloud. Give short responses please"},
            {"role": "user", "content": command}
        ]
    )
    return completion.choices[0].message.content

def processCommand(c):
    if "open google" in c.lower():
        webbrowser.open("https://google.com")
    elif "open facebook" in c.lower():
        webbrowser.open("https://facebook.com")
    elif "open youtube" in c.lower():
        webbrowser.open("https://youtube.com")
    elif "open linkedin" in c.lower():
        webbrowser.open("https://linkedin.com")
    elif c.lower().startswith("play"):
        song = c.lower().split(" ")[1]
        link = musicLibrary.music[song]
        webbrowser.open(link)
    elif "news" in c.lower():
        r = requests.get(f"https://newsapi.org/v2/top-headlines?country=in&apiKey={newsapi}")
        if r.status_code == 200:
            data = r.json()
            articles = data.get('articles', [])
            for article in articles:
                speak(article['title'])
    else:
        output = aiProcess(c)
        speak(output) 

def listen_for_wake_word(r):
    """Listens for the wake word 'Orion' with improved mic settings."""
    while True:
        try:
            with sr.Microphone() as source:
                r.dynamic_energy_threshold = True
                r.adjust_for_ambient_noise(source, duration=0.5)
                print("Listening for wake word...")
                audio = r.listen(source, timeout=5, phrase_time_limit=3)
            
            word = r.recognize_google(audio)
            print(f"Heard: {word}")
            if word.lower() == "orion":
                return True

        except sr.UnknownValueError:
            continue  # didn't catch anything, keep listening
        except sr.WaitTimeoutError:
            continue  # no speech detected, keep listening
        except sr.RequestError:
            print("Google API error, check internet.")
            continue
        except Exception as e:
            print(f"Error: {e}")
            continue

def listen_for_command(r):
    """Listens for a command after wake word is detected."""
    while True:
        try:
            with sr.Microphone() as source:
                r.adjust_for_ambient_noise(source, duration=0.5)
                print("Orion Active... speak your command")
                audio = r.listen(source, timeout=5, phrase_time_limit=8)
            
            command = r.recognize_google(audio)
            print(f"Command: {command}")
            return command

        except sr.UnknownValueError:
            speak("Didn't catch that, please repeat.")
            continue
        except sr.WaitTimeoutError:
            speak("I didn't hear anything.")
            return None
        except sr.RequestError:
            print("Google API error.")
            return None

if __name__ == "__main__":
    speak("Initializing Orion....")
    r = sr.Recognizer()

    while True:
        if listen_for_wake_word(r):
            speak("yes sir how may i help you")
            command = listen_for_command(r)
            if command:
                processCommand(command)


