import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

class MedicalBill(Document):
    def validate(self):
        self.set_contributions()
        self.check_service_and_provider()
        self.set_compensation()
        self.set_allotment()

    def set_contributions(self):
        emp = frappe.db.get_single_value("Medical Settings", "employee_percent")
        co = frappe.db.get_single_value("Medical Settings", "company_percent")
        if emp is None and co is None:
            emp, co = 10, 90  # TO-BE default until Medical Settings is saved
        self.employee_percent, self.company_percent = flt(emp), flt(co)
        self.employee_contribution, self.company_contribution = utils.split_contribution(
            self.bill_amount, self.employee_percent
        )

    def check_service_and_provider(self):
        if self.service_type and not frappe.db.get_value("Medical Service Type", self.service_type, "covered"):
            frappe.throw("Service type {0} is not covered.".format(self.service_type))
        if self.provider and not frappe.db.get_value("Medical Provider", self.provider, "has_agreement"):
            if not self.get("attachments"):
                frappe.throw("Attach supporting documents: this provider has no agreement with the company.")

    def set_compensation(self):
        if self.employee_category == "Daily Labourer":
            self.compensation_required = 1
            self.compensation_channel = "EIC"
        elif self.compensation_required:
            self.compensation_channel = "Insurance Team"
        else:
            self.compensation_channel = None
        if self.compensation_status in (None, "", "Not Required", "Not Requested"):
            self.compensation_status = "Not Requested" if self.compensation_required else "Not Required"

    def set_allotment(self):
        if not (self.employee and self.bill_date):
            return
        year = getdate(self.bill_date).year
        al = frappe.db.get_value("Employee Medical Allotment", {"employee": self.employee, "year": year},
                                 ["name", "remaining_balance"], as_dict=True)
        if not al:
            frappe.throw("No Employee Medical Allotment for {0} in {1}.".format(self.employee, year))
        self.allotment = al.name
        if self.docstatus == 0:
            # A bill above the remaining balance is shown (balance can go negative) and not blocked:
            # the TO-BE has no rule for it yet. Add a frappe.throw here once the department decides.
            self.allotment_balance_before = flt(al.remaining_balance)
            self.allotment_balance_after = flt(al.remaining_balance) - flt(self.bill_amount)

    def before_submit(self):
        cfg = frappe.get_cached_doc("Medical Settings")
        for f in ("company", "cost_center", "expense_account", "employee_receivable_account",
                  "payable_account", "payroll_component"):
            if not cfg.get(f):
                frappe.throw("Fill {0} in Medical Settings first.".format(f))
        if not frappe.db.get_value("Medical Provider", self.provider, "supplier"):
            frappe.throw("Link a Supplier on Medical Provider {0}.".format(self.provider))

    def on_submit(self):
        cfg = frappe.get_cached_doc("Medical Settings")
        supplier = frappe.db.get_value("Medical Provider", self.provider, "supplier")
        cc = cfg.cost_center
        je = frappe.get_doc({
            "doctype": "Journal Entry", "voucher_type": "Journal Entry", "company": cfg.company,
            "posting_date": self.bill_date, "user_remark": "Medical Bill " + self.name,
            "accounts": [
                {"account": cfg.expense_account, "debit_in_account_currency": self.company_contribution, "cost_center": cc},
                {"account": cfg.employee_receivable_account, "debit_in_account_currency": self.employee_contribution,
                 "party_type": "Employee", "party": self.employee, "cost_center": cc},
                {"account": cfg.payable_account, "credit_in_account_currency": self.bill_amount,
                 "party_type": "Supplier", "party": supplier, "cost_center": cc},
            ]})
        je.insert(ignore_permissions=True)
        je.submit()
        values = {"journal_entry": je.name, "finance_status": "Journal Posted"}

        if frappe.db.exists("DocType", "Additional Salary"):
            pay_date = frappe.utils.get_first_day(frappe.utils.add_months(nowdate(), 1))
            asal = frappe.get_doc({
                "doctype": "Additional Salary", "employee": self.employee, "company": cfg.company,
                "salary_component": cfg.payroll_component, "amount": self.employee_contribution,
                "payroll_date": pay_date, "ref_doctype": "Medical Bill", "ref_docname": self.name})
            asal.insert(ignore_permissions=True)
            asal.submit()
            values["additional_salary"] = asal.name
        else:
            frappe.msgprint("HRMS is not installed: the employee contribution was not sent to payroll.")

        self.db_set(values)
        recompute_allotment(self.allotment, exclude=None)

    def on_cancel(self):
        for dt, name in (("Additional Salary", self.additional_salary), ("Journal Entry", self.journal_entry)):
            if name and frappe.db.get_value(dt, name, "docstatus") == 1:
                frappe.get_doc(dt, name).cancel()
        recompute_allotment(self.allotment, exclude=self.name)


def recompute_allotment(allotment, exclude=None):
    if not allotment:
        return
    total = flt(frappe.db.sql(
        "select sum(bill_amount) from `tabMedical Bill` where allotment=%s and docstatus=1 and name != %s",
        (allotment, exclude or ""))[0][0])
    al = frappe.db.get_value("Employee Medical Allotment", allotment, ["annual_limit", "total_charges"], as_dict=True)
    frappe.db.set_value("Employee Medical Allotment", allotment, {
        "bills_deducted": total,
        "remaining_balance": flt(al.annual_limit) - flt(al.total_charges) - total})
