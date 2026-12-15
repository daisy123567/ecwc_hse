import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

def _balance(item, warehouse):
    return flt(frappe.db.get_value("Bin", {"item_code": item, "warehouse": warehouse}, "actual_qty"))


class HSEMaterialRequest(Document):
    def validate(self):
        if not self.items:
            frappe.throw("Add at least one item.")
        for r in self.items:
            r.balance_at_request = _balance(r.item_code, self.warehouse)

    def on_submit(self):
        """Final approval: issue what is in stock, purchase the shortfall (standard Material Requests)."""
        issue, buy = [], []
        for r in self.items:
            su = frappe.db.get_value("Item", r.item_code, "stock_uom")
            bal = _balance(r.item_code, self.warehouse)
            take = min(bal, flt(r.qty)) if bal > 0 else 0
            short = flt(r.qty) - take
            base = {"item_code": r.item_code, "uom": su, "stock_uom": su, "conversion_factor": 1,
                    "warehouse": self.warehouse, "schedule_date": self.required_by}
            if take > 0:
                issue.append(dict(base, qty=take))
            if short > 0:
                buy.append(dict(base, qty=short))
        res = {}
        for kind, rows, field in (("Material Issue", issue, "issue_material_request"),
                                  ("Purchase", buy, "purchase_material_request")):
            if rows:
                mr = frappe.get_doc({"doctype": "Material Request", "material_request_type": kind,
                                     "company": self.company, "schedule_date": self.required_by,
                                     "custom_hse_request": self.name, "items": rows})
                mr.insert(ignore_permissions=True)
                mr.submit()
                res[field] = mr.name
        if res:
            self.db_set(res)
