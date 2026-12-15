import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

class RenewalRequest(Document):
    def validate(self):
        if getdate(self.new_end_date) < getdate(self.new_start_date):
            frappe.throw("New End Date cannot be before New Start Date.")

    def on_update(self):
        if self.status == "Renewed" and not self.applied:
            reg = frappe.get_doc("Insurance Register", self.insurance_register)
            reg.start_date, reg.end_date = self.new_start_date, self.new_end_date
            if self.new_premium:
                reg.premium = self.new_premium
            existing = [c.employee_category for c in reg.covered_categories]
            for c in self.new_covered_categories:
                if c.employee_category not in existing:
                    reg.append("covered_categories", {"employee_category": c.employee_category, "included": c.included})
            reg.save(ignore_permissions=True)
            self.db_set("applied", 1)
