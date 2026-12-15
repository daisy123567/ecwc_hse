import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

class CorrectiveAction(Document):
    def validate(self):
        if self.action_type == "Work Stoppage" and self.stoppage_from and self.stoppage_to:
            if frappe.utils.get_datetime(self.stoppage_to) < frappe.utils.get_datetime(self.stoppage_from):
                frappe.throw("Stoppage To cannot be before Stoppage From.")
        self.closed_on = (self.closed_on or nowdate()) if self.status == "Closed" else None

    def on_update(self):
        if self.source_type == "HSE Audit" and self.source_name and self.source_row:
            frappe.db.set_value("Audit Non-Conformity", self.source_row,
                                {"corrective_action": self.name, "corrective_action_status": self.status})
            from ecwc_hse.ecwc_hse.doctype.hse_audit.hse_audit import refresh_status
            refresh_status(self.source_name)
