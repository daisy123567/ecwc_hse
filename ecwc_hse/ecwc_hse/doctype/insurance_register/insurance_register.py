import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

class InsuranceRegister(Document):
    def validate(self):
        if getdate(self.end_date) < getdate(self.start_date):
            frappe.throw("End Date cannot be before Start Date.")
        self.status = utils.insurance_status(self.end_date, getdate(nowdate()))
