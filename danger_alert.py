import tkinter as tk
import pyttsx3

FLASH_DELAY = 1000  # Delay in milliseconds (1000ms = 1 second)

def flash_animation():
    global is_red
    
    if is_red:
        # Change background rectangle to orange
        canvas.itemconfig(rect, fill="orange")
        is_red = False
        # Schedule the next flash
        root.after(FLASH_DELAY, flash_animation)
    else:
        # Change background rectangle to red
        canvas.itemconfig(rect, fill="red")
        is_red = True
        
        # Force Windows to draw the red color shift onto your screen before speaking
        root.update_idletasks()
        
        # Speak the alert (spaced out so it spells the flight code)
        engine.say(", , Danger. Aircraft entering safety zone. Flight E Z Y 5 8 U T")
        engine.runAndWait()
        
        # Schedule the next flash after the speaking finishes
        root.after(FLASH_DELAY, flash_animation)

# 1. Initialize Text-to-Speech
engine = pyttsx3.init()
engine.setProperty('rate', 150)

# 2. Setup native Windows window and Canvas
root = tk.Tk()
root.title("Flight Danger Alert")
canvas = tk.Canvas(root, width=400, height=300)
canvas.pack()

# 3. Create the enlarged rectangle (50, 50 to 350, 250)
rect = canvas.create_rectangle(50, 50, 350, 250, fill="red")

# 4. Add the two lines of text centered at X=200 using native font strings
canvas.create_text(200, 110, font="Helvetica 52 bold", text="DANGER")
canvas.create_text(200, 190, font="Helvetica 52 bold", text="EZY58UT")

# Track the color toggle state
is_red = True

# 5. Kick off the animation alarm clock
root.after(FLASH_DELAY, flash_animation)

# 6. Keep the desktop window open
root.mainloop()