import ttkbootstrap as tb
from ttkbootstrap.tableview import Tableview
from tkinter import filedialog, messagebox
import sqlite3
import csv
from .patient_form import PatientForm

class PatientFrame(tb.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.configure(padding=10)
        self.form = None  # Will hold PatientForm instance
        self._build_ui()

    def _build_ui(self):
        # Search bar
        self.search_frame = tb.Frame(self)
        self.search_frame.pack(fill='x', padx=10, pady=5)

        tb.Label(self.search_frame, text="Search:").pack(side='left', padx=(0,5))
        self.search_var = tb.StringVar()
        self.search_var.trace('w', lambda *args: self.refresh())
        search_entry = tb.Entry(self.search_frame, textvariable=self.search_var)
        search_entry.pack(side='left', fill='x', expand=True)

        # Buttons
        self.btn_frame = tb.Frame(self)
        self.btn_frame.pack(fill='x', padx=10, pady=5)

        btn_add = tb.Button(self.btn_frame, text="Add Patient", bootstyle="success", command=self.open_add_patient_form)
        btn_add.pack(side='left')

        btn_export = tb.Button(self.btn_frame, text="Export CSV", bootstyle="secondary", command=self.export_to_csv)
        btn_export.pack(side='right')

        # Tableview for patient list (add "Actions" column)
        columns = ("ID", "First Name", "Last Name", "Age", "DOB", "Phone No", "Address", "Date Registered", "Actions")
        self.table = Tableview(self, coldata=[{"text": c} for c in columns], searchable=True, paginated=True)
        self.table.pack(fill='both', expand=True, padx=10, pady=5)

        # Bind row selection for "View" action using Treeview event
        self.table.bind("<<TreeviewSelect>>", self.on_table_row_selected)

        self.refresh()

    def refresh(self):
        query = self.search_var.get().strip().lower()
        self.table.delete_rows()

        try:
            with sqlite3.connect('data/hospital_opd.db') as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, first_name, last_name, age, dob, phone, address, date_registered FROM patients")
                patients = cursor.fetchall()

            if query:
                patients = [
                    row for row in patients
                    if query in str(row[1]).lower()
                    or query in str(row[2]).lower()
                    or query in str(row[4]).lower()
                ]

            for row in patients:
                row_data = list(row)
                row_data.append("View")
                self.table.insert_row('end', row_data)
        except Exception as e:
            messagebox.showerror("Database Error", f"Could not load patients: {e}")

    def open_add_patient_form(self):
        # Hide patient list UI
        self.search_frame.pack_forget()
        self.btn_frame.pack_forget()
        self.table.pack_forget()

        # Always create a new form to avoid stale input fields
        if self.form is not None:
            self.form.destroy()
            self.form = None

        self.form = PatientForm(self, on_submit=self.save_patient_and_return, on_back=self.show_patient_list)
        self.form.pack(fill="both", expand=True)

    def show_patient_list(self):
        # Hide form
        if self.form:
            self.form.pack_forget()
        # Show patient list UI
        self.search_frame.pack(fill='x', padx=10, pady=5)
        self.btn_frame.pack(fill='x', padx=10, pady=5)
        self.table.pack(fill='both', expand=True, padx=10, pady=5)
        self.refresh()

    def save_patient_and_return(self, data):
        # Save patient
        try:
            with sqlite3.connect('data/hospital_opd.db') as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO patients (first_name, last_name, age, dob, phone, address, date_registered) VALUES (?, ?, ?, ?, ?, ?, ?)",
                    (data["first_name"], data["last_name"], data["age"], data["dob"], data["phone"], data["address"], data["date_registered"])
                )
                conn.commit()
            messagebox.showinfo("Success", "Patient added successfully.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save patient: {e}")
        self.show_patient_list()

    def export_to_csv(self):
        filepath = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            title="Save Patient Data As"
        )
        if not filepath:
            return

        try:
            with sqlite3.connect('data/hospital_opd.db') as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, first_name, last_name, age, dob, phone, address, date_registered FROM patients")
                rows = cursor.fetchall()

            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "First Name", "Last Name", "Age", "DOB", "Phone No", "Address", "Date Registered"])
                writer.writerows(rows)

            messagebox.showinfo("Export Successful", f"Patient data exported to:\n{filepath}")
        except Exception as e:
            messagebox.showerror("Export Failed", f"An error occurred:\n{e}")

    def on_table_row_selected(self, event):
        selected_items = self.table.selection()
        if not selected_items:
            return
        item_id = selected_items[0]
        row_data = self.table.item(item_id, "values")
        # Check if the "Actions" column is "View"
        if row_data and row_data[-1] == "View":
            self.show_patient_details(row_data)

    def show_patient_details(self, row_data):
        detail = (
            f"ID: {row_data[0]}\n"
            f"First Name: {row_data[1]}\n"
            f"Last Name: {row_data[2]}\n"
            f"Age: {row_data[3]}\n"
            f"DOB: {row_data[4]}\n"
            f"Phone No: {row_data[5]}\n"
            f"Address: {row_data[6]}\n"
            f"Date Registered: {row_data[7]}"
        )
        messagebox.showinfo("Patient Details", detail)