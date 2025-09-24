import tkinter as tk
from tkinter import *
import platform

class ScrollableGrid(tk.Frame):
    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)

        # Canvas + vertical scrollbar
        self.canvas = tk.Canvas(self, highlightthickness=0)
        self.vbar = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.vbar.set)

        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.vbar.grid(row=0, column=1, sticky="ns")
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # The frame that will hold grid-managed widgets
        self.content = tk.Frame(self.canvas)
        self.window_id = self.canvas.create_window((0, 0), window=self.content, anchor="nw")

        # Keep scrollregion in sync with content size
        self.content.bind("<Configure>", self._on_content_configure)
        # Keep the inner frame width equal to canvas width 
        self.canvas.bind("<Configure>", self._on_canvas_configure)

        # Mouse wheel support 
        self._bind_mousewheel()

    def _on_content_configure(self, event):
        # Update scrollable area to fit content
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        # Make inner frame match the canvas width so it doesn't look cut off
        self.canvas.itemconfigure(self.window_id, width=event.width)

    def _bind_mousewheel(self):
        system = platform.system()
        if system == "Windows":
            self.canvas.bind_all("<MouseWheel>", self._on_mousewheel_windows)
        elif system == "Darwin":  # macOS
            self.canvas.bind_all("<MouseWheel>", self._on_mousewheel_macos)
        else:  # Linux (X11)
            self.canvas.bind_all("<Button-4>", self._on_mousewheel_linux_up)
            self.canvas.bind_all("<Button-5>", self._on_mousewheel_linux_down)

    def _on_mousewheel_windows(self, event):
        self.canvas.yview_scroll(int(-event.delta/120), "units")

    def _on_mousewheel_macos(self, event):
        self.canvas.yview_scroll(int(-event.delta), "units")

    def _on_mousewheel_linux_up(self, event):
        self.canvas.yview_scroll(-1, "units")

    def _on_mousewheel_linux_down(self, event):
        self.canvas.yview_scroll(1, "units")


# Demo: grid a bunch of frames and labels inside the scrollable area
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Scrollable grid of frames")
    root.geometry("500x400")

    sg = ScrollableGrid(root)
    sg.pack(fill="both", expand=True)

    rows, cols = 20, 3  # try increasing rows to see scrolling


    cell1=Frame(sg.content,highlightbackground="red",bd=3,highlightthickness=2)
    tk.Label(cell1, text="Student profile").grid(row=0, column=0, sticky="w")
    cell1.grid(row=0, column=0, padx=6, pady=6, sticky="nsew")

    cell2=Frame(sg.content,highlightbackground="red",bd=3,highlightthickness=2)
    tk.Label(cell2, text="Which course do you want to enrol in").grid(row=1, column=0, sticky="w")
    cell2.grid(row=1, column=0, padx=6, pady=6, sticky="nsew")

    buttonCell=Frame(sg.content)
    buttonCell.grid(row=1, column=1, padx=6, pady=6, sticky="nsew")
    selectCourseButton=Button(buttonCell, text="Done").grid(row=1, column=0, sticky="w")
    




    cell3=Frame(sg.content, highlightbackground="red",bd=3,highlightthickness=2)
    cell3.grid(row=2, column=0, padx=6, pady=6, sticky="nsew")
    subjectFrame=Frame(cell3)
    subjectFrame.grid(row=2, column=0, sticky="w")
    tk.Label(subjectFrame,text="Specialist Mathematics").pack()
    tk.Label(subjectFrame,text="Caaalculus and advanced mathematical concepts").pack()
    tk.Label(subjectFrame,text="12 weeks").pack()
    tk.Label(subjectFrame,text="Date joined").pack()
    tk.Label(subjectFrame,text="Instructor").pack()

    



    #Make columns expand evenly
    for c in range(cols):
        sg.content.grid_columnconfigure(c, weight=1)

    root.mainloop()
