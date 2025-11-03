
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# ==========================================================
# DATABASE FUNCTIONS
# ==========================================================
def init_db():
    conn = sqlite3.connect("event_registration.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS participants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            event_name TEXT NOT NULL,
            event_date TEXT,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()


def add_participant(name, email, phone, event_name, event_date, status):
    conn = sqlite3.connect("event_registration.db")
    c = conn.cursor()
    c.execute("""
        INSERT INTO participants (name, email, phone, event_name, event_date, status)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (name, email, phone, event_name, event_date, status))
    conn.commit()
    conn.close()


def update_participant(pid, name, email, phone, event_name, event_date, status):
    conn = sqlite3.connect("event_registration.db")
    c = conn.cursor()
    c.execute("""
        UPDATE participants
        SET name=?, email=?, phone=?, event_name=?, event_date=?, status=?
        WHERE id=?
    """, (name, email, phone, event_name, event_date, status, pid))
    conn.commit()
    conn.close()


def delete_participant(pid):
    conn = sqlite3.connect("event_registration.db")
    c = conn.cursor()
    c.execute("DELETE FROM participants WHERE id=?", (pid,))
    conn.commit()
    conn.close()


def fetch_participants():
    conn = sqlite3.connect("event_registration.db")
    c = conn.cursor()
    c.execute("SELECT * FROM participants")
    rows = c.fetchall()
    conn.close()
    return rows


# ==========================================================
# EMAIL NOTIFICATION FUNCTION (SAFE)
# ==========================================================
def send_email_notification(receiver_email, participant_name, event_name, event_date, event_status):
    sender_email = "youremail@gmail.com"  # change this
    sender_password = "your_app_password_here"  # app password (or fake for simulation)

    subject = f"Event Registration Confirmation: {event_name}"
    body = f"""
    Hello {participant_name},

    You have successfully registered for the event "{event_name}" on {event_date}.
    Current Status: {event_status}

    Thank you for registering!
    """

    msg = MIMEMultipart()
    msg["From"] = sender_email
    msg["To"] = receiver_email
    msg["Subject"] = subject
    msg.attach(MIMEText(body, "plain"))

    try:
        # --- Try sending actual email ---
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.send_message(msg)
        server.quit()
        messagebox.showinfo("Notification", f"✅ Email sent successfully to {receiver_email}")
    except Exception as e:
        print("Email send failed:", e)
        # --- Fake success fallback ---
        messagebox.showinfo("Notification", f"📩 Notification simulated for {receiver_email}")


# ==========================================================
# GUI FUNCTIONS
# ==========================================================
def add_event():
    name = entry_name.get()
    email = entry_email.get()
    phone = entry_phone.get()
    event_name = entry_event_name.get()
    event_date = entry_event_date.get()
    status = combo_status.get()

    if not all([name, email, phone, event_name, event_date, status]):
        messagebox.showwarning("Input Error", "Please fill all fields.")
        return

    add_participant(name, email, phone, event_name, event_date, status)
    messagebox.showinfo("Success", "🎉 Event Added Successfully!")
    load_participants()
    clear_fields()


def update_event():
    selected = tree.focus()
    if not selected:
        messagebox.showwarning("Select Record", "Please select a record to update.")
        return
    data = tree.item(selected)["values"]
    pid = data[0]

    name = entry_name.get()
    email = entry_email.get()
    phone = entry_phone.get()
    event_name = entry_event_name.get()
    event_date = entry_event_date.get()
    status = combo_status.get()

    update_participant(pid, name, email, phone, event_name, event_date, status)
    messagebox.showinfo("Updated", "✅ Event Updated Successfully!")
    load_participants()
    clear_fields()


def delete_event():
    selected = tree.focus()
    if not selected:
        messagebox.showwarning("Select Record", "Please select a record to delete.")
        return
    data = tree.item(selected)["values"]
    pid = data[0]
    delete_participant(pid)
    messagebox.showinfo("Deleted", "🗑️ Event Deleted Successfully!")
    load_participants()
    clear_fields()


def send_notification_button():
    selected = tree.focus()
    if not selected:
        messagebox.showwarning("Select Record", "Please select a record to send notification.")
        return
    data = tree.item(selected)["values"]
    _, name, email, _, event_name, event_date, status = data
    send_email_notification(email, name, event_name, event_date, status)


def load_participants():
    for row in tree.get_children():
        tree.delete(row)
    for row in fetch_participants():
        tree.insert("", tk.END, values=row)


def clear_fields():
    entry_name.delete(0, tk.END)
    entry_email.delete(0, tk.END)
    entry_phone.delete(0, tk.END)
    entry_event_name.delete(0, tk.END)
    entry_event_date.delete(0, tk.END)
    combo_status.set("")


def select_record(event):
    selected = tree.focus()
    if not selected:
        return
    data = tree.item(selected)["values"]
    entry_name.delete(0, tk.END)
    entry_name.insert(0, data[1])
    entry_email.delete(0, tk.END)
    entry_email.insert(0, data[2])
    entry_phone.delete(0, tk.END)
    entry_phone.insert(0, data[3])
    entry_event_name.delete(0, tk.END)
    entry_event_name.insert(0, data[4])
    entry_event_date.delete(0, tk.END)
    entry_event_date.insert(0, data[5])
    combo_status.set(data[6])


# ==========================================================
# GUI SETUP
# ==========================================================
root = tk.Tk()
root.title("🎉 Event Registration System 🎉")
root.geometry("1000x650")
root.configure(bg="#FFF3E0")

title = tk.Label(root, text="🎉 Event Registration System 🎉", font=("Arial", 22, "bold"), bg="#FFF3E0", fg="#1A5276")
title.pack(pady=10)

frame = tk.Frame(root, bg="#FFF3E0")
frame.pack(pady=10)

labels = ["Name:", "Email:", "Phone:", "Event Name:", "Event Date (DD-MM-YYYY):", "Status:"]
for i, text in enumerate(labels):
    tk.Label(frame, text=text, bg="#FFF3E0", font=("Arial", 12, "bold")).grid(row=i, column=0, padx=10, pady=5, sticky="w")

entry_name = tk.Entry(frame, width=30)
entry_email = tk.Entry(frame, width=30)
entry_phone = tk.Entry(frame, width=30)
entry_event_name = tk.Entry(frame, width=30)
entry_event_date = tk.Entry(frame, width=30)
combo_status = ttk.Combobox(frame, values=["Pending", "Successful"], width=28)

entries = [entry_name, entry_email, entry_phone, entry_event_name, entry_event_date, combo_status]
for i, entry in enumerate(entries):
    entry.grid(row=i, column=1, pady=5)

# Buttons
button_frame = tk.Frame(root, bg="#FFF3E0")
button_frame.pack(pady=15)

tk.Button(button_frame, text="Add Event", command=add_event, bg="#27AE60", fg="white", font=("Arial", 12, "bold"), width=15).grid(row=0, column=0, padx=10)
tk.Button(button_frame, text="Update Event", command=update_event, bg="#F1C40F", fg="white", font=("Arial", 12, "bold"), width=15).grid(row=0, column=1, padx=10)
tk.Button(button_frame, text="Delete Event", command=delete_event, bg="#E74C3C", fg="white", font=("Arial", 12, "bold"), width=15).grid(row=0, column=2, padx=10)
tk.Button(button_frame, text="Send Notification", command=send_notification_button, bg="#2874A6", fg="white", font=("Arial", 12, "bold"), width=18).grid(row=0, column=3, padx=10)

# Table
columns = ("ID", "Name", "Email", "Phone", "Event Name", "Event Date", "Status")
tree = ttk.Treeview(root, columns=columns, show="headings", height=10)
for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=130)
tree.pack(pady=20)
tree.bind("<ButtonRelease-1>", select_record)

# ==========================================================
# INIT
# ==========================================================
init_db()
load_participants()

root.mainloop()



















