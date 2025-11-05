import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox
import re
from datetime import date

class PatientForm(tb.Frame):
    def __init__(self, parent=None, on_submit=None, on_back=None):
        super().__init__(parent)
        self.on_submit = on_submit
        self.on_back = on_back
        self._build_form()

    def _build_form(self):
        padding = {'padx': 10, 'pady': 5}

        # First Name
        tb.Label(self, text="First Name:", font=("Arial", 12)).grid(row=0, column=0, sticky="w", **padding)
        self.entry_first_name = tb.Entry(self, width=30)
        self.entry_first_name.grid(row=0, column=1, **padding)

        # Last Name
        tb.Label(self, text="Last Name:", font=("Arial", 12)).grid(row=1, column=0, sticky="w", **padding)
        self.entry_last_name = tb.Entry(self, width=30)
        self.entry_last_name.grid(row=1, column=1, **padding)

        # Age
        tb.Label(self, text="Age:", font=("Arial", 12)).grid(row=2, column=0, sticky="w", **padding)
        self.entry_age = tb.Entry(self, width=30)
        self.entry_age.grid(row=2, column=1, **padding)

        # Date of Birth
        tb.Label(self, text="Date of Birth (YYYY-MM-DD):", font=("Arial", 12)).grid(row=3, column=0, sticky="w", **padding)
        self.entry_dob = tb.Entry(self, width=30)
        self.entry_dob.grid(row=3, column=1, **padding)

        # Phone Number
        tb.Label(self, text="Phone No:", font=("Arial", 12)).grid(row=4, column=0, sticky="w", **padding)
        self.entry_phone = tb.Entry(self, width=30)
        self.entry_phone.grid(row=4, column=1, **padding)

        # Address (multi-line Text widget)
        tb.Label(self, text="Address:", font=("Arial", 12)).grid(row=5, column=0, sticky="w", **padding)
        self.entry_address = tb.Text(self, width=30, height=3, wrap="word")
        self.entry_address.grid(row=5, column=1, **padding)

        # Buttons row
        btn_submit = tb.Button(self, text="Submit", bootstyle=SUCCESS, command=self._on_submit)
        btn_submit.grid(row=6, column=0, pady=(20, 10), padx=10, sticky="ew")

        btn_back = tb.Button(self, text="Back", bootstyle=SECONDARY, command=self._on_back)
        btn_back.grid(row=6, column=1, pady=(20, 10), padx=10, sticky="ew")

    def _on_submit(self):
        first_name = self.entry_first_name.get().strip()
        last_name = self.entry_last_name.get().strip()
        age = self.entry_age.get().strip()
        dob = self.entry_dob.get().strip()
        phone = self.entry_phone.get().strip()
        address = self.entry_address.get("1.0", "end").strip()  # Use Text widget's method

        # Basic validations
        if not first_name:
            messagebox.showerror("Validation Error", "First name is required.")
            return
        if not last_name:
            messagebox.showerror("Validation Error", "Last name is required.")
            return
        if not age or not age.isdigit() or not (0 < int(age) < 120):
            messagebox.showerror("Validation Error", "Enter a valid age between 1 and 120.")
            return
        if not dob or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", dob):
            messagebox.showerror("Validation Error", "Enter a valid date of birth (YYYY-MM-DD).")
            return
        if not phone or not re.fullmatch(r"\d{7,15}", phone):
            messagebox.showerror("Validation Error", "Enter a valid phone number (7-15 digits).")
            return
        if not address:
            messagebox.showerror("Validation Error", "Address is required.")
            return

        patient_data = {
            "first_name": first_name,
            "last_name": last_name,
            "age": int(age),
            "dob": dob,
            "phone": phone,
            "address": address,
            "date_registered": date.today().isoformat()
        }

        if self.on_submit:
            self.on_submit(patient_data)

        self.pack_forget()

    def _on_back(self):
        self.pack_forget()
        if self.on_back:
            self.on_back()