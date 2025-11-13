import os
import re
from shlex import quote
import struct
import subprocess
import time
import webbrowser
import sqlite3
from playsound import playsound
import eel
import pvporcupine
import pyaudio
import pyautogui
from engine.command import speak
from engine.config import ASSISTANT_NAME
import pywhatkit as kit
import google.generativeai as genai

# Configure API key
genai.configure(api_key="AIzaSyDbIYVdfaNLa8Rbzdo-Bb_rp4pkTov-tV4")


from engine.helper import extract_yt_term, remove_words
import json
import requests

# Database connection (adjust path to your DB)
conn = sqlite3.connect("jarvis.db")
cursor = conn.cursor()

@eel.expose
def playAssistantSound():
    music_dir = "www\\assets\\audio\\start_sound.mp3"
    playsound(music_dir)

def openCommand(query): 

    query = query.replace(ASSISTANT_NAME, "")
    query = query.replace("open", "")
    query = query.lower().strip()
    app_name = query

    if app_name != "":
        try:
            # Try opening from system commands table
            cursor.execute(
                'SELECT path FROM sys_command WHERE name IN (?)', (app_name,))
            results = cursor.fetchall()

            if len(results) != 0:
              speak("Opening "+query)
              os.startfile(results[0][0])

            elif len(results) == 0:
              cursor.execute(
              'SELECT url FROM web_command WHERE name IN (?)', (app_name,))
              results = cursor.fetchall()

            if len(results) != 0:
               speak("Opening "+query)
               webbrowser.open(results[0][0])

            else:
                speak("Opening "+query)
                try:
                    os.system('start '+query)
                except:
                    speak("not found")

        except:
            speak("some thing went wrong")

# Initialize Gemini model
model = genai.GenerativeModel("gemini-1.5-flash")

def ask_gemini(prompt):
    response = model.generate_content(prompt)
    return response.text


    
def PlayYoutube(query):
    try:
        # Clean up the query
        query = query.replace("play", "").replace("song", "").replace("on youtube", "").replace("on the youtube", "").replace("in youtube", "").strip()
        if query:
            speak("Playing " + query + " on YouTube")
            kit.playonyt(query)
        else:
            speak("I could not understand which song to play.")
    except Exception as e:
        print("Error in PlayYoutube:", e)
        speak("Sorry, I couldn’t play that on YouTube.")

def hotword():
    porcupine = None
    paud = None
    audio_stream = None
    try:
        porcupine = pvporcupine.create(
            access_key="hmzuEtFxn98+KIfPIDAjrsYtEtReEP8z612u/bwddc1/oFobaUSOFA==",  # ✅ Add your access key here
            keywords=["jarvis", "alexa"]
        )

        paud = pyaudio.PyAudio()
        audio_stream = paud.open(
            rate=porcupine.sample_rate,
            channels=1,
            format=pyaudio.paInt16,
            input=True,
            frames_per_buffer=porcupine.frame_length
        )

        while True:
            keyword_data = audio_stream.read(porcupine.frame_length, exception_on_overflow=False)
            keyword_data = struct.unpack_from("h"*porcupine.frame_length, keyword_data)
            keyword_index = porcupine.process(keyword_data)

            if keyword_index >= 0:
                print("Hotword detected!")

                # Simulate keypress using pyautogui
                pyautogui.keyDown("win")
                pyautogui.press("j")
                time.sleep(2)
                pyautogui.keyUp("win")

                return  # exit after first detection

    except Exception as e:
        print("Error in hotword():", e)
    finally:
        if porcupine is not None:
            porcupine.delete()
        if audio_stream is not None:
            audio_stream.close()
        if paud is not None:
            paud.terminate()

