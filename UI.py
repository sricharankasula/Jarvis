import tkinter as tk
from tkinter import scrolledtext, simpledialog, messagebox
import threading
import queue
import main  # your main.py assistant functions

class JarvisUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Jarvis Voice Assistant")

        self.text_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=60, height=20, font=("Helvetica", 12))
        self.text_area.pack(padx=10, pady=10)
        self.text_area.config(state=tk.DISABLED)

        self.entry = tk.Entry(root, font=("Helvetica", 12))
        self.entry.pack(fill=tk.X, padx=10, pady=(0, 10))
        self.entry.bind("<Return>", self.on_enter)

        self.speech_queue = queue.Queue()

        self.listen_button = tk.Button(root, text="Speak Command", command=self.start_listening_thread)
        self.listen_button.pack(pady=(0, 10))

        threading.Thread(target=self.process_speech_queue, daemon=True).start()

        # Greet user on start
        threading.Thread(target=self.wish_me, daemon=True).start()

    def display_text(self, text):
        self.text_area.config(state=tk.NORMAL)
        self.text_area.insert(tk.END, text + "\n")
        self.text_area.config(state=tk.DISABLED)
        self.text_area.see(tk.END)

    def on_enter(self, event):
        query = self.entry.get().strip()
        if query:
            self.display_text(f"You: {query}")
            self.entry.delete(0, tk.END)
            self.process_query(query.lower())

    def start_listening_thread(self):
        threading.Thread(target=self.listen_for_command, daemon=True).start()

    def listen_for_command(self):
        self.display_text("Listening for voice command...")
        command = main.takecommand()
        if command:
            self.display_text(f"You (voice): {command}")
            self.process_query(command.lower())
        else:
            self.display_text("Sorry, I did not catch that.")

    def wish_me(self):
        main.wishme()
        assistant_name = main.load_name()
        self.display_text(f"{assistant_name} at your service. Please tell me how may I assist you.")

    def process_query(self, query):
        # Run command processing on a thread to keep UI responsive
        threading.Thread(target=self.handle_query, args=(query,), daemon=True).start()

    def handle_query(self, query):
        try:
            if "time" in query:
                from datetime import datetime
                current_time = datetime.now().strftime("%I:%M:%S %p")
                response = f"The current time is {current_time}"
                self.speak_and_display(response)

            elif "date" in query:
                from datetime import datetime
                now = datetime.now()
                response = f"The current date is {now.day} {now.strftime('%B')} {now.year}"
                self.speak_and_display(response)

            elif "wikipedia" in query:
                query_text = query.replace("wikipedia", "").strip()
                if query_text:
                    self.display_text(f"Searching Wikipedia for '{query_text}'...")
                    try:
                        result = main.wikipedia.summary(query_text, sentences=2)
                        self.speak_and_display(result)
                    except main.wikipedia.exceptions.DisambiguationError:
                        self.speak_and_display("Multiple results found. Please be more specific.")
                    except Exception:
                        self.speak_and_display("I couldn't find anything on Wikipedia.")
                else:
                    self.speak_and_display("Please specify what to search on Wikipedia.")

            elif any(x in query for x in ["play music", "play song", "play a song", "play my favorite music"]):
                song_name = query.replace("play music", "").replace("play song", "").replace("play a song", "").replace("play my favorite music", "").strip()
                self.speak_and_display(f"Playing music {song_name if song_name else ''}".strip())
                main.play_music(song_name)

            elif any(x in query for x in ["open youtube", "go to youtube", "search on youtube", "youtube search", "search youtube"]):
                search_query = query.replace("open youtube", "").replace("go to youtube", "").replace("search on youtube", "").replace("search youtube", "").replace("youtube search", "").strip()
                if search_query:
                    url = f"https://www.youtube.com/results?search_query={search_query}"
                    main.wb.open(url)
                    self.speak_and_display(f"Searching YouTube for {search_query}")
                else:
                    main.wb.open("https://www.youtube.com")
                    self.speak_and_display("Opening YouTube")

            elif any(x in query for x in ["open google", "search on google", "launch google"]):
                main.wb.open("https://www.google.com")
                self.speak_and_display("Opening Google")

            elif any(x in query for x in ["change your name", "rename you", "what should I call you"]):
                self.speak_and_display("What would you like to name me?")
                new_name = main.takecommand()
                if new_name:
                    with open("assistant_name.txt", "w") as file:
                        file.write(new_name)
                    self.speak_and_display(f"Alright, I will be called {new_name} from now on.")
                else:
                    self.speak_and_display("Sorry, I couldn't catch that.")

            elif any(x in query for x in ["screenshot", "take a screenshot", "capture screen"]):
                main.screenshot()
                self.speak_and_display("Screenshot taken and saved.")

            elif any(x in query for x in ["tell me a joke", "say a joke", "joke"]):
                joke = main.pyjokes.get_joke()
                self.speak_and_display(joke)

            elif any(x in query for x in ["send email", "email", "send a message", "send an email", "send a mail"]):
                # Get email details with dialogs
                to_email = simpledialog.askstring("Send Email", "Whom do you want to send the email to?")
                if not to_email:
                    self.speak_and_display("Email recipient is empty.")
                    return

                subject = simpledialog.askstring("Send Email", "What should be the subject?")
                if not subject:
                    self.speak_and_display("Email subject is empty.")
                    return

                self.speak_and_display("What should I say in the email?")
                body = main.takecommand()
                if body:
                    main.send_email_gmail(to_email, subject, body)
                    self.speak_and_display("Email sent successfully.")
                else:
                    self.speak_and_display("Email body was empty, so I didn't send the mail.")

            elif any(x in query for x in ["offline", "exit", "quit", "go to sleep"]):
                self.speak_and_display("Going offline. Have a good day!")
                self.root.quit()

            elif any(x in query for x in ["take note", "note down", "write a note"]):
                self.speak_and_display("Please tell me the note after the beep.")
                note = main.takecommand()
                if note:
                    self.speak_and_display("What should the note be saved as?")
                    filename = main.takecommand()
                    if filename:
                        if not filename.endswith(".txt"):
                            filename += ".txt"
                        file_path = main.os.path.join(main.os.path.expanduser("~\\Documents\\jarvis"), filename)
                        main.os.makedirs(main.os.path.dirname(file_path), exist_ok=True)
                        with open(file_path, 'w') as file:
                            file.write(note)
                        self.speak_and_display(f"Note saved as {filename}")
                    else:
                        self.speak_and_display("Filename was not provided.")
                else:
                    self.speak_and_display("No note was given.")

            elif "remind me" in query:
                self.speak_and_display("In how much time should I remind you?")
                time_input = main.takecommand()
                seconds = main.parse_time_input(time_input)
                if seconds:
                    self.speak_and_display("What should I remind you about?")
                    message = main.takecommand()
                    if message:
                        main.remind_me(seconds, message)
                        self.speak_and_display(f"Okay, I will remind you in {time_input}.")
                    else:
                        self.speak_and_display("I didn't get the reminder message.")
                else:
                    self.speak_and_display("Sorry, I didn't understand the time duration.")

            elif "set alarm" in query:
                self.speak_and_display("Please tell me the time in 24-hour format like 14:30")
                alarm_time = simpledialog.askstring("Set Alarm", "Set alarm for (HH:MM):")
                if alarm_time:
                    main.set_alarm(alarm_time)
                    self.speak_and_display(f"Alarm is set for {alarm_time}")
                else:
                    self.speak_and_display("Alarm time not provided.")

            else:
                self.speak_and_display("Sorry, I didn't understand that.")

        except Exception as e:
            self.speak_and_display(f"An error occurred: {e}")

    def speak_and_display(self, text):
        self.display_text(f"Jarvis: {text}")
        self.speech_queue.put(text)

    def process_speech_queue(self):
        while True:
            text_to_speak = self.speech_queue.get()
            if text_to_speak is None:
                break
            main.speak(text_to_speak)
            self.speech_queue.task_done()


if __name__ == "__main__":
    root = tk.Tk()
    app = JarvisUI(root)
    root.mainloop()
