
import tkinter as tk
from tkinter import scrolledtext
import threading
import os
import webbrowser
import subprocess
import datetime
from pathlib import Path
import pyttsx3
import speech_recognition as sr
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY", "")
MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
client = OpenAI(api_key=API_KEY) if API_KEY else None

# ---------------- VOICE ----------------

voice = pyttsx3.init()
voice.setProperty("rate", 175)

voices = voice.getProperty("voices")
for v in voices:
    if "male" in v.name.lower():
        voice.setProperty("voice", v.id)
        break

voice_lock = threading.Lock()

def speak(message):
    def run():
        try:
            with voice_lock:
                voice.say(message)
                voice.runAndWait()
        except Exception:
            pass

    threading.Thread(target=run, daemon=True).start()


# ---------------- COMMAND SYSTEM ----------------

HOME = Path.home()

FOLDERS = {
    "downloads": HOME / "Downloads",
    "download": HOME / "Downloads",
    "documents": HOME / "Documents",
    "desktop": HOME / "Desktop",
    "pictures": HOME / "Pictures",
    "music": HOME / "Music",
    "videos": HOME / "Videos",
}

WEBSITES = {
    "youtube": "https://youtube.com",
    "google": "https://google.com",
    "chatgpt": "https://chatgpt.com",
    "gmail": "https://gmail.com",
    "facebook": "https://facebook.com",
    "instagram": "https://instagram.com",
    "wikipedia": "https://wikipedia.org",
    "github": "https://github.com",
}

APPS = {
    "notepad": ["notepad.exe"],
    "calculator": ["calc.exe"],
    "calc": ["calc.exe"],
    "paint": ["mspaint.exe"],
    "file explorer": ["explorer.exe"],
    "explorer": ["explorer.exe"],
    "task manager": ["taskmgr.exe"],
    "command prompt": ["cmd.exe"],
    "terminal": ["wt.exe"],
    "settings": ["explorer.exe", "ms-settings:"],
    "control panel": ["control.exe"],
    "vscode": ["code"],
    "visual studio code": ["code"],
    "chrome": ["chrome"],
    "google chrome": ["chrome"],
    "edge": ["msedge"],
    "microsoft edge": ["msedge"],
    "wordpad": ["write.exe"],
}

def open_app(name):
    command = APPS.get(name)

    if not command:
        return False, "I don't have that application in my command list yet."

    try:
        if name in ("settings",):
            os.startfile("ms-settings:")
        else:
            subprocess.Popen(command, shell=False)
        return True, "Opening " + name.title() + "."
    except Exception:
        return False, (
            "I couldn't find " + name.title() +
            ". It may not be installed or available on this computer."
        )


def handle_command(message):
    text = message.lower().strip()
    text = text.replace("please", "").strip()

    # Time and date
    if any(x in text for x in ["what time", "tell me the time", "current time"]):
        return True, "The time is " + datetime.datetime.now().strftime("%I:%M %p")

    if any(x in text for x in ["what is the date", "today's date", "what date"]):
        return True, "Today is " + datetime.datetime.now().strftime("%A, %d %B %Y")

    # Open / launch commands
    prefixes = [
        "open ", "launch ", "start ", "run ",
        "show me ", "go to ", "take me to "
    ]

    target = None

    for prefix in prefixes:
        if text.startswith(prefix):
            target = text[len(prefix):].strip()
            break

    if target is None:
        return False, None

    # Remove common extra words
    for ending in [" for me", " now", " please"]:
        if target.endswith(ending):
            target = target[:-len(ending)].strip()

    # Website
    if target in WEBSITES:
        webbrowser.open(WEBSITES[target])
        return True, "Opening " + target.title() + "."

    # Folder
    if target in FOLDERS:
        folder = FOLDERS[target]
        try:
            if folder.exists():
                os.startfile(str(folder))
                return True, "Opening your " + target.title() + " folder."
            return True, "That folder doesn't exist on this computer."
        except Exception:
            return True, "I couldn't open that folder."

    # App
    if target in APPS:
        success, answer = open_app(target)
        return True, answer

    # Search the web
    if target.startswith("search for "):
        query = target.replace("search for ", "", 1).strip()
        if query:
            webbrowser.open(
                "https://www.google.com/search?q=" +
                webbrowser.quote(query)
            )
            return True, "Searching Google for " + query + "."

    if target.startswith("search "):
        query = target.replace("search ", "", 1).strip()
        if query:
            webbrowser.open(
                "https://www.google.com/search?q=" +
                webbrowser.quote(query)
            )
            return True, "Searching Google for " + query + "."

    return False, None


# ---------------- AURA DASHBOARD ----------------

