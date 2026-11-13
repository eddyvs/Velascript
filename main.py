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
        self.direction = None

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
        readValue = _canvas[self.y][self.x]
        if readValue == None:
            return self.memory
        elif readValue not in ["←", "→", "↑", "↓"]:
            self.memory = readValue
            return self.memory
        elif readValue in ["←", "→", "↑", "↓"]:
            self.direction = readValue
            return self.direction

    def push(self, _canvas):
        _canvas[self.y][self.x]= self.memory
        return self.memory

    def move(self, direction):
        if direction == "L":
            self.x-=1
        elif direction == "R":
            self.x+=1
        elif direction == "U":
            self.y-=1
        elif direction == "D":
            self.y+=1
        self.getPointer.grid(row=self.y, column=self.x)

    def evaluate(self):

        if self.direction==None:
            return None

        elif self.direction in ["←", "→", "↑", "↓"]:
            if self.direction == "←":
                self.move("L")
            elif self.direction == "→":
                self.move("R")
            elif self.direction == "↑":
                self.move("U")
            elif self.direction == "↓":
                self.move("D")
        else:
            return None



class Canvas:
    
    paddingX = 20
    paddingY = 20

    def __init__(self, cols, rows):
        self.cols = cols
        self.rows = rows
        self.canvas = [self.cols*[None] for _ in range(rows)] 
        
        
        for row in range(self.rows):
            for col in range(self.cols):
                frame = TK.CTkFrame(master=app, width=(appwidth)/self.cols-2*Canvas.paddingX, height=(appheight)/self.rows-2*Canvas.paddingY)
                frame.grid(row=row, column=col, padx=Canvas.paddingX, pady=Canvas.paddingY)


    def reDrawValues(self):
        for row in range(self.rows):
            for col in range(self.cols):
                label = TK.CTkLabel(app, text=f"{self.canvas[row][col]}")
                label.grid(row=row, column=col)

    def reDrawValue(self, col, row):
        label = TK.CTkLabel(app, text=f"{self.canvas[row][col]}")
        label.grid(row=row, column=col)




        




canvas = Canvas(5, 6)
canvas.canvas[0][0]="→"
canvas.canvas[0][4]="↓"
canvas.reDrawValues()
pointer = Pointer(0, 0)


def tick():
    app.after(500,tick)

    pointer.get(canvas.canvas)
    pointer.evaluate()

    canvas.reDrawValue(pointer.x, pointer.y)
    pointer.updateCoordinates(pointer.x, pointer.y)
    
    



app.after(500, tick)
app.mainloop()
