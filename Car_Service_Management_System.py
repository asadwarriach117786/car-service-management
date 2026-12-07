import os, sqlite3, tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
BASE = os.path.dirname(os.path.abspath(__file__))
RECEIPT_DIR = os.path.join(BASE, "receipts")          
db = sqlite3.connect(os.path.join(BASE, "car_service.db"))
db.execute("""CREATE TABLE IF NOT EXISTS services (
    id INTEGER PRIMARY KEY AUTOINCREMENT, customer TEXT, phone TEXT,
    car_no TEXT, service TEXT, price REAL, date TEXT)""")
db.commit()
SERVICES = {"Oil Change": 3500, "Car Wash": 1500, "Brake Service": 6000,
            "Tyre Change": 2000, "Engine Check": 4000, "AC Service": 5000}
CURRENCY = "AED"
RED, YELLOW, BLACK, WHITE, CARD, FIELD, GREY = "#E8192C", "#FFC700", "#0B0B0B", "#FFFFFF", "#1C1C1C", "#2A2A2A", "#A3A3A3"
def get_font(size, bold=False):
    name = "arialbd.ttf" if bold else "arial.ttf"
    try:
        return ImageFont.truetype(name, size)
    except OSError:
        try:
            return ImageFont.load_default(size)  # Pillow 10.1+
        except TypeError:
            return ImageFont.load_default()
def save_receipt(rid, c, date):
    os.makedirs(RECEIPT_DIR, exist_ok=True)
    path = os.path.join(RECEIPT_DIR, f"receipt_{rid:05d}.jpg")
    img = Image.new("RGB", (600, 700), "white")
    d = ImageDraw.Draw(img)
    d.rectangle([20, 20, 580, 680], outline="black", width=3)
    d.text((300, 65), "800SAYARA", fill="black", font=get_font(40, True), anchor="mm")
    d.text((300, 105), "CAR REPAIR & SERVICE GARAGE, AL QUOZ DUBAI", fill="black", font=get_font(16), anchor="mm")
    rows = [("Receipt No", f"{rid:05d}"), ("Date", date), ("Customer", c["customer"]),
            ("Phone", c["phone"]), ("Car No", c["car_no"]), ("Service", c["service"])]
    y = 160
    for k, v in rows:
        d.text((50, y), k, fill="black", font=get_font(20, True), anchor="lm")
        d.text((260, y), str(v), fill="black", font=get_font(20), anchor="lm")
        d.line([(40, y + 25), (560, y + 25)], fill="black", width=1)
        y += 60
    d.text((560, y + 30), f"Total: {CURRENCY} {c['price']:,.0f}", fill="black", font=get_font(26, True), anchor="rm")
    d.text((300, 630), "Thank you for choosing 800Sayara!", fill="black", font=get_font(18), anchor="mm")
    img.save(path, "JPEG", quality=95)
    return path
def add_service():
    v = {k: e.get().strip() for k, e in entries.items()}
    service = svc.get()
    if not all([v["Customer"], v["Phone"], v["Car No"], service]):
        return messagebox.showwarning("Missing Info", "Please fill customer, phone, car number and select a service.")
    if not HAS_PIL:
        return messagebox.showerror("Pillow Missing",
            "Pillow install nahi hai.\n\nTerminal mein ye chalayein:\npython -m pip install --upgrade pillow\n\nPhir program dobara run karein.")
    price = SERVICES[service]
    date = datetime.now().strftime("%d-%m-%Y %H:%M")
    try:
        cur = db.execute("INSERT INTO services (customer, phone, car_no, service, price, date) VALUES (?,?,?,?,?,?)",
                         (v["Customer"], v["Phone"], v["Car No"], service, price, date))
        c = {"customer": v["Customer"], "phone": v["Phone"], "car_no": v["Car No"], "service": service, "price": price}
        path = save_receipt(cur.lastrowid, c, date)
        db.commit()
    except Exception as err:
        db.rollback()
        return messagebox.showerror("Error", f"Receipt save nahi hui:\n{err}")
    load_table()
    for e in entries.values():
        e.delete(0, tk.END)
    svc.set("")
    price_var.set(f"{CURRENCY} 0")
    messagebox.showinfo("Saved", f"Receipt save ho gayi:\n{path}")
    try:
        os.startfile(path)  
    except AttributeError:
        pass
def on_service(_=None):
    price_var.set(f"{CURRENCY} {SERVICES[svc.get()]:,}" if svc.get() else f"{CURRENCY} 0")

def load_table():
    tree.delete(*tree.get_children())
    for r in db.execute("SELECT id, customer, car_no, service, price, date FROM services ORDER BY id DESC"):
        tree.insert("", tk.END, values=(f"{r[0]:05d}", r[1], r[2], r[3], f"{CURRENCY} {r[4]:,.0f}", r[5]))
