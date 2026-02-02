import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import asyncio
import sys
import os
import json

# Add parent directory to path so we can import core modules
if not getattr(sys, 'frozen', False):
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../python'))) 

# Import your Engine, Config, and DataManager
from main import jan_sutra_main 
from config import REAL_SCHEMES
from data_manager import DataManager
from PIL import Image, ImageTk

# Fix Playwright Browser Path for Frozen App
if getattr(sys, 'frozen', False):
    os.environ["PLAYWRIGHT_BROWSERS_PATH"] = os.path.join(os.path.expanduser("~"), "Library", "Caches", "ms-playwright")

def get_resource_path(relative_path):
    """ Get absolute path to resource """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_path, relative_path)

class JanSutraApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.current_scheme = REAL_SCHEMES["test_demo"] # Default
        self.vault = DataManager()
        
        self.title("JanSutra - The Bull 🐂")
        self.geometry("900x600")
        
        # Configure Styles
        style = ttk.Style()
        style.theme_use('clam') # 'clam' is usually cleaner on Mac/Linux than 'default'
        style.configure("TFrame", background="#2b2b2b")
        style.configure("TLabel", background="#2b2b2b", foreground="white", font=("Arial", 12))
        style.configure("TButton", background="#3b3b3b", foreground="white", font=("Arial", 11))
        style.map("TButton", background=[("active", "#5b5b5b")])
        
        self.configure(bg="#2b2b2b")

        # Layout: Grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- LEFT PANEL (MENU) ---
        self.sidebar_frame = tk.Frame(self, width=160, bg="#1e1e1e")
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_propagate(False) # Force width
        
        # Logo
        try:
            logo_path = get_resource_path("assets/logo.png")
            if os.path.exists(logo_path):
                raw_img = Image.open(logo_path)
                raw_img = raw_img.resize((100, 100))
                self.logo_image = ImageTk.PhotoImage(raw_img)
                lbl = tk.Label(self.sidebar_frame, image=self.logo_image, bg="#1e1e1e")
                lbl.pack(pady=20)
        except Exception as e:
            print(f"Logo error: {e}")

        tk.Label(self.sidebar_frame, text="JanSutra", font=("Arial", 18, "bold"), bg="#1e1e1e", fg="white").pack(pady=(0, 20))
        
        def mk_btn(txt, cmd, color="#333333"):
            btn = tk.Button(self.sidebar_frame, text=txt, command=cmd, bg=color, fg="white", bd=0, highlightthickness=0, pady=10)
            btn.pack(fill="x", padx=10, pady=5)
            
        mk_btn("PM Kisan", self.select_scheme_kisan)
        mk_btn("Surya Ghar", self.select_scheme_surya)
        mk_btn("Test Demo", self.select_scheme_demo)
        
        tk.Label(self.sidebar_frame, text="", bg="#1e1e1e").pack(pady=10) # Spacer
        
        mk_btn("Upload Doc/ID 📄", self.upload_document, color="#2ecc71")
        mk_btn("Add Data ✍️", self.open_details_popup)

        # --- CENTER PANEL (ACTION) ---
        self.main_frame = tk.Frame(self, bg="#2b2b2b")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        self.status_label = tk.Label(self.main_frame, text="Ready to Run", font=("Arial", 24), bg="#2b2b2b", fg="white")
        self.status_label.pack(pady=40)
        
        self.start_btn = tk.Button(self.main_frame, text="START ENGINE 🚀", font=("Arial", 16, "bold"), 
                                   command=self.start_engine, bg="#3498db", fg="white", pady=10, bd=0)
        self.start_btn.pack(pady=20, fill="x")
        
        self.log_box = tk.Text(self.main_frame, height=15, bg="#111", fg="#0f0", font=("Consolas", 10), bd=0)
        self.log_box.pack(pady=10, fill="both", expand=True)
        self.log_box.insert("end", "System initialized...\n")
        
        # --- RIGHT PANEL (VAULT) ---
        self.vault_frame = tk.Frame(self, width=250, bg="#222")
        self.vault_frame.grid(row=0, column=2, sticky="nsew")
        self.vault_frame.grid_propagate(False)
        
        tk.Label(self.vault_frame, text="Vault Data", font=("Arial", 14, "bold"), bg="#222", fg="white").pack(pady=10)
        
        self.vault_box = tk.Text(self.vault_frame, bg="#333", fg="white", font=("Consolas", 10), bd=0)
        self.vault_box.pack(padx=10, pady=10, fill="both", expand=True)
        
        self.refresh_vault_display()

    def refresh_vault_display(self):
        self.vault_box.delete("1.0", "end")
        pretty = json.dumps(self.vault.data, indent=2, ensure_ascii=False)
        self.vault_box.insert("1.0", pretty)

    def select_scheme_kisan(self):
        self.current_scheme = REAL_SCHEMES["pm_kisan"]
        self.status_label.config(text="Target: PM Kisan")
        self.log_message("Loaded PM Kisan Logic.")

    def select_scheme_surya(self):
        self.current_scheme = REAL_SCHEMES["surya_ghar"]
        self.status_label.config(text="Target: Surya Ghar")
        self.log_message("Loaded Surya Ghar Logic.")

    def select_scheme_demo(self):
        self.current_scheme = REAL_SCHEMES["test_demo"]
        self.status_label.config(text="Target: Test Demo")
        self.log_message("Loaded Test Demo Logic.")

    def log_message(self, message):
        print(f"UI_LOG: {message}")
        try:
            self.log_box.insert("end", f"> {message}\n")
            self.log_box.see("end")
        except: pass

    def upload_document(self):
        filepath = filedialog.askopenfilename(filetypes=[("Images", "*.png;*.jpg;*.jpeg")])
        if not filepath: return
        
        self.log_message(f"Processing: {os.path.basename(filepath)}...")
        
        def run_ocr():
            try:
                from ocr_processor import OCRProcessor
                proc = OCRProcessor()
                data = proc.process_document(filepath)
                if data:
                    self.log_message("✅ OCR Data Extracted.")
                    if data.get("name"): self.vault.update_field("personal_details", "full_name", data["name"])
                    if data.get("dob"): self.vault.update_field("personal_details", "dob", data["dob"])
                    if data.get("gender"): self.vault.update_field("personal_details", "gender", data["gender"])
                    if data.get("uid"): self.vault.update_field("personal_details", "aadhaar", data["uid"])
                    
                    self.vault.save_vault()
                    self.after(0, self.refresh_vault_display)
                    self.after(0, lambda: self.log_message("Vault Updated."))
                else:
                    self.after(0, lambda: self.log_message("⚠️ No data found."))
            except Exception as e:
                self.after(0, lambda: self.log_message(f"Error: {e}"))
        
        threading.Thread(target=run_ocr).start()

    def open_details_popup(self):
        win = tk.Toplevel(self)
        win.title("Add Details")
        win.geometry("400x500")
        win.configure(bg="#2b2b2b")
        
        def row(lbl, key, sec="personal_details"):
            f = tk.Frame(win, bg="#2b2b2b")
            f.pack(fill="x", padx=10, pady=5)
            tk.Label(f, text=lbl, width=15, anchor="w", bg="#2b2b2b", fg="white").pack(side="left")
            e = tk.Entry(f, bg="#444", fg="white", insertbackground="white")
            e.pack(side="right", expand=True, fill="x")
            
            curr = self.vault.get_field(sec, key)
            if curr: e.insert(0, curr)
            return e
            
        entries = {}
        entries["full_name"] = (row("Name", "full_name"), "personal_details")
        entries["mobile"] = (row("Mobile", "mobile"), "personal_details")
        entries["aadhaar"] = (row("Aadhaar", "aadhaar"), "personal_details")
        entries["dob"] = (row("DOB", "dob"), "personal_details")
        entries["gender"] = (row("Gender", "gender"), "personal_details")
        entries["father_name"] = (row("Father", "father_name"), "personal_details")
        
        tk.Label(win, text="-----", bg="#2b2b2b", fg="#555").pack(pady=5)
        entries["consumer_id"] = (row("Consumer No", "consumer_id", "scheme_details"), "scheme_details")
        
        def save():
            for k, (entry, sec) in entries.items():
                val = entry.get()
                if val: self.vault.update_field(sec, k, val)
            self.vault.save_vault()
            self.refresh_vault_display()
            win.destroy()
            self.log_message("Manual Data Saved.")
            
        tk.Button(win, text="Save Data", command=save, bg="#27ae60", fg="white", pady=5).pack(pady=20)

    def start_engine(self):
        if not hasattr(self, 'current_scheme'): return
        
        self.status_label.config(text="Running...", fg="#f1c40f")
        self.start_btn.config(state="disabled")
        self.log_message(f"Starting {self.current_scheme['name']}...")
        
        threading.Thread(target=self.run_thread, args=(self.current_scheme,)).start()

    def run_thread(self, scheme):
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(jan_sutra_main(scheme, self.log_message))
            loop.close()
            self.after(0, lambda: self.status_label.config(text="Completed", fg="#2ecc71"))
        except Exception as e:
            self.after(0, lambda: self.log_message(f"Critical Error: {e}"))
            self.after(0, lambda: self.status_label.config(text="Error", fg="#e74c3c"))
        finally:
            self.after(0, lambda: self.start_btn.config(state="normal"))

if __name__ == "__main__":
    app = JanSutraApp()
    app.mainloop()
