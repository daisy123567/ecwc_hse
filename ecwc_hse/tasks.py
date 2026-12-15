import frappe
from frappe.utils import getdate, nowdate

from ecwc_hse.ecwc_hse import utils


def daily():
    refresh_insurance_status()
    refresh_expired_documents()


def refresh_insurance_status():
    today = getdate(nowdate())
    for r in frappe.get_all("Insurance Register", fields=["name", "end_date", "status"]):
        new = utils.insurance_status(r.end_date, today)
        if new != r.status:
            frappe.db.set_value("Insurance Register", r.name, "status", new, update_modified=False)


def refresh_expired_documents():
    """Flag vehicles and drivers with expired insurance, inspection certificate, licence or medical clearance."""
    today = getdate(nowdate())

    if frappe.db.exists("DocType", "Vehicle") and frappe.db.has_column("Vehicle", "custom_has_expired_documents"):
        fields = ["name", "end_date", "custom_inspection_certificate_expiry"]
        for v in frappe.get_all("Vehicle", fields=fields):
            bad = utils.expired_labels(
                [("Insurance", v.end_date), ("Inspection certificate", v.custom_inspection_certificate_expiry)], today
            )
            frappe.db.set_value(
                "Vehicle", v.name,
                {"custom_has_expired_documents": 1 if bad else 0, "custom_expired_documents": ", ".join(bad)},
                update_modified=False,
            )

    if frappe.db.exists("DocType", "Driver") and frappe.db.has_column("Driver", "custom_has_expired_documents"):
        fields = ["name", "expiry_date", "custom_medical_clearance_expiry"]
        for d in frappe.get_all("Driver", fields=fields):
            bad = utils.expired_labels(
                [("Driver licence", d.expiry_date), ("Medical clearance", d.custom_medical_clearance_expiry)], today
            )
            frappe.db.set_value(
                "Driver", d.name,
                {"custom_has_expired_documents": 1 if bad else 0, "custom_expired_documents": ", ".join(bad)},
                update_modified=False,
            )
