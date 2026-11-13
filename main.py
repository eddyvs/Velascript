import customtkinter as TK
from PIL import Image
import random

app = TK.CTk()
appwidth = 1000
appheight = 1000
app.geometry(f"{appwidth}x{appheight}")






class Pointer:

    def __init__(self, x, y):
        
        self.x = x
        self.y = y
        self.memory = None

        self.configs = TK.CTkImage(
        dark_image=Image.open("./assets/arrow-bottom.png"),
        light_image=Image.open("./assets/arrow-bottom.png"),
        size=(100,100)
        )
        self.getPointer = TK.CTkLabel(app, image=self.configs, text="", fg_color="transparent")
        self.getPointer.grid(row=self.y, column=self.x)
        
    def updateCoordinates(self, x, y):
        self.x = x
        self.y = y
        self.getPointer.grid(row=self.y, column=self.x)

    def get(self, _canvas):
        self.memory = _canvas[self.y][self.x]

    def push(self, _canvas):
        _canvas[self.y][self.x]= self.memory

class Canvas:
    
    paddingX = 20
    paddingY = 20

    def __init__(self, cols, rows):
        self.cols = cols
        self.rows = rows
        self.canvas = [self.cols*[0] for _ in range(rows)] 
        
        
        for row in range(self.rows):
            for col in range(self.cols):
                frame = TK.CTkFrame(master=app, width=(appwidth)/self.cols-2*Canvas.paddingX, height=(appheight)/self.rows-2*Canvas.paddingY)
                frame.grid(row=row, column=col, padx=Canvas.paddingX, pady=Canvas.paddingY)


    def reDrawValues(self):
        for row in range(self.rows):
            for col in range(self.cols):
                label = TK.CTkLabel(app, text=f"{self.canvas[row][col]}")
                label.grid(row=row, column=col)

    def drawSquare(self, col, row):
        label = TK.CTkLabel(app, text=f"{self.canvas[row][col]}")
        label.grid(row=row, column=col)


        




canvas = Canvas(5, 6)
canvas.reDrawValues()
pointer = Pointer(1, 0)


def tick():
    pointerRow = random.randint(0,4)
    pointerColumn = random.randint(0,4)
    app.after(500,tick)
     
    pointer.updateCoordinates(pointerColumn, pointerRow)

    print("hit")



app.after(500, tick)
app.mainloop()
