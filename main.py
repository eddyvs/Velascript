import customtkinter as TK
from PIL import Image

app = TK.CTk()
appwidth = 1000
appheight = 1000
app.geometry(f"{appwidth}x{appheight}")

rows, cols = 5, 5





pointer = TK.CTkImage(
    dark_image=Image.open("./assets/arrow-bottom.png"),
    light_image=Image.open("./assets/arrow-bottom.png"),
    size=(100,100)
)


for row in range(rows):
    for col in range(cols):
        paddingX = 20
        paddingY = 20
        frame = TK.CTkFrame(master=app, width=(appwidth)/cols-2*paddingX, height=(appheight)/cols-2*paddingY)
        frame.grid(row=row, column=col, padx=paddingX, pady=paddingY)

image_label = TK.CTkLabel(app, image=pointer, text="")
image_label.grid(row=0, column=0)

app.mainloop()
