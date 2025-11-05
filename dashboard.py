import ttkbootstrap as tb
from ttkbootstrap.constants import *

class DashboardFrame(tb.Frame):
    def __init__(self, master):
        super().__init__(master)
        self._paint()

    def _paint(self):
        nb = tb.Notebook(self, bootstyle="primary")
        nb.pack(fill='both', expand=True)
        from src.ui.patient_management import PatientFrame
        from src.ui.appointment_system import AppointmentFrame
        from src.ui.setting import SettingsFrame

        nb.add(PatientFrame(nb), text="Patients")
        nb.add(AppointmentFrame(nb), text="Appointments")
        # ... inside your _paint or setup method:
        nb.add(SettingsFrame(nb), text="Settings")