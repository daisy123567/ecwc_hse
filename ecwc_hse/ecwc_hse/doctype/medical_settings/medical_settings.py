import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

class MedicalSettings(Document):
    def validate(self):
        if flt(self.employee_percent) + flt(self.company_percent) != 100:
            frappe.throw("Employee % and Company % must add up to 100.")
