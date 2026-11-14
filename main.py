import customtkinter as TK
from PIL import Image
import ops



app = TK.CTk()
appwidth = 1000
appheight = 1000
app.geometry(f"{appwidth}x{appheight}")








canvas = Canvas(6, 6)
canvas.canvas[0] = ["→", "G", 3, "+", 4, "↓"]
canvas.canvas[1]=["?", 7, "=", None, "P", "←"]
for c in range(6):
    canvas.reDrawValue(c, 0)
    canvas.reDrawValue(c, 1)

pointer = Pointer(0, 0, canvas)


def tick():
    pointer.step()
    app.after(500,tick)




app.after(500, tick)
app.mainloop()
