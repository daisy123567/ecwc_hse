import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

class CreditPurchaseAgreementRequest(Document):
    def validate(self):
        total = 0
        for r in self.items:
            r.amount = flt(r.estimated_qty) * flt(r.estimated_rate)
            total += r.amount
        self.total_amount = total
