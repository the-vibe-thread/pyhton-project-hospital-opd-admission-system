import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox
from src.database.db_manager import (
    get_sms_settings,
    set_sms_settings,
    connect,
    get_reminder_days,
    set_reminder_days
)

class SettingsFrame(tb.Frame):
    def __init__(self, master):
        super().__init__(master)
        self._build_ui()
        self._load_sms_settings()

    def _build_ui(self):
        row = 0
        # --- Username/Password section as before ---
        tb.Label(self, text="Change Username", font=("Arial", 14, "bold")).grid(row=row, column=0, columnspan=2, pady=(10,5), sticky="w")
        row += 1
        tb.Label(self, text="New Username:").grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.entry_new_username = tb.Entry(self, width=30)
        self.entry_new_username.grid(row=row, column=1, padx=5, pady=5)
        row += 1
        btn_change_username = tb.Button(self, text="Change Username", bootstyle=INFO, command=self.change_username)
        btn_change_username.grid(row=row, column=0, columnspan=2, pady=(0,10))
        row += 1

        tb.Label(self, text="Change Password", font=("Arial", 14, "bold")).grid(row=row, column=0, columnspan=2, pady=(20,5), sticky="w")
        row += 1
        tb.Label(self, text="Current Password:").grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.entry_current_password = tb.Entry(self, width=30, show="*")
        self.entry_current_password.grid(row=row, column=1, padx=5, pady=5)
        row += 1
        tb.Label(self, text="New Password:").grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.entry_new_password = tb.Entry(self, width=30, show="*")
        self.entry_new_password.grid(row=row, column=1, padx=5, pady=5)
        row += 1
        tb.Label(self, text="Confirm Password:").grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.entry_confirm_password = tb.Entry(self, width=30, show="*")
        self.entry_confirm_password.grid(row=row, column=1, padx=5, pady=5)
        row += 1
        btn_change_password = tb.Button(self, text="Change Password", bootstyle=SUCCESS, command=self.change_password)
        btn_change_password.grid(row=row, column=0, columnspan=2, pady=(0,10))
        row += 1

        # --- SMS Provider Section ---
        tb.Label(self, text="SMS Provider Settings", font=("Arial", 14, "bold")).grid(row=row, column=0, columnspan=2, pady=(20,5), sticky="w")
        row += 1

        tb.Label(self, text="Provider Name (twilio, fast2sms, custom):").grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.entry_sms_provider = tb.Entry(self, width=30)
        self.entry_sms_provider.grid(row=row, column=1, padx=5, pady=5)
        row += 1

        tb.Label(self, text="API Key / Account SID:").grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.entry_sms_key = tb.Entry(self, width=30)
        self.entry_sms_key.grid(row=row, column=1, padx=5, pady=5)
        row += 1

        tb.Label(self, text="API Secret / Auth Token:").grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.entry_sms_secret = tb.Entry(self, width=30, show="*")
        self.entry_sms_secret.grid(row=row, column=1, padx=5, pady=5)
        row += 1

        tb.Label(self, text="Sender/From Number/ID:").grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.entry_sms_sender = tb.Entry(self, width=30)
        self.entry_sms_sender.grid(row=row, column=1, padx=5, pady=5)
        row += 1

        tb.Label(self, text="Extra Params (JSON, optional):").grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.entry_sms_extra = tb.Entry(self, width=30)
        self.entry_sms_extra.grid(row=row, column=1, padx=5, pady=5)
        row += 1

        btn_save_sms = tb.Button(self, text="Save SMS Settings", bootstyle=SUCCESS, command=self.save_sms_settings)
        btn_save_sms.grid(row=row, column=0, columnspan=2, pady=(0, 10))
        row += 1

        # --- Reminder Days Section ---
        tb.Label(self, text="Reminder Days (interval):").grid(row=row, column=0, sticky="e", padx=5, pady=5)
        self.entry_reminder_days = tb.Entry(self, width=30)
        self.entry_reminder_days.grid(row=row, column=1, padx=5, pady=5)
        row += 1
        btn_save_reminder_days = tb.Button(self, text="Save Reminder Days", bootstyle=SUCCESS, command=self.save_reminder_days)
        btn_save_reminder_days.grid(row=row, column=0, columnspan=2, pady=(0, 10))

    def _load_sms_settings(self):
        sms_settings = get_sms_settings()
        self.entry_sms_provider.delete(0, 'end')
        self.entry_sms_key.delete(0, 'end')
        self.entry_sms_secret.delete(0, 'end')
        self.entry_sms_sender.delete(0, 'end')
        self.entry_sms_extra.delete(0, 'end')
        self.entry_sms_provider.insert(0, sms_settings.get('sms_provider', ''))
        self.entry_sms_key.insert(0, sms_settings.get('sms_key', ''))
        self.entry_sms_secret.insert(0, sms_settings.get('sms_secret', ''))
        self.entry_sms_sender.insert(0, sms_settings.get('sms_sender', ''))
        self.entry_sms_extra.insert(0, sms_settings.get('sms_extra', ''))
        # Load reminder days
        reminder_days = get_reminder_days()
        self.entry_reminder_days.delete(0, 'end')
        self.entry_reminder_days.insert(0, str(reminder_days))

    def save_sms_settings(self):
        settings = {
            'sms_provider': self.entry_sms_provider.get().strip(),
            'sms_key': self.entry_sms_key.get().strip(),
            'sms_secret': self.entry_sms_secret.get().strip(),
            'sms_sender': self.entry_sms_sender.get().strip(),
            'sms_extra': self.entry_sms_extra.get().strip(),
        }
        if not settings['sms_provider'] or not settings['sms_key'] or not settings['sms_secret'] or not settings['sms_sender']:
            messagebox.showerror("Validation Error", "All main SMS settings are required.")
            return
        try:
            set_sms_settings(settings)
            messagebox.showinfo("Success", "SMS settings saved.")
        except Exception as e:
            messagebox.showerror("Error", f"Could not save SMS settings: {e}")

    def save_reminder_days(self):
        days = self.entry_reminder_days.get().strip()
        if not days.isdigit() or int(days) < 1:
            messagebox.showerror("Validation Error", "Please enter a valid number of days (>=1).")
            return
        try:
            set_reminder_days(int(days))
            messagebox.showinfo("Success", "Reminder days updated.")
        except Exception as e:
            messagebox.showerror("Error", f"Could not save reminder days: {e}")

    def change_username(self):
        new_username = self.entry_new_username.get().strip()
        if not new_username:
            messagebox.showerror("Validation Error", "Username cannot be empty.")
            return
        try:
            with connect() as con:
                cur = con.cursor()
                cur.execute("UPDATE users SET username=? WHERE id=1", (new_username,))
                con.commit()
            messagebox.showinfo("Success", "Username changed.")
        except Exception as e:
            messagebox.showerror("Error", f"Could not change username: {e}")
        self.entry_new_username.delete(0, "end")

    def change_password(self):
        current_pw = self.entry_current_password.get()
        new_pw = self.entry_new_password.get()
        confirm_pw = self.entry_confirm_password.get()
        if not current_pw or not new_pw or not confirm_pw:
            messagebox.showerror("Validation Error", "All password fields are required.")
            return
        if new_pw != confirm_pw:
            messagebox.showerror("Validation Error", "New passwords do not match.")
            return
        try:
            with connect() as con:
                cur = con.cursor()
                cur.execute("SELECT password FROM users WHERE id=1")
                row = cur.fetchone()
                if row and row[0] == current_pw:
                    cur.execute("UPDATE users SET password=? WHERE id=1", (new_pw,))
                    con.commit()
                    messagebox.showinfo("Success", "Password changed.")
                else:
                    messagebox.showerror("Error", "Current password is incorrect.")
        except Exception as e:
            messagebox.showerror("Error", f"Could not change password: {e}")
        self.entry_current_password.delete(0, "end")
        self.entry_new_password.delete(0, "end")
        self.entry_confirm_password.delete(0, "end")