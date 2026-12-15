import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

class DeathCompensation(Document):
    def validate(self):
        cat = self.employee_category
        if not flt(self.monthly_salary) and self.employee and cat in ("Permanent", "Management"):
            self.monthly_salary = flt(frappe.db.get_value(
                "Salary Structure Assignment", {"employee": self.employee, "docstatus": 1}, "base",
                order_by="from_date desc"))
        amount, rule = utils.death_compensation(self.cause, cat, self.monthly_salary, self.daily_rate)
        if amount is not None:
            self.compensation_amount = amount
        self.compensation_rule = rule
        self.insurer_channel = utils.death_insurer_channel(self.cause, cat)
        if self.status == "Paid" and not self.date_paid:
            frappe.throw("Enter the date paid.")
