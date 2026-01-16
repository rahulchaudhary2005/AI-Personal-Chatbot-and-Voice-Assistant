# ===============================
# JARVIS AI ASSISTANT (2026)
# ===============================
# !pip install SpeechRecognition
# !pip install pyttsx3
# !pip install pywhatkit
# !pip install wikipedia
# !pip install pyjokes
# !pip install requests

import speech_recognition as sr
import pyttsx3
import pywhatkit
import datetime
import wikipedia
import pyjokes
import requests
import time
import os
from plyer import notification
from openai import OpenAI

# ===============================
# API KEYS
# ===============================
OPENAI_API_KEY = "YOUR_OPENAI_API_KEY"
WEATHER_API_KEY = "YOUR_OPENWEATHER_API_KEY"

client = OpenAI(api_key=OPENAI_API_KEY)

# ===============================
# VOICE ENGINE SETUP
# ===============================
listener = sr.Recognizer()
engine = pyttsx3.init()
engine.setProperty('rate', 150)

def talk(text):
    engine.say(text)
    engine.runAndWait()

# ===============================
# TAKE VOICE COMMAND
# ===============================
def take_command():
    try:
        with sr.Microphone() as source:
            print("🎤 Listening...")
            listener.adjust_for_ambient_noise(source, duration=0.5)
            voice = listener.listen(source)
            command = listener.recognize_google(voice)
            command = command.lower()
            print("🗣 You said:", command)
            return command
    except Exception as e:
        print("Speech error:", e)
        return ""

# ===============================
# CHATGPT FUNCTION (NEW API)
# ===============================
def chat_with_gpt(prompt):
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a helpful AI assistant named Jarvis."},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        print("GPT Error:", e)
        return "Sorry, I couldn't connect to ChatGPT right now."

# ===============================
# REMINDER FUNCTION
# ===============================
def set_reminder(task, remind_time):
    talk(f"Reminder set for {task} at {remind_time}")
    while True:
        current_time = datetime.datetime.now().strftime('%H:%M')
        if current_time == remind_time:
            talk(f"Reminder: {task}")
            notification.notify(
                title="🔔 Jarvis Reminder",
                message=task,
                timeout=10
            )
            break
        time.sleep(30)

# ===============================
# WEATHER FUNCTION
# ===============================
def get_weather(city):
    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={WEATHER_API_KEY}&units=metric"
    try:
        response = requests.get(url)
        data = response.json()
        if data["cod"] == 200:
            temp = data["main"]["temp"]
            desc = data["weather"][0]["description"]
            talk(f"The temperature in {city} is {temp} degrees Celsius with {desc}.")
        else:
            talk("City not found.")
    except:
        talk("Unable to get weather right now.")

# ===============================
# MAIN JARVIS LOOP
# ===============================
def run_jarvis():
    talk("Hello! I am Jarvis. How can I help you?")
    while True:
        command = take_command()
        time.sleep(1)

        if not command:
            continue

        if 'play' in command:
            song = command.replace('play', '')
            talk('Playing ' + song)
            pywhatkit.playonyt(song)

        elif 'time' in command:
            time_now = datetime.datetime.now().strftime('%I:%M %p')
            talk('Current time is ' + time_now)

        elif 'who is' in command or 'what is' in command:
            topic = command.replace('who is', '').replace('what is', '')
            try:
                info = wikipedia.summary(topic, 1)
                talk(info)
            except:
                talk("Sorry, I couldn't find information.")

        elif 'joke' in command:
            talk(pyjokes.get_joke())

        elif 'weather' in command:
            talk("Which city?")
            city = take_command()
            get_weather(city)

        elif 'chat' in command or 'talk' in command:
            talk("What would you like to ask?")
            user_input = take_command()
            reply = chat_with_gpt(user_input)
            talk(reply)

        elif 'remind me' in command or 'set reminder' in command:
            talk("What should I remind you about?")
            task = take_command()
            talk("Tell time in HH colon MM format")
            remind_time = take_command()
            remind_time = remind_time.replace("colon", ":").replace(" ", "")
            set_reminder(task, remind_time)

        elif 'send whatsapp' in command:
            talk("What should I say?")
            message = take_command()
            talk("Say phone number with country code")
            number = take_command().replace(" ", "")
            talk("Say time in HH colon MM format")
            send_time = take_command().replace("colon", ":").replace(" ", "")

            try:
                hour, minute = map(int, send_time.split(":"))
                minute += 1
                pywhatkit.sendwhatmsg("+" + number, message, hour, minute)
                talk("Message scheduled successfully.")
            except:
                talk("Unable to send WhatsApp message.")

        elif 'open' in command:
            app = command.replace('open', '').strip()
            if 'notepad' in app:
                os.system("start notepad")
            elif 'chrome' in app:
                os.system("start chrome")
            elif 'code' in app:
                os.system("code")
            elif 'calculator' in app:
                os.system("calc")
            else:
                talk("I don't know that application.")

        elif 'shutdown' in command:
            talk("Shutting down system")
            os.system("shutdown /s /t 5")

        elif 'restart' in command:
            talk("Restarting system")
            os.system("shutdown /r /t 5")

        elif 'exit' in command or 'stop' in command:
            talk("Goodbye!")
            break

        else:
            talk("I didn't understand. Please say again.")

# ===============================
# START JARVIS
# ===============================
run_jarvis()
