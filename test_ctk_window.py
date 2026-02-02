import customtkinter as ctk

print("Starting CTk...")
app = ctk.CTk()
print("Window created.")
app.geometry("400x400")
print("Geometry set.")
app.after(1000, lambda: app.destroy())
print("Loop starting...")
app.mainloop()
print("Done.")
