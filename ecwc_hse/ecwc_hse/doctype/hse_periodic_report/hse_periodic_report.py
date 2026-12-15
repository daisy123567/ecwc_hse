import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

class HSEPeriodicReport(Document):
    def validate(self):
        if getdate(self.to_date) < getdate(self.from_date):
            frappe.throw("To Date cannot be before From Date.")
        if not self.prepared_by:
            self.prepared_by = frappe.session.user


def _count(dt, filters):
    return frappe.db.count(dt, filters) if frappe.db.exists("DocType", dt) else 0


@frappe.whitelist()
def generate_figures(report):
    rep = frappe.get_doc("HSE Periodic Report", report)
    frappe.has_permission("HSE Periodic Report", "write", doc=rep, throw=True)
    f, t = str(rep.from_date), str(rep.to_date)
    d = ["between", [f, t]]
    dtm = ["between", [f + " 00:00:00", t + " 23:59:59"]]

    def proj(filters):
        if rep.project:
            filters["project"] = rep.project
        return filters

    parts = frappe.get_all("HSE Training", filters=proj({"training_date": d}), fields=["total_participants"])
    bills = frappe.get_all("Medical Bill", filters={"bill_date": d, "docstatus": 1}, fields=["bill_amount"])
    vals = {
        "incidents_total": _count("Incident Report", proj({"incident_date": d})),
        "near_misses": _count("Incident Report", proj({"incident_date": d, "incident_type": "Near Miss"})),
        "accidents": _count("Incident Report", proj({"incident_date": d, "incident_type": "Accident"})),
        "dangerous_occurrences": _count("Incident Report", proj({"incident_date": d, "incident_type": "Dangerous Occurrence"})),
        "inspections_done": _count("HSE Inspection", proj({"inspection_date": d})),
        "training_sessions": _count("HSE Training", proj({"training_date": d})),
        "training_participants": sum(cint(p.total_participants) for p in parts),
        "permits_issued": _count("Permit To work Registry", {"valid_from": dtm}),
        "corrective_actions": _count("Corrective Action", proj({"creation": dtm})),
        "medical_bills_count": len(bills),
        "medical_bills_amount": sum(flt(b.bill_amount) for b in bills),
        "clinic_visits": _count("Clinic Visit", {"visit_date": d}),
    }
    frappe.db.set_value("HSE Periodic Report", rep.name, vals)
    return vals
