import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

import ttkbootstrap as tb
from src.ui.login_window import LoginFrame
from src.ui.dashboard import DashboardFrame
from src.database.db_manager import init_db

class App(tb.Window):
    def __init__(self):
        super().__init__(themename="flatly", title="OPD System", size=(950, 650))
        self.login_frame = LoginFrame(self, on_success=self.show_dashboard)
        self.dashboard_frame = DashboardFrame(self)
        self.login_frame.pack(fill='both', expand=True)
        self.dashboard_frame.pack_forget()  # Hide dashboard at start

    def show_dashboard(self):
        self.login_frame.pack_forget()
        self.dashboard_frame.pack(fill='both', expand=True)

def main():
    init_db()
    app = App()
    app.state('zoomed')
    app.mainloop()

if __name__ == "__main__":
    main()