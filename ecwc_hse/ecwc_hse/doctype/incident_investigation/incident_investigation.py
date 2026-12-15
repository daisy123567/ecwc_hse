import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

class IncidentInvestigation(Document):
    def after_insert(self):
        if frappe.db.get_value("Incident Report", self.incident, "status") == "Reported":
            frappe.db.set_value("Incident Report", self.incident, "status", "Under Investigation")
