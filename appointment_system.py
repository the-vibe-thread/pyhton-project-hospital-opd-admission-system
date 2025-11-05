import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox
import sqlite3
from datetime import datetime, date

class AppointmentForm(tb.LabelFrame):
    def __init__(self, master, on_save):
        super().__init__(master, text="Book New Appointment", padding=10)
        self.on_save = on_save

        tb.Label(self, text="Patient Name:").grid(row=0, column=0, sticky="w")
        self.patient_name = tb.Entry(self, width=30)
        self.patient_name.grid(row=0, column=1, padx=5, pady=5)

        tb.Label(self, text="Appointment Date (YYYY-MM-DD):").grid(row=1, column=0, sticky="w")
        self.app_date = tb.Entry(self, width=30)
        self.app_date.grid(row=1, column=1, padx=5, pady=5)

        tb.Label(self, text="Phone:").grid(row=2, column=0, sticky="w")
        self.phone = tb.Entry(self, width=30)
        self.phone.grid(row=2, column=1, padx=5, pady=5)

        tb.Label(self, text="Reason:").grid(row=3, column=0, sticky="w")
        self.reason = tb.Entry(self, width=30)
        self.reason.grid(row=3, column=1, padx=5, pady=5)

        tb.Button(self, text="Save Appointment", bootstyle=SUCCESS, command=self.save).grid(row=4, column=0, columnspan=2, pady=10)

    def save(self):
        name = self.patient_name.get().strip()
        app_date = self.app_date.get().strip()
        phone = self.phone.get().strip()
        reason = self.reason.get().strip()
        if not name or not app_date:
            messagebox.showerror("Validation Error", "Name and date required.")
            return
        # You may want to add more validation here
        self.on_save({
            "name": name,
            "date": app_date,
            "phone": phone,
            "reason": reason
        })
        self.patient_name.delete(0, 'end')
        self.app_date.delete(0, 'end')
        self.phone.delete(0, 'end')
        self.reason.delete(0, 'end')

class AppointmentManager(tb.Frame):
    def __init__(self, master, on_register_patient):
        super().__init__(master)
        self.on_register_patient = on_register_patient
        self.table = tb.Treeview(self, columns=("name", "date", "phone", "reason"), show="headings")
        self.table.heading("name", text="Name")
        self.table.heading("date", text="Date")
        self.table.heading("phone", text="Phone")
        self.table.heading("reason", text="Reason")
        self.table.pack(fill="both", expand=True, padx=10, pady=10)

        tb.Button(self, text="Register Patient", bootstyle=WARNING, command=self.register_patient).pack(pady=5)

    def refresh(self, appointments):
        for row in self.table.get_children():
            self.table.delete(row)
        for app in appointments:
            self.table.insert("", "end", values=(app["name"], app["date"], app["phone"], app["reason"]))

    def get_selected(self):
        selected = self.table.selection()
        if not selected:
            return None
        return self.table.item(selected[0])["values"]

    def register_patient(self):
        data = self.get_selected()
        if not data:
            messagebox.showwarning("No Selection", "Please select an appointment to register.")
            return
        # Pass appointment data for registration
        self.on_register_patient({
            "name": data[0],
            "date": data[1],
            "phone": data[2],
            "reason": data[3]
        })

class AppointmentFrame(tb.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.appointments = []
        self.load_appointments()
        self.form = AppointmentForm(self, self.save_appointment)
        self.form.pack(fill="x", padx=20, pady=10)
        self.manager = AppointmentManager(self, self.register_patient)
        self.manager.pack(fill="both", expand=True)
        self.refresh_manager()

    def load_appointments(self):
        self.appointments.clear()
        today = date.today()
        # Remove past appointments (before today)
        with sqlite3.connect('data/hospital_opd.db') as conn:
            c = conn.cursor()
            # Only get appointments for today and future, and not registered
            c.execute("DELETE FROM appointments WHERE date(date) < date('now')")
            conn.commit()
            c.execute("SELECT name, date, phone, reason FROM appointments WHERE registered=0 AND date(date) >= date('now')")
            for row in c.fetchall():
                self.appointments.append({
                    "name": row[0],
                    "date": row[1],
                    "phone": row[2],
                    "reason": row[3]
                })

    def save_appointment(self, data):
        # Save to DB, unregistered by default
        try:
            with sqlite3.connect('data/hospital_opd.db') as conn:
                c = conn.cursor()
                c.execute("INSERT INTO appointments (name, date, phone, reason, registered) VALUES (?, ?, ?, ?, 0)",
                          (data["name"], data["date"], data["phone"], data["reason"]))
                conn.commit()
            messagebox.showinfo("Success", "Appointment saved!")
            self.load_appointments()
            self.refresh_manager()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))

    def refresh_manager(self):
        self.manager.refresh(self.appointments)

    def register_patient(self, appointment_data):
        # Here, show your patient registration form, pre-fill data if desired
        # After registration, call self.complete_registration(appointment_data)
        # For demo, we just mark as registered and save patient
        if messagebox.askyesno("Register Patient", f"Register {appointment_data['name']} as patient?"):
            try:
                with sqlite3.connect('data/hospital_opd.db') as conn:
                    c = conn.cursor()
                    # Mark appointment as registered
                    c.execute("UPDATE appointments SET registered=1 WHERE name=? AND date=? AND phone=?",
                              (appointment_data['name'], appointment_data['date'], appointment_data['phone']))
                    # Insert into patients table (do your actual registration logic here)
                    c.execute("INSERT INTO patients (first_name, last_name, age, dob, phone, address) VALUES (?, ?, ?, ?, ?, ?)",
                              (appointment_data['name'], "", 0, "1900-01-01", appointment_data['phone'], ""))
                    conn.commit()
                messagebox.showinfo("Registered", "Patient registered and removed from appointments.")
                self.load_appointments()
                self.refresh_manager()
            except Exception as e:
                messagebox.showerror("DB Error", str(e))