import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

class HSEAnnualPlan(Document):
    def validate(self):
        for r in self.objectives:
            r.progress = utils.okr_progress(r.achieved, r.target)
