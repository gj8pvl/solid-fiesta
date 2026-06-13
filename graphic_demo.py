import tkinter as tk

def draw_shapes(canvas, entry1, entry2, entry3):
    # Clear the canvas
    canvas.delete("all")
    
    # Get colors from input fields
    color1 = entry1.get()
    color2 = entry2.get()
    color3 = entry3.get()
    
    # Draw Square
    canvas.create_rectangle(50, 50, 250, 250, fill=color1, outline="black")
    
    # Draw Circle
    canvas.create_oval(300, 50, 500, 250, fill=color2, outline="black")
    
    # Draw Triangle
    canvas.create_polygon(650, 250, 750, 50, 850, 250, fill=color3, outline="black")

def main():
    # Setup main window
    root = tk.Tk()
    root.title("Shape Color Visualizer")
    root.geometry("900x400")

    # Input section
    frame = tk.Frame(root)
    frame.pack(pady=10)

    tk.Label(frame, text="Square Color:").pack(side=tk.LEFT)
    entry1 = tk.Entry(frame)
    entry1.insert(0, "red")
    entry1.pack(side=tk.LEFT, padx=5)

    tk.Label(frame, text="Circle Color:").pack(side=tk.LEFT)
    entry2 = tk.Entry(frame)
    entry2.insert(0, "blue")
    entry2.pack(side=tk.LEFT, padx=5)

    tk.Label(frame, text="Triangle Color:").pack(side=tk.LEFT)
    entry3 = tk.Entry(frame)
    entry3.insert(0, "green")
    entry3.pack(side=tk.LEFT, padx=5)

    # Drawing area
    canvas = tk.Canvas(root, width=900, height=300, bg="white")
    canvas.pack()

    # Pass elements to the draw function
    tk.Button(frame, text="Update Shapes", 
              command=lambda: draw_shapes(canvas, entry1, entry2, entry3)).pack(side=tk.LEFT, padx=10)

    # Initial draw
    draw_shapes(canvas, entry1, entry2, entry3)

    root.mainloop()

# This is the "end of the program" gatekeeper
if __name__ == "__main__":
    main()