import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

class MaterialDistribution(Document):
    def validate(self):
        for r in self.items:
            bal = flt(frappe.db.get_value("Bin", {"item_code": r.item_code, "warehouse": self.warehouse}, "actual_qty"))
            if flt(r.qty) > bal:
                frappe.throw("Row {0}: only {1} of {2} in stock.".format(r.idx, bal, r.item_code))
            r.balance_after = bal - flt(r.qty)

    def on_submit(self):
        rows = []
        for r in self.items:
            su = frappe.db.get_value("Item", r.item_code, "stock_uom")
            rows.append({"item_code": r.item_code, "qty": r.qty, "uom": su, "stock_uom": su,
                         "conversion_factor": 1, "s_warehouse": self.warehouse})
        se = frappe.get_doc({"doctype": "Stock Entry", "stock_entry_type": "Material Issue",
                             "purpose": "Material Issue", "company": self.company,
                             "posting_date": self.distribution_date, "items": rows,
                             "remarks": "Distribution " + self.name})
        se.insert(ignore_permissions=True)
        se.submit()
        self.db_set("stock_entry", se.name)

    def on_cancel(self):
        if self.stock_entry and frappe.db.get_value("Stock Entry", self.stock_entry, "docstatus") == 1:
            frappe.get_doc("Stock Entry", self.stock_entry).cancel()
