import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

class WeeklyTargetPlan(Document):
    def validate(self):
        self.week_end = utils.week_end(self.week_start)
