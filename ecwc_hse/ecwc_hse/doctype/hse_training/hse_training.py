import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

HSE_TYPES = ["Induction Training", "Job-Specific HSE Training", "Toolbox Talk", "Daily Activity Briefing",
             "HSE Demonstration", "HSE Meeting", "HSE Campaign", "HSE Site Tour", "First Aid Training"]
CLINIC_TYPES = ["First Aid Training", "Clinical Training", "Refresher Training", "Staff Orientation"]


class HSETraining(Document):
    def validate(self):
        allowed = CLINIC_TYPES if self.training_category == "Clinic" else HSE_TYPES
        if self.training_type not in allowed:
            frappe.throw("{0} is not a {1} training type.".format(self.training_type, self.training_category))
        self.total_participants = len(self.participants)
