import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

class CompensationRequest(Document):
    def validate(self):
        if not self.addressed_to:
            cat = frappe.db.get_value("Employee", self.employee, "custom_employee_category") if self.employee else None
            self.addressed_to = "EIC" if (self.reference_type == "Accident Notification" or cat == "Daily Labourer") else "Insurance Team"
        if self.status == "Sent" and not self.date_sent:
            self.date_sent = nowdate()
        if self.status == "Received" and (not self.date_received or not flt(self.amount_received)):
            frappe.throw("Enter the date and the amount received.")

    def on_update(self):
        mapping = {"Draft": "Not Requested", "Sent": "Requested", "Received": "Received", "Rejected": "Rejected"}
        if self.reference_type and self.reference_name:
            frappe.db.set_value(self.reference_type, self.reference_name, "compensation_status", mapping.get(self.status))