# Find contacts
def findContact(query):
    
    
    words_to_remove = [ASSISTANT_NAME, 'make', 'a', 'to', 'phone', 'call', 'send', 'message', 'wahtsapp', 'video']
    query = remove_words(query, words_to_remove)

    try:
        query = query.strip().lower()
        cursor.execute("SELECT mobile_no FROM contacts WHERE LOWER(name) LIKE ? OR LOWER(name) LIKE ?", ('%' + query + '%', query + '%'))
        results = cursor.fetchall()
        if not results:
            speak('not exist in contacts')
            return 0, 0

        mobile_value = results[0][0]
        print(mobile_value)
        mobile_number_str = str(mobile_value)
        if not mobile_number_str.startswith('+91'):
            mobile_number_str = '+91' + mobile_number_str

        return mobile_number_str, query
    except:
        speak('not exist in contacts')
        return 0, 0
    
def whatsApp(mobile_no, message, flag, name):

    if flag == 'message':
        target_tab = 21
        jarvis_message = "message send successfully to "+name

    elif flag == 'call':
        target_tab = 15
        message = ''
        jarvis_message = "calling to " + name

    else:
        target_tab = 16
        message = ''
        jarvis_message = "starting video call with "+name
    print("Flag received:", flag)


    # Encode the message for URL
    encoded_message = quote(message)

    # Construct the URL
    whatsapp_url = f"whatsapp://send?phone={mobile_no}&text={encoded_message}"

    # Construct the full command
    full_command = f'start "" "{whatsapp_url}"'

    # Open WhatsApp with the constructed URL using cmd.exe
    subprocess.run(full_command, shell=True)
    time.sleep(5)
    subprocess.run(full_command, shell=True)
    
    pyautogui.hotkey('ctrl', 'f')

    for i in range(1, target_tab):
        pyautogui.hotkey('tab')

    pyautogui.hotkey('enter')
    speak(jarvis_message)

# Chatbot using Meta AI cookies
def chatBot(query):
    # Load cookies from your cookies.json
    with open("cookies.json", "r") as f:
        cookies_list = json.load(f)

    # Convert list of cookies into a dictionary for requests
    cookies = {cookie["name"]: cookie["value"] for cookie in cookies_list}

    # Meta AI endpoint (web-based GraphQL)
    url = "https://www.meta.ai/api/graphql/"

    # Simulate a normal browser request
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                      "AppleWebKit/537.36 (KHTML, like Gecko) "
                      "Chrome/115.0.0.0 Safari/537.36",
        "Content-Type": "application/json",
        "Referer": "https://www.meta.ai/"
    }

    # Example payload (this needs to match Meta AI's actual request structure)
    payload = {
        "query": """
            mutation SendMessage($input: MessageInput!) {
                sendMessage(input: $input) {
                    message {
                        text
                    }
                }
            }
        """,
        "variables": {
            "input": {
                "text": query
            }
        }
    }

    try:
        response = requests.post(url, headers=headers, cookies=cookies, json=payload)
        response.raise_for_status()
        data = response.json()

        # Extract chatbot reply
        if "data" in data and "sendMessage" in data["data"]:
            reply = data["data"]["sendMessage"]["message"]["text"]
        else:
            reply = "❌ Could not get a response from Meta AI."

    except Exception as e:
        reply = f"⚠️ Error: {str(e)}"

    print(reply)
    speak(reply)
    return reply

#andriod automation
def makeCall (name, mobileNo):
    mobileNo =mobileNo.replace(" ", "")
    speak("Calling "+name)
    command = f'adb shell am start -a android.intent.action.CALL -d tel:{mobileNo} --ei subscription 2'
    os.system(command)

# to send message
def sendMessage(message, mobileNo, name):
    from engine.helper import replace_spaces_with_percent_s, goback, keyEvent, tapEvents, adbInput
    message = replace_spaces_with_percent_s(message)
    mobileNo = replace_spaces_with_percent_s(mobileNo)
    speak("sending message")
    goback(4)
    time.sleep(1)
    keyEvent(3)
    # open sms app
    tapEvents (136, 2220)
    #start chat
    tapEvents (819, 2192)
    #search mobile no
    adbInput (mobileNo)
    #tap on name
    tapEvents (601,574)
    #tap on input
    tapEvents (390, 2270)
    #message
    adbInput (message)
    #send
    tapEvents (957, 1397)
    speak("message send successfully "+name)