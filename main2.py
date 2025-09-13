import pyttsx3
import datetime
import speech_recognition as sr
import wikipedia
import webbrowser as wb
import os
import random
import pyautogui
import pyjokes
import os.path
import base64
import pickle
import time as systime
from googleapiclient.discovery import build
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from google.auth.transport.requests import Request
import time as systime
import datetime
import threading
import re
from datetime import timedelta
import time as t
import sys
import subprocess
import shutil
import requests
import platform
import psutil
from googletrans import Translator
import json

# UI imports
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import queue

# Initialize the TTS engine
engine = pyttsx3.init()
voices = engine.getProperty('voices')

# Optional: List available voices
print("Available voices:")
for index, voice in enumerate(voices):
    print(f"Voice {index}: {voice.name} - {voice.id}")

# Safe voice selection
# if len(voices) > 1:
#     engine.setProperty('voice', voices[1].id)
# else:
    engine.setProperty('voice', voices[0].id)

engine.setProperty('rate', 150)
engine.setProperty('volume', 1)

wake_word = "jarvis"

# Global UI reference
ui_instance = None
ui_queue = queue.Queue()
input_queue = queue.Queue()  # Queue for handling input requests

class JarvisUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("JARVIS Assistant")
        # self.root.geometry("800x900")  # Increased size
        self.root.configure(bg='#0a0a0a')
        self.root.resizable(True, True)  # Made resizable
        self.root.state('zoomed')
        
        # Center the window
        self.center_window()
        
        # Create UI elements
        self.create_ui()
        
        # Load GIF animations
        self.load_gifs()
        
        # Variables for input handling
        self.waiting_for_input = False
        self.input_prompt = ""
        self.input_result = None
        
        # Start UI update loop
        self.update_ui()
        
    def center_window(self):
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (800 // 2)
        y = (self.root.winfo_screenheight() // 2) - (900 // 2)
        self.root.geometry(f'800x900+{x}+{y}')
    
    def create_ui(self):
        # Title
        title_label = tk.Label(
            self.root, 
            text="J.A.R.V.I.S", 
            font=("Arial", 32, "bold"), 
            fg="#00ffff", 
            bg="#0a0a0a"
        )
        title_label.pack(pady=15)
        
        # Subtitle
        subtitle_label = tk.Label(
            self.root, 
            text="Just A Rather Very Intelligent System", 
            font=("Arial", 14), 
            fg="#ffffff", 
            bg="#0a0a0a"
        )
        subtitle_label.pack(pady=(0, 20))
        
        # GIF display area
        self.gif_frame = tk.Frame(self.root, bg="#0a0a0a", width=250, height=250)
        self.gif_frame.pack(pady=15)
        self.gif_frame.pack_propagate(False)
        
        self.gif_label = tk.Label(self.gif_frame, bg="#0a0a0a")
        self.gif_label.pack(expand=True)
        
        # Status indicator
        status_frame = tk.Frame(self.root, bg="#0a0a0a")
        status_frame.pack(pady=15)
        
        self.status_indicator = tk.Label(
            status_frame,
            text="●",
            font=("Arial", 20),
            fg="#00ff00",
            bg="#0a0a0a"
        )
        self.status_indicator.pack(side=tk.LEFT, padx=(0, 10))
        
        self.status_label = tk.Label(
            status_frame,
            text="Ready",
            font=("Arial", 16, "bold"),
            fg="#ffffff",
            bg="#0a0a0a"
        )
        self.status_label.pack(side=tk.LEFT)
        
        # Command history area
        history_label = tk.Label(
            self.root,
            text="Conversation",
            font=("Arial", 14, "bold"),
            fg="#00ffff",
            bg="#0a0a0a"
        )
        history_label.pack(pady=(20, 10))
        
        # Frame for text area and scrollbar
        text_frame = tk.Frame(self.root, bg="#0a0a0a")
        text_frame.pack(pady=10, padx=20, fill=tk.BOTH, expand=True)
        
        # Text area for logs - Increased height significantly
        self.text_area = tk.Text(
            text_frame,
            height=10,  # Increased from 8 to 20
            width=90,   # Increased from 70 to 90
            bg="#1a1a1a",
            fg="#ffffff",
            font=("Consolas", 11),  # Slightly larger font
            wrap=tk.WORD,
            state=tk.DISABLED,
            relief=tk.FLAT,
            borderwidth=2,
            highlightbackground="#333333",
            highlightcolor="#00ffff",
            highlightthickness=2
        )
        self.text_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Scrollbar for text area
        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.text_area.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.text_area.yview)
        
        # Input section
        input_frame = tk.Frame(self.root, bg="#0a0a0a")
        input_frame.pack(pady=15, padx=20, fill=tk.X)
        
        # Input label (for prompts)
        self.input_label = tk.Label(
            input_frame,
            text="",
            font=("Arial", 12),
            fg="#ffff00",
            bg="#0a0a0a",
            wraplength=700,
            justify=tk.LEFT
        )
        self.input_label.pack(pady=(0, 5))
        
        # Input entry
        self.input_entry = tk.Entry(
            input_frame,
            font=("Arial", 12),
            bg="#2a2a2a",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief=tk.FLAT,
            borderwidth=2,
            highlightbackground="#333333",
            highlightcolor="#00ffff",
            highlightthickness=2,
            state=tk.DISABLED
        )
        self.input_entry.pack(fill=tk.X, pady=(0, 10))
        self.input_entry.bind('<Return>', self.on_enter_pressed)
        
        # Button frame
        button_frame = tk.Frame(input_frame, bg="#0a0a0a")
        button_frame.pack(fill=tk.X)
        
        # Send button
        self.send_button = tk.Button(
            button_frame,
            text="Send",
            font=("Arial", 10, "bold"),
            bg="#00ffff",
            fg="#000000",
            relief=tk.FLAT,
            borderwidth=0,
            padx=20,
            pady=5,
            state=tk.DISABLED,
            command=self.send_input
        )
        self.send_button.pack(side=tk.RIGHT)
        
        # Voice input button
        self.voice_button = tk.Button(
            button_frame,
            text="🎤 Voice",
            font=("Arial", 10, "bold"),
            bg="#333333",
            fg="#ffffff",
            relief=tk.FLAT,
            borderwidth=0,
            padx=20,
            pady=5,
            command=self.use_voice_input
        )
        self.voice_button.pack(side=tk.RIGHT, padx=(0, 10))
        
        self.current_status = "idle"
    
    def load_gifs(self):
        self.listening_frames = []
        self.speaking_frames = []
        
        try:
            # Load listening GIF
            if os.path.exists("listening.gif"):
                listening_gif = Image.open("listening.gif")
                for frame in range(listening_gif.n_frames):
                    listening_gif.seek(frame)
                    frame_image = listening_gif.copy().resize((200, 200), Image.Resampling.LANCZOS)
                    self.listening_frames.append(ImageTk.PhotoImage(frame_image))
            
            # Load speaking GIF
            if os.path.exists("speaking.gif"):
                speaking_gif = Image.open("speaking.gif")
                for frame in range(speaking_gif.n_frames):
                    speaking_gif.seek(frame)
                    frame_image = speaking_gif.copy().resize((200, 200), Image.Resampling.LANCZOS)
                    self.speaking_frames.append(ImageTk.PhotoImage(frame_image))
                    
        except Exception as e:
            print(f"Error loading GIFs: {e}")
            
        # Create a simple idle animation if no GIFs found
        if not self.listening_frames and not self.speaking_frames:
            self.create_default_animations()
    
    def create_default_animations(self):
        # Create simple default animations if GIF files are not found
        for i in range(20):
            # Create a simple circle that changes size
            size = 150 + int(40 * abs(i - 10) / 10)
            img = Image.new('RGBA', (200, 200), (0, 0, 0, 0))
            from PIL import ImageDraw
            draw = ImageDraw.Draw(img)
            
            # Listening - Blue circle
            x1, y1 = (200 - size) // 2, (200 - size) // 2
            x2, y2 = x1 + size, y1 + size
            draw.ellipse([x1, y1, x2, y2], fill=(0, 255, 255, 100), outline=(0, 255, 255, 255), width=3)
            self.listening_frames.append(ImageTk.PhotoImage(img))
            
            # Speaking - Green circle
            img2 = Image.new('RGBA', (200, 200), (0, 0, 0, 0))
            draw2 = ImageDraw.Draw(img2)
            draw2.ellipse([x1, y1, x2, y2], fill=(0, 255, 0, 100), outline=(0, 255, 0, 255), width=3)
            self.speaking_frames.append(ImageTk.PhotoImage(img2))
    
    def update_status(self, status, message=""):
        self.current_status = status
        
        if status == "listening":
            self.status_indicator.config(fg="#ffff00")
            self.status_label.config(text="Listening...")
        elif status == "speaking":
            self.status_indicator.config(fg="#00ff00")
            self.status_label.config(text="Speaking...")
        elif status == "processing":
            self.status_indicator.config(fg="#ff8800")
            self.status_label.config(text="Processing...")
        elif status == "sleeping":
            self.status_indicator.config(fg="#666666")
            self.status_label.config(text="Sleeping...")
        elif status == "waiting_input":
            self.status_indicator.config(fg="#ffff00")
            self.status_label.config(text="Waiting for input...")
        else:
            self.status_indicator.config(fg="#00ff00")
            self.status_label.config(text="Ready")
        
        if message:
            self.add_log(message)
    
    def add_log(self, message, color="#ffffff"):
        self.text_area.config(state=tk.NORMAL)
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        
        # Add different colors for different types of messages
        if message.startswith("You:"):
            color = "#00ffff"  # Cyan for user input
        elif message.startswith("JARVIS:") or message.startswith("Speaking:"):
            color = "#00ff00"  # Green for JARVIS responses
        elif "Error" in message or "Sorry" in message:
            color = "#ff6666"  # Red for errors
        elif "Reminder" in message or "Alarm" in message:
            color = "#ffff00"  # Yellow for alerts
        
        # Insert colored text
        self.text_area.tag_configure("colored", foreground=color)
        self.text_area.insert(tk.END, f"[{timestamp}] {message}\n", "colored")
        self.text_area.see(tk.END)
        self.text_area.config(state=tk.DISABLED)
    
    def request_input(self, prompt):
        """Request input from user through UI"""
        self.waiting_for_input = True
        self.input_prompt = prompt
        self.input_result = None
        
        # Update UI to show input is needed
        self.input_label.config(text=prompt)
        self.input_entry.config(state=tk.NORMAL)
        self.send_button.config(state=tk.NORMAL)
        self.input_entry.focus_set()
        self.update_status("waiting_input")
        
        # Wait for input
        while self.waiting_for_input:
            self.root.update()
            t.sleep(0.1)
        
        return self.input_result
    
    def send_input(self):
        """Send the input and clear the field"""
        if self.waiting_for_input:
            self.input_result = self.input_entry.get().strip()
            self.add_log(f"You: {self.input_result}")
            
            # Clear and disable input
            self.input_entry.delete(0, tk.END)
            self.input_entry.config(state=tk.DISABLED)
            self.send_button.config(state=tk.DISABLED)
            self.input_label.config(text="")
            
            self.waiting_for_input = False
            self.update_status("processing")
    
    def on_enter_pressed(self, event):
        """Handle Enter key press"""
        if self.waiting_for_input:
            self.send_input()
    
    def use_voice_input(self):
        """Use voice input instead of typing"""
        if self.waiting_for_input:
            self.update_status("listening", "Listening for voice input...")
            try:
                r = sr.Recognizer()
                with sr.Microphone() as source:
                    audio = r.listen(source, timeout=5)
                    query = r.recognize_google(audio, language="en-in")
                    self.input_entry.delete(0, tk.END)
                    self.input_entry.insert(0, query)
                    self.send_input()
            except Exception as e:
                self.add_log(f"Voice input error: {str(e)}", "#ff6666")
                self.update_status("waiting_input")
    
    def animate_gif(self):
        if self.current_status == "listening" and self.listening_frames:
            frame_index = (int(t.time() * 10) % len(self.listening_frames))
            self.gif_label.config(image=self.listening_frames[frame_index])
        elif self.current_status == "speaking" and self.speaking_frames:
            frame_index = (int(t.time() * 10) % len(self.speaking_frames))
            self.gif_label.config(image=self.speaking_frames[frame_index])
        else:
            # Idle state - show first frame or static image
            if self.listening_frames:
                self.gif_label.config(image=self.listening_frames[0])
    
    def update_ui(self):
        try:
            while not ui_queue.empty():
                command = ui_queue.get_nowait()
                if command['type'] == 'status':
                    self.update_status(command['status'], command.get('message', ''))
                elif command['type'] == 'log':
                    self.add_log(command['message'])
        except queue.Empty:
            pass
        
        self.animate_gif()
        self.root.after(100, self.update_ui)
    
    def run(self):
        self.root.mainloop()

def update_ui_status(status, message=""):
    if ui_instance:
        ui_queue.put({'type': 'status', 'status': status, 'message': message})

def update_ui_log(message):
    if ui_instance:
        ui_queue.put({'type': 'log', 'message': message})

def get_ui_input(prompt):
    """Get input from UI instead of terminal"""
    if ui_instance:
        return ui_instance.request_input(prompt)
    else:
        return input(prompt)  # Fallback to terminal input

def speak(audio) -> None:
    print(f"Speaking: {audio}")
    update_ui_status("speaking")
    update_ui_log(f"JARVIS: {audio}")
    engine.say(audio)
    engine.runAndWait()
    update_ui_status("idle")

def time() -> None:
    current_time = datetime.datetime.now().strftime("%I:%M:%S %p")
    speak("The current time is")
    speak(current_time)
    print("The current time is", current_time)

def date() -> None:
    now = datetime.datetime.now()
    speak("The current date is")
    speak(f"{now.day} {now.strftime('%B')} {now.year}")
    print(f"The current date is {now.day}/{now.month}/{now.year}")

def wishme() -> None:
    speak("Welcome back, sir!")
    print("Welcome back, sir!")

    hour = datetime.datetime.now().hour
    if 4 <= hour < 12:
        speak("Good morning!")
    elif 12 <= hour < 16:
        speak("Good afternoon!")
    elif 16 <= hour < 24:
        speak("Good evening!")
    else:
        speak("Good night, see you tomorrow.")

    assistant_name = load_name()
    speak(f"{assistant_name} at your service. Please tell me how may I assist you.")
    print(f"{assistant_name} at your service. Please tell me how may I assist you.")

def open_application(app_name):
    """Open an application based on a given app name. Tries hardcoded apps first, then dynamic search."""
    # Normalize the name
    app_name = app_name.lower()

    # Hardcoded common applications
    hardcoded_apps = {
        "notepad": r"C:\Windows\System32\notepad.exe",
        "calculator": r"C:\Windows\System32\calc.exe",
        "chrome": r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        "edge": r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "word": r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",  # adjust path if needed
        "excel": r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE",    # adjust path if needed
        "vs code": r"C:\Users\kasul\AppData\Local\Programs\Microsoft VS Code\Code.exe", # replace with actual username
        "camera": "start microsoft.windows.camera:",
        "settings": "start ms-settings:",
        "calculator": "start calculator:",
        "maps": "start bingmaps:",
        "mail": "start outlookmail:",
        "photos": "start ms-photos:",
        "clock": "start ms-clock:",
        "store": "start ms-windows-store:",
        "snipping tool": "start ms-screenclip:",
        "file explorer": "start explorer.exe",
        "bluetooth settings": "start ms-settings:bluetooth",
        "network settings": "start ms-settings:network",
        "wifi settings": "start ms-settings:network-wifi",
        "battery saver": "start ms-settings:batterysaver"
    }

    if app_name in hardcoded_apps:
        app_path = hardcoded_apps[app_name]

        # Special handling for shell commands like 'start ms-settings:'
        if app_path.startswith("start "):
            subprocess.Popen(["cmd", "/c", app_path], shell=True)
            speak(f"Opening {app_name}")
            return

            
        if os.path.exists(app_path):
            subprocess.Popen(app_path)
            speak(f"Opening {app_name}")
            return
        else:
            speak(f"The path for {app_name} seems to be invalid.")
            return

    # Fallback: Try searching dynamically
    app_executable = app_name + ".exe"
    app_full_path = shutil.which(app_executable)

    if app_full_path:
        try:
            subprocess.Popen(app_full_path)
            speak(f"Opening {app_name} now.")
            return
        except Exception as e:
            speak(f"Could not open {app_name}. Error: {e}")
            return

    # Manual directory search fallback
    common_dirs = [
        r"C:\Program Files",
        r"C:\Program Files (x86)",
        r"C:\Users\Public\Desktop",
        r"C:\Users\YourUserName\Desktop"  # change this to match your system
    ]

    for directory in common_dirs:
        for root, dirs, files in os.walk(directory):
            if app_executable in files:
                try:
                    subprocess.Popen(os.path.join(root, app_executable))
                    speak(f"Opening {app_name} now.")
                    return
                except Exception as e:
                    speak(f"Could not open {app_name}. Error: {e}")
                    return

    speak(f"Sorry, I could not find or open {app_name}.")


def screenshot() -> None:
    update_ui_log("Taking screenshot...")
    pictures_dir = os.path.join(os.path.dirname(__file__), 'notes')  # Current script directory
    os.makedirs(pictures_dir, exist_ok=True)
    img_path = os.path.join(pictures_dir, "screenshot.png")
    img = pyautogui.screenshot()
    img.save(img_path)
    speak(f"Screenshot saved ")
    print(f"Screenshot saved as {img_path}.")

def passive_listen():
    r = sr.Recognizer()
    with sr.Microphone() as source:
        update_ui_status("sleeping", "Passive listening for wake word...")
        print("Passive listening for wake word...")
        audio = r.listen(source)
        query = r.recognize_sphinx(audio)
        try:
            query = r.recognize_google(audio, language="en-in").lower()
            if wake_word in query:
                speak("I'm back.")
                return True
        except:
            return False
    return False

def takecommand() -> str:
    r = sr.Recognizer()
    with sr.Microphone() as source:
        update_ui_status("listening", "Listening for command...")
        print("Listening...")
        r.pause_threshold = 1
        try:
            audio = r.listen(source, timeout=5)
            query = r.recognize_sphinx(audio)
        except sr.WaitTimeoutError:
            speak("Going to sleep. Say my name to wake me up.")
            while not passive_listen():
                pass
            return None

    try:
        update_ui_status("processing", "Recognizing speech...")
        print("Recognizing...")
        query = r.recognize_google(audio, language="en-in")
        print("Heard:", query)
        update_ui_log(f"You: {query}")
        return query.lower()
    except sr.UnknownValueError:
        speak("Sorry, I did not understand that.")
        return None
    except sr.RequestError:
        speak("Speech recognition service is unavailable.")
        return None
    except Exception as e:
        speak(f"An error occurred: {e}")
        print(f"Error: {e}")
        return None

def play_music(song_name=None) -> None:
    update_ui_log("Playing music...")
    song_dir = os.path.expanduser("~\\Music")
    songs = os.listdir(song_dir)

    if song_name:
        songs = [song for song in songs if song_name.lower() in song.lower()]

    if songs:
        song = random.choice(songs)
        os.startfile(os.path.join(song_dir, song))
        speak(f"Playing {song}.")
        print(f"Playing {song}.")
    else:
        speak("No song found.")
        print("No song found.")

def set_name() -> None:
    speak("What would you like to name me?")
    name = takecommand()
    if name:
        with open("assistant_name.txt", "w") as file:
            file.write(name)
        speak(f"Alright, I will be called {name} from now on.")
    else:
        speak("Sorry, I couldn't catch that.")

def load_name() -> str:
    try:
        with open("assistant_name.txt", "r") as file:
            return file.read().strip()
    except FileNotFoundError:
        return "Jarvis"

def search_wikipedia(query):
    try:
        update_ui_log(f"Searching Wikipedia for: {query}")
        speak("Searching Wikipedia...")
        result = wikipedia.summary(query, sentences=2)
        speak(result)
        print(result)
    except wikipedia.exceptions.DisambiguationError:
        speak("Multiple results found. Please be more specific.")
    except Exception:
        speak("I couldn't find anything on Wikipedia.")

SCOPES = ['https://www.googleapis.com/auth/gmail.send']

def authenticate_gmail():
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                'credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return build('gmail', 'v1', credentials=creds)

def create_message(sender, to, subject, message_text):
    message = MIMEMultipart()
    message['to'] = to
    message['from'] = sender
    message['subject'] = subject
    msg = MIMEText(message_text)
    message.attach(msg)
    raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
    return {'raw': raw_message}

def send_email_gmail(to_email, subject, body):
    try:
        update_ui_log(f"Sending email to: {to_email}")
        service = authenticate_gmail()
        sender = 'kasulasricharan5803@gmail.com'
        message = create_message(sender, to_email, subject, body)
        send_message = service.users().messages().send(userId="me", body=message).execute()
        speak(f"Email has been sent successfully.")
        print(f"Message Id: {send_message['id']}")
    except Exception as e:
        speak(f"Sorry, I was not able to send the email. Error: {e}")
        print(f"Error sending email: {e}")


def take_note():
    speak("I'm noting it down, please tell me your note after a pause.")
    print("I'm noting it down, please tell me your note after a pause.")
    
    # Listen for the note input
    note = takecommand()
    
    if note:
        speak("What should the note be saved as?")
        print("What should the note be saved as?")
        
        # Listen for the file name
        filename = takecommand().strip()
        
        if filename:
            # Ensure the filename ends with .txt
            if not filename.endswith(".txt"):
                filename += ".txt"
            
            # Create 'notes' directory path
            notes_directory = os.path.join(os.path.dirname(__file__), 'notes')  # Current script directory
            os.makedirs(notes_directory, exist_ok=True)  # Create directory if it does not exist
            
            # Full path for the note
            file_path = os.path.join(notes_directory, filename)
            with open(file_path, 'w') as file:
                file.write(note)  # Write the note content to the file
            speak(f"Your note has been saved as {filename} in the notes folder.")
            print(f"Note saved as {filename} at {file_path}.")
        else:
            speak("Sorry, I couldn't catch that for the filename.")
    else:
        speak("You didn't say anything to note down.")

# Reminder function that accepts time as a duration (minutes, hours, seconds)
def remind_me(when_in_seconds, message):
    def reminder():
        t.sleep(when_in_seconds)
        speak(f"Reminder: {message}")
        print(f"Reminder: {message}")
        update_ui_log(f"Reminder: {message}")
    threading.Thread(target=reminder).start()

def parse_time_input(time_str):
    try:
        time_str = time_str.lower()
        if "hour" in time_str:
            num = int(''.join(filter(str.isdigit, time_str)))
            return num * 3600
        elif "minute" in time_str:
            num = int(''.join(filter(str.isdigit, time_str)))
            return num * 60
        elif "second" in time_str:
            num = int(''.join(filter(str.isdigit, time_str)))
            return num
        else:
            return None
    except:
        return None

# Function to alert the user
def remind(message):
    speak(f"Reminder: {message}")
    print(f"Reminder: {message}")

def set_alarm(alarm_time):
    def alarm():
        while True:
            current_time = datetime.datetime.now().strftime("%H:%M")
            if current_time == alarm_time:
                speak("Wake up! It's time!")
                print("Alarm ringing!")
                update_ui_log("Alarm ringing!")
                break
            t.sleep(30)  # check every 30 seconds
    threading.Thread(target=alarm).start()

def start_ui():
    """Start the UI in a separate thread"""
    global ui_instance
    ui_instance = JarvisUI()
    ui_instance.run()

def get_weather(city=None):
    """Fetch and speak current weather information"""
    try:
        # Note: Replace with your actual OpenWeatherMap API key
        api_key = "5dc52add49faba31fc89ccd66f525d1e"
        
        # If no city is provided, ask the user
        if not city:
            speak("Which city's weather would you like to know?")
            city = takecommand()
        
        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
        response = requests.get(url).json()
        
        temperature = response['main']['temp']
        description = response['weather'][0]['description']
        humidity = response['main']['humidity']
        
        weather_info = (f"The weather in {city} is {description}. "
                        f"Temperature is {temperature} degrees Celsius. "
                        f"Humidity is {humidity} percent.")
        
        speak(weather_info)
        update_ui_log(weather_info)
    except Exception as e:
        speak(f"Sorry, I couldn't fetch weather information for {city}.")
        update_ui_log(f"Weather error: {str(e)}")

def translate_text():
    """Translate text between languages"""
    try:
        speak("What text would you like to translate?")
        text = takecommand()
        
        speak("To which language? (e.g., Spanish, French)")
        target_lang = takecommand()
        
        translator = Translator()
        translation = translator.translate(text, dest=target_lang)
        
        translated_text = (f"Original text: {text}. "
                           f"Translation to {target_lang}: {translation.text}")
        
        speak(translated_text)
        update_ui_log(translated_text)
    except Exception as e:
        speak("Sorry, I couldn't complete the translation.")
        update_ui_log(f"Translation error: {str(e)}")

def system_info():
    """Provide detailed system information"""
    try:
        # Get system details
        system = platform.system()
        release = platform.release()
        processor = platform.processor()
        
        # CPU and Memory usage
        cpu_usage = psutil.cpu_percent()
        memory = psutil.virtual_memory()
        
        info_message = (
            f"Operating System: {system} {release}. "
            f"Processor: {processor}. "
            f"CPU Usage: {cpu_usage}%. "
            f"Memory Usage: {memory.percent}%."
        )
        
        speak(info_message)
        update_ui_log(info_message)
    except Exception as e:
        speak("Sorry, I couldn't retrieve system information.")
        update_ui_log(f"System info error: {str(e)}")

def find_location():
    """Open Google Maps for a specific location"""
    try:
        speak("What location would you like to find?")
        location = takecommand()
        
        maps_url = f"https://www.google.com/maps/search/{location}"
        wb.open(maps_url)
        
        speak(f"Opening location: {location} on Google Maps")
        update_ui_log(f"Opened Google Maps for {location}")
    except Exception as e:
        speak("Sorry, I couldn't find the location.")
        update_ui_log(f"Location search error: {str(e)}")

def set_countdown_timer():
    """Set a countdown timer"""
    try:
        speak("How many minutes should the timer be set for?")
        duration = takecommand()
        
        minutes = int(''.join(filter(str.isdigit, duration)))
        seconds = minutes * 60
        
        def countdown():
            while seconds > 0:
                t.sleep(1)
                seconds -= 1
            speak("Timer completed!")
            update_ui_log("Countdown timer finished!")
        
        threading.Thread(target=countdown).start()
        speak(f"Timer set for {minutes} minutes.")
        update_ui_log(f"Countdown timer started: {minutes} minutes")
    except Exception as e:
        speak("Sorry, I couldn't set the timer.")
        update_ui_log(f"Timer error: {str(e)}")

def calculator():
    """
    Interactive calculator that performs calculations 
    and continues until user says to stop
    """
    speak("Calculator mode activated. You can perform calculations by speaking.")
    current_calculation = ""
    
    while True:
        try:
            speak("What would you like to calculate?")
            query = takecommand().lower()
            
            # Exit conditions
            if "equals" in query or "result" in query or "stop" in query:
                try:
                    # Evaluate the final calculation
                    result = eval(current_calculation)
                    speak(f"The result is {result}")
                    update_ui_log(f"Calculation: {current_calculation} = {result}")
                    break
                except Exception as calc_error:
                    speak("Error in calculation. Please try again.")
                    update_ui_log(f"Calculation error: {str(calc_error)}")
                    break
            
            
            # Replace spoken words with mathematical symbols
            word_to_symbol = {
                "plus": "+",
                "minus": "-", 
                "multiplied by": "*",
                "into":"*",
                "divided by": "/",
                "power": "**",
                "modulo": "%"
            }
            
            # Replace word operations with symbols
            for word, symbol in word_to_symbol.items():
                query = query.replace(word, symbol)
            
            # Replace spoken numbers with numeric representation
            number_words = {
                'zero': '0', 'one': '1', 'two': '2', 'three': '3', 'four': '4',
                'five': '5', 'six': '6', 'seven': '7', 'eight': '8', 'nine': '9',
                'ten': '10', 'eleven': '11', 'twelve': '12', 'thirteen': '13',
                'fourteen': '14', 'fifteen': '15', 'sixteen': '16', 
                'seventeen': '17', 'eighteen': '18', 'nineteen': '19', 'twenty': '20'
            }
            
            # Replace number words with digits
            for word, digit in number_words.items():
                query = query.replace(word, digit)
            
            # Remove any non-mathematical characters
            query = ''.join(char for char in query if char in '0123456789.+-*/()% ')
            
            # Append to current calculation
            current_calculation += query
            
            # Provide feedback
            speak(f"Current calculation: {current_calculation}")
            update_ui_log(f"Current calculation: {current_calculation}")
        
        except Exception as e:
            speak("Sorry, I couldn't process that calculation. Please try again.")
            update_ui_log(f"Calculator error: {str(e)}")
            break




def main():
    # Start UI in a separate daemon thread
    ui_thread = threading.Thread(target=start_ui, daemon=True)
    ui_thread.start()
    
    # Give UI time to initialize
    t.sleep(2)
    
    # Run assistant on main thread
    print("Starting Jarvis Assistant...")
    update_ui_log("Starting Jarvis Assistant...")
    
    # Welcome message
    wishme()

    while True:
        try:
            query = takecommand()
            if not query:
                continue

            # Open command variations
            if any(phrase in query for phrase in ["open", "launch", "start", "run"]):
                app_name = query.replace('open ', '').replace('launch ', '').replace('start ', '').replace('run ', '').strip()
                open_application(app_name)

            # Time command variations
            elif any(phrase in query for phrase in ["time", "current time", "what time is it", "tell me the time"]):
                time()

            # Date command variations
            elif any(phrase in query for phrase in ["date", "current date", "what is today's date", "give me today's date"]):
                date()

            # Wikipedia search variations
            elif any(phrase in query for phrase in ["wikipedia", "search wikipedia", "find on wikipedia", "look up on wikipedia"]):
                query = query.replace("wikipedia", "").replace("search wikipedia", "").replace("find on wikipedia", "").replace("look up on wikipedia", "").strip()
                search_wikipedia(query)

            # Play music variations
            elif any(phrase in query for phrase in ["play music", "play song", "play a song", "play my favorite music"]):
                song_name = query.replace("play music", "").replace("play song", "").replace("play a song", "").replace("play my favorite music", "").strip()
                play_music(song_name)

            # YouTube command variations
            elif any(phrase in query for phrase in ["open youtube", "go to youtube", "search on youtube", "youtube search", "find on youtube"]):
                search_query = query.replace("open youtube", "").replace("go to youtube", "").replace("search on youtube", "").replace("youtube search", "").replace("find on youtube", "").strip()
                if search_query:
                    search_url = f"https://www.youtube.com/results?search_query={search_query}"
                    wb.open(search_url)
                    speak(f"Searching for {search_query} on YouTube.")
                    print(f"Searching for {search_query} on YouTube.")
                    update_ui_log(f"YouTube search: {search_query}")
                else:
                    wb.open("https://www.youtube.com")
                    speak("Opening YouTube.")
                    print("Opening YouTube.")
                    update_ui_log("Opened YouTube")
            
                        # Weather command
            elif any(phrase in query for phrase in ["weather", "temperature", "forecast"]):
                get_weather()

            # Translation command
            elif any(phrase in query for phrase in ["translate", "translation"]):
                translate_text()

            # System info command
            elif any(phrase in query for phrase in ["system info", "computer details", "system information"]):
                system_info()

            # Location finder
            elif any(phrase in query for phrase in ["find location", "show on map", "open maps"]):
                find_location()

            # Countdown timer
            elif any(phrase in query for phrase in ["set timer", "countdown", "start timer"]):
                set_countdown_timer()
            
            # Add this to your main command handling section
            elif any(phrase in query for phrase in ["calculator", "calculate", "math", "calculation"]):
                calculator()

            # Open Google command variations
            elif any(phrase in query for phrase in ["open google", "search on google", "launch google", "go to google"]):
                wb.open("https://www.google.com")
                speak("Opening Google.")
                update_ui_log("Opened Google")

            # Change assistant's name command variations
            elif any(phrase in query for phrase in ["change your name", "rename you", "what should I call you", "how should I address you"]):
                set_name()

            # Screenshot command variations
            elif any(phrase in query for phrase in ["screenshot", "take a screenshot", "capture screen", "snap a screenshot"]):
                screenshot()

            # Tell a joke command variations
            elif any(phrase in query for phrase in ["tell me a joke", "say a joke", "joke", "make me laugh"]):
                joke = pyjokes.get_joke()
                speak(joke)
                print(joke)
                update_ui_log("Told a joke")

            # Send email command variations
            elif any(phrase in query for phrase in ["send email", "email", "send a message", "send an email", "send a mail"]):
                speak("Whom do you want to send the email to?")
                to_email = get_ui_input("Enter recipient's email address:")
                if to_email:
                    speak("What should be the subject?")
                    subject = get_ui_input("Enter email subject:")
                    if subject:
                        speak("What should I say in the email?")
                        body = takecommand()
                        if body:
                            send_email_gmail(to_email, subject, body)
                        else:
                            speak("Email body was empty, so I didn't send the mail.")
                    else:
                        speak("Subject was empty, cancelling email.")
                else:
                    speak("Email address was empty, cancelling email.")

            # Offline or exit command variations
            elif any(phrase in query for phrase in ["offline", "exit", "quit", "go to sleep", "shut down"]):
                speak("Going offline. Have a good day!")
                update_ui_log("Going offline...")
                break

            # Take note command variations
            elif any(phrase in query for phrase in ["take note", "note down", "write a note", "remember this"]):
                take_note()

            # Reminder command variations
            elif "remind me" in query:
                speak("In how much time should I remind you?")
                time_input = takecommand()
                seconds = parse_time_input(time_input)
                if seconds:
                    speak("What should I remind you about?")
                    message = takecommand()
                    if message:
                        remind_me(seconds, message)
                        speak(f"Okay, I will remind you in {time_input}.")
                        update_ui_log(f"Reminder set for {time_input}: {message}")
                    else:
                        speak("I didn't get the reminder message.")
                else:
                    speak("Sorry, I didn't understand the time duration.")

            # Alarm command variations
            elif any(phrase in query for phrase in ["set alarm", "alarm", "remind me at", "schedule alarm"]):
                speak("Please tell me the time in 24-hour format like 14:30")
                alarm_time = get_ui_input("Set alarm for (HH:MM format, e.g., 14:30):")
                if alarm_time:
                    set_alarm(alarm_time)
                    speak(f"Alarm is set for {alarm_time}")
                    update_ui_log(f"Alarm set for {alarm_time}")
                else:
                    speak("Alarm time was not provided.")
            # Unknown command response
            else:
                speak("I didn't understand that command. Please try again.")
                update_ui_log("Unknown command received")
        except KeyboardInterrupt:
            print("\nShutting down...")
            speak("Goodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")
            update_ui_log(f"Error: {str(e)}")
            continue

if __name__ == "__main__":
    main()