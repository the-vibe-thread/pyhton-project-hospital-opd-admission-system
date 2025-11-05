import ttkbootstrap as tb
from ttkbootstrap.constants import *
from tkinter import messagebox
from src.database.db_manager import connect


class LoginFrame(tb.Frame):
    def __init__(self, master, on_success=None):
        super().__init__(master)
        self.on_success = on_success
        self._paint()

    def _paint(self):
        self.container = tb.Frame(self)
        self.container.place(relx=0.5, rely=0.5, anchor="center")

        label_user = tb.Label(self.container, text="User ID", font=("Arial", 16))
        label_user.pack(pady=(0, 10))

        self.user = tb.Entry(self.container, width=30, font=("Arial", 14))
        self.user.pack(pady=(0, 15))

        label_pwd = tb.Label(self.container, text="Password", font=("Arial", 16))
        label_pwd.pack(pady=(0, 10))

        self.pwd = tb.Entry(self.container, width=30, font=("Arial", 14), show="*")
        self.pwd.pack(pady=(0, 5))

        style = tb.Style()
        style.configure("Big.TCheckbutton", font=("Arial", 12))

        self.show_pwd_var = tb.BooleanVar(value=False)
        chk_show_pwd = tb.Checkbutton(
            self.container,
            text="Show Password",
            variable=self.show_pwd_var,
            command=self._toggle_password_visibility,
            style="Big.TCheckbutton",
        )
        chk_show_pwd.pack(pady=(0, 15))

        # Create a custom style for the button with a larger font
        style = tb.Style()
        style.configure("Big.TButton", font=("Arial", 16))

        btn_login = tb.Button(
            self.container,
            text="Login",
            bootstyle=SUCCESS,
            command=self._check,
            width=20,
            style="Big.TButton"
        )
        btn_login.pack(padx=20, pady=10)

        # Bind Enter key to login
        self.user.bind("<Return>", lambda event: self._check())
        self.pwd.bind("<Return>", lambda event: self._check())
        self.container.bind_all("<Return>", lambda event: self._check())

    def _toggle_password_visibility(self):
        self.pwd.config(show="" if self.show_pwd_var.get() else "*")

    def _check(self):
     username = self.user.get().strip()
     password = self.pwd.get().strip()
     with connect() as con:
        cur = con.cursor()
        cur.execute("SELECT password FROM users WHERE username=?", (username,))
        row = cur.fetchone()
        if row and row[0] == password:
            if self.on_success:
                self.on_success()
        else:
            messagebox.showerror("Login failed", "Invalid credentials")