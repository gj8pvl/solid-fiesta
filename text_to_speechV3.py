"""
This program runs in Windows Terminal. I keep it and the earth_facts file in the windows Documents directory.
To run it in the terminal you need to change to the Documents folder in the terminal "CD Documents" and return then type "python text_to_speechV3.py" and return to run the program.
Just enter earth_facts in box 3 and the program will find it in the Documents Folder.
"""

import os
import pathlib
import subprocess
import base64
import ctypes
import customtkinter as ctk
from tkinter import messagebox

# Set up the main application window
ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

root = ctk.CTk()
root.title("Native Voice TTS Demo")
root.geometry("600x750")

# Global variable to track the speech process
active_speech_process = None

def get_true_documents_path():
    """Queries Windows directly to find the active Documents folder."""
    try:
        buf = ctypes.create_unicode_buffer(ctypes.wintypes.MAX_PATH)
        ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf)
        return pathlib.Path(buf.value)
    except:
        return pathlib.Path.home() / "Documents"

def stop_speech():
    """Aggressively kills the specific process and any rogue PowerShell instances."""
    global active_speech_process
    # 1. Terminate the handle we are tracking
    if active_speech_process:
        if active_speech_process.poll() is None:
            active_speech_process.terminate()
            try:
                active_speech_process.wait(timeout=0.5)
            except subprocess.TimeoutExpired:
                active_speech_process.kill()
        active_speech_process = None
    
    # 2. Safety Net: Kill any remaining powershell.exe instances
    os.system("taskkill /f /im powershell.exe >nul 2>&1")

def speak_native(text):
    """Spawns an independent native Windows process using Base64 encoding."""
    global active_speech_process
    if not text:
        return
    
    # Always stop current speech before starting new one
    stop_speech()
    
    # Encode to Base64 to handle special characters safely
    encoded_text = base64.b64encode(text.encode('utf-16le')).decode('utf-8')
    
    ps_command = (
        f"$bytes = [System.Convert]::FromBase64String('{encoded_text}');"
        f"$text = [System.Text.Encoding]::Unicode.GetString($bytes);"
        f"Add-Type -AssemblyName System.Speech;"
        f"$syn = New-Object System.Speech.Synthesis.SpeechSynthesizer;"
        f"$syn.Speak($text)"
    )
    
    # Start process
    active_speech_process = subprocess.Popen(
        ["powershell", "-NoProfile", "-NonInteractive", "-Command", ps_command], 
        creationflags=subprocess.CREATE_NO_WINDOW
    )

def safe_quit():
    stop_speech()
    root.destroy()

# --- UI Setup ---

# Stop Button (Always accessible)
stop_btn = ctk.CTkButton(root, text="STOP ALL SPEECH", fg_color="#C0392B", hover_color="#E74C3C", 
                         font=("Arial", 16, "bold"), command=stop_speech)
stop_btn.pack(pady=20, padx=20, fill="x")

# Section 1: Embedded Text
section_1 = ctk.CTkFrame(root)
section_1.pack(pady=10, padx=20, fill="x")
ctk.CTkLabel(section_1, text="Way 1: Embedded Text", font=("Arial", 14, "bold")).pack(pady=5)
EMBEDDED_TEXT = "Welcome. This is a demonstration by Peter of text to speech where the text is embedded in the program code."
ctk.CTkButton(section_1, text="Play Embedded Text", command=lambda: speak_native(EMBEDDED_TEXT)).pack(pady=10)

# Section 2: Keyboard Input
section_2 = ctk.CTkFrame(root)
section_2.pack(pady=10, padx=20, fill="x")
ctk.CTkLabel(section_2, text="Way 2: Type your message on the Keyboard and hit enter.", font=("Arial", 14, "bold")).pack(pady=5)
user_entry = ctk.CTkEntry(section_2, width=500, placeholder_text="Type text here and press 'Enter'...")
user_entry.pack(pady=10, padx=20)
user_entry.bind("<Return>", lambda e: speak_native(user_entry.get().strip()))

# Section 3: File Reader
section_3 = ctk.CTkFrame(root)
section_3.pack(pady=10, padx=20, fill="x")
ctk.CTkLabel(section_3, text="Way 3: Read Text File (from Documents)", font=("Arial", 14, "bold")).pack(pady=5)
file_entry = ctk.CTkEntry(section_3, width=500, placeholder_text="Enter the filename stored in the Documents folder. (e.g. test)")
file_entry.pack(pady=10, padx=20)

def handle_file():
    filename = file_entry.get().strip()
    if not filename.endswith('.txt'):
        filename += '.txt'
    
    full_path = get_true_documents_path() / filename
    
    if full_path.exists():
        with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
            speak_native(f.read())
    else:
        messagebox.showerror(
            "File Not Found", 
            f"Could not find: {filename}\n\nSearched in:\n{full_path}"
        )

ctk.CTkButton(section_3, text="Read and Speak File", command=handle_file).pack(pady=10)

# Footer
ctk.CTkButton(root, text="QUIT", fg_color="gray", command=safe_quit).pack(side="bottom", pady=20)

root.mainloop()
