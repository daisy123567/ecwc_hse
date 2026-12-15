import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

class AccidentNotification(Document):
    def validate(self):
        co = em = 0
        for r in self.medical_bills:
            if r.paid_by == "Employee":
                em += flt(r.amount)
            else:
                co += flt(r.amount)
        self.total_company_paid, self.total_employee_paid = co, em

        cat = self.employee_category
        self.insurer_request_amount = utils.insurer_request_amount(cat, self.company_paid_full)

        if not flt(self.monthly_salary) and self.employee and cat in ("Permanent", "Contract", "Management"):
            self.monthly_salary = flt(frappe.db.get_value(
                "Salary Structure Assignment", {"employee": self.employee, "docstatus": 1}, "base",
                order_by="from_date desc"))

        self.compensation_amount, self.compensation_formula = utils.accident_compensation(
            cat, self.monthly_salary, self.daily_rate, self.board_percent)
        self.compensation_payer = utils.accident_payer(cat, self.treated_as_permanent)

        if self.compensation_status in (None, "", "Not Required", "Not Requested"):
            needs = self.company_paid_full or self.employee_paid_personally
            self.compensation_status = "Not Requested" if needs else "Not Required"

        if self.is_amputation and not any(a.attachment_type for a in self.attachments):
            frappe.msgprint("Amputation case: attach the government hospital board summary, the hospital letters "
                            "and the compensation letter to the health insurance company.")

    def after_insert(self):
        if self.incident_report:
            frappe.db.set_value("Incident Report", self.incident_report, "accident_notification", self.name)
