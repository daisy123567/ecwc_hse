import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

class HSEInspection(Document):
    def validate(self):
        self.open_findings = len([r for r in self.findings if not r.closed])