class AuraAI:

    def __init__(self, root):
        self.root = root
        self.root.title("AURA AI | Personal Assistant")
        self.root.geometry("1100x750")
        self.root.minsize(850, 600)
        self.root.configure(bg="#080d19")

        self.build_ui()
        self.add_message(
            "AURA",
            "Hello! I'm AURA. I can chat, open applications, "
            "open folders and websites, and search the web. "
            "Try saying: Open Notepad."
        )

    def build_ui(self):

        header = tk.Frame(self.root, bg="#101b30", height=80)
        header.pack(fill="x")

        tk.Label(
            header,
            text="A U R A",
            font=("Segoe UI", 27, "bold"),
            fg="#55dcff",
            bg="#101b30"
        ).pack(side="left", padx=25, pady=15)

        tk.Label(
            header,
            text="PERSONAL AI  •  DESKTOP CONTROL SYSTEM",
            font=("Segoe UI", 10),
            fg="#8ba9c8",
            bg="#101b30"
        ).pack(side="right", padx=25)

        main = tk.Frame(self.root, bg="#080d19")
        main.pack(fill="both", expand=True, padx=25, pady=20)

        self.chat = scrolledtext.ScrolledText(
            main,
            bg="#0d1627",
            fg="#d9eaff",
            font=("Segoe UI", 12),
            insertbackground="white",
            relief="flat",
            wrap="word",
            padx=20,
            pady=20
        )
        self.chat.pack(fill="both", expand=True)
        self.chat.config(state="disabled")

        bottom = tk.Frame(self.root, bg="#101b30")
        bottom.pack(fill="x", padx=25, pady=(0, 12))

        self.entry = tk.Entry(
            bottom,
            bg="#17243a",
            fg="white",
            insertbackground="white",
            font=("Segoe UI", 13),
            relief="flat"
        )
        self.entry.pack(
            side="left",
            fill="x",
            expand=True,
            padx=12,
            pady=15
        )
        self.entry.bind("<Return>", lambda event: self.send())

        tk.Button(
            bottom,
            text="SEND",
            command=self.send,
            bg="#087fa5",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=20,
            cursor="hand2"
        ).pack(side="left", padx=5)

        tk.Button(
            bottom,
            text="🎙 VOICE",
            command=self.listen,
            bg="#174d63",
            fg="white",
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padx=15,
            cursor="hand2"
        ).pack(side="left", padx=10)

        self.status = tk.Label(
            self.root,
            text="● AURA SYSTEM READY",
            bg="#080d19",
            fg="#39e6b0",
            font=("Segoe UI", 9)
        )
        self.status.pack(anchor="w", padx=30, pady=(0, 10))

    def add_message(self, sender, message):
        self.chat.config(state="normal")
        self.chat.insert("end", "\n" + sender + "\n", "sender")
        self.chat.insert("end", message + "\n\n")
        self.chat.tag_config(
            "sender",
            foreground="#55dcff",
            font=("Segoe UI", 10, "bold")
        )
        self.chat.see("end")
        self.chat.config(state="disabled")

    def send(self):
        message = self.entry.get().strip()

        if not message:
            return

        self.entry.delete(0, "end")
        self.add_message("YOU", message)
        self.status.config(text="● PROCESSING...", fg="#f5c451")

        threading.Thread(
            target=self.process,
            args=(message,),
            daemon=True
        ).start()

    def process(self, message):

        # First check desktop commands
        is_command, answer = handle_command(message)

        if not is_command:

            if client:
                try:
                    response = client.responses.create(
                        model=MODEL,
                        instructions=(
                            "You are AURA, a helpful desktop AI assistant. "
                            "Be intelligent, friendly and concise. "
                            "You cannot control the computer unless a "
                            "specific desktop command has been executed."
                        ),
                        input=message
                    )
                    answer = response.output_text

                except Exception as error:
                    answer = "AI connection error: " + str(error)

            else:
                answer = (
                    "I can open applications, folders and websites. "
                    "I also need an API key to answer general questions. "
                    "Try: Open Calculator."
                )

        self.root.after(0, lambda: self.finish(answer))

    def finish(self, answer):
        self.add_message("AURA", answer)
        self.status.config(text="● AURA READY", fg="#39e6b0")
        speak(answer)

    def listen(self):
        self.status.config(text="● LISTENING...", fg="#55dcff")

        threading.Thread(
            target=self.listen_worker,
            daemon=True
        ).start()

    def listen_worker(self):
        recognizer = sr.Recognizer()

        try:
            with sr.Microphone() as source:
                recognizer.adjust_for_ambient_noise(
                    source, duration=0.5
                )
                audio = recognizer.listen(
                    source,
                    timeout=5,
                    phrase_time_limit=10
                )

            recognized = recognizer.recognize_google(audio)

            self.root.after(
                0,
                lambda: self.voice_received(recognized)
            )

        except Exception:
            self.root.after(
                0,
                lambda: self.status.config(
                    text="● MIC ERROR — CHECK MICROPHONE",
                    fg="#ff7070"
                )
            )

    def voice_received(self, message):
        self.entry.delete(0, "end")
        self.entry.insert(0, message)
        self.send()


if __name__ == "__main__":
    root = tk.Tk()
    app = AuraAI(root)
    root.mainloop()