root = tk.Tk()
root.title("800Sayara - Car Service System")
root.geometry("900x720")
root.configure(bg=BLACK)
style = ttk.Style()
style.theme_use("clam")
style.configure("TCombobox", fieldbackground=FIELD, background=FIELD, foreground=WHITE, arrowcolor=YELLOW)
style.map("TCombobox", fieldbackground=[("readonly", FIELD)], foreground=[("readonly", WHITE)])
style.configure("Treeview", background=CARD, fieldbackground=CARD, foreground=WHITE, rowheight=28, font=("Segoe UI", 10))
style.configure("Treeview.Heading", background=RED, foreground=WHITE, font=("Segoe UI", 10, "bold"), relief="flat")
style.map("Treeview", background=[("selected", YELLOW)], foreground=[("selected", BLACK)])
tk.Frame(root, bg=RED, height=6).pack(fill="x")
tk.Frame(root, bg=YELLOW, height=6).pack(fill="x")
header = tk.Frame(root, bg=BLACK)
header.pack(pady=15)
logo_path = os.path.join(BASE, "logo.png")
if os.path.exists(logo_path):
    img = tk.PhotoImage(file=logo_path)
    img = img.subsample(max(1, img.width() // 260), max(1, img.height() // 260))
    tk.Label(header, image=img, bg=BLACK).pack()
    header.img = img  # keep reference so the image stays visible
else:
    tk.Label(header, text="800", fg=RED, bg=BLACK, font=("Segoe UI", 30, "bold")).pack(side="left")
    tk.Label(header, text="SAYARA", fg=WHITE, bg=BLACK, font=("Segoe UI", 30, "bold")).pack(side="left")
tk.Label(header, text="CAR REPAIR & SERVICE GARAGE  |  AL QUOZ, DUBAI", fg=YELLOW, bg=BLACK,
         font=("Segoe UI", 10, "bold")).pack(pady=(4, 0))
form = tk.Frame(root, bg=CARD, padx=25, pady=18)
form.pack(fill="x", padx=25)
tk.Label(form, text="NEW SERVICE", bg=CARD, fg=RED, font=("Segoe UI", 13, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))
entries = {}
for row, text in enumerate(["Customer", "Phone", "Car No"], start=1):
    tk.Label(form, text=text, bg=CARD, fg=GREY, font=("Segoe UI", 10)).grid(row=row, column=0, sticky="w", pady=6)
    e = tk.Entry(form, width=38, bg=FIELD, fg=WHITE, insertbackground=WHITE, relief="flat", font=("Segoe UI", 11))
    e.grid(row=row, column=1, sticky="w", padx=12, ipady=5)
    entries[text] = e
tk.Label(form, text="Service", bg=CARD, fg=GREY, font=("Segoe UI", 10)).grid(row=4, column=0, sticky="w", pady=6)
svc = tk.StringVar()
combo = ttk.Combobox(form, textvariable=svc, values=list(SERVICES), state="readonly", width=36, font=("Segoe UI", 11))
combo.grid(row=4, column=1, sticky="w", padx=12, ipady=4)
combo.bind("<<ComboboxSelected>>", on_service)
tk.Label(form, text="Price", bg=CARD, fg=GREY, font=("Segoe UI", 10)).grid(row=5, column=0, sticky="w", pady=6)
price_var = tk.StringVar(value=f"{CURRENCY} 0")
tk.Label(form, textvariable=price_var, bg=CARD, fg=YELLOW, font=("Segoe UI", 16, "bold")).grid(row=5, column=1, sticky="w", padx=12)

tk.Button(form, text="SAVE & GENERATE RECEIPT", command=add_service, bg=RED, fg=WHITE,
          activebackground="#c1121f", activeforeground=WHITE, relief="flat",
          font=("Segoe UI", 11, "bold"), padx=18, pady=8, cursor="hand2").grid(row=6, column=1, sticky="w", padx=12, pady=14)
table_frame = tk.Frame(root, bg=BLACK)
table_frame.pack(fill="both", expand=True, padx=25, pady=18)
cols = ("rid", "customer", "car", "service", "price", "date")
tree = ttk.Treeview(table_frame, columns=cols, show="headings")
for c, t, w in zip(cols, ["Receipt No", "Customer", "Car No", "Service", "Price", "Date"], [95, 150, 120, 170, 110, 150]):
    tree.heading(c, text=t)
    tree.column(c, width=w, anchor="center")
tree.pack(fill="both", expand=True)
load_table()
root.mainloop()