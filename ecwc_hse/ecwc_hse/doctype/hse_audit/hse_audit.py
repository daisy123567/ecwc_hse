import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

def audit_status(notified, rows):
    if rows and all(r.corrective_action_status == "Closed" for r in rows):
        return "Closed"
    if any(r.corrective_action for r in rows):
        return "Corrective Actions Open"
    return "Findings Notified" if notified else "Planned"


class HSEAudit(Document):
    def validate(self):
        self.status = audit_status(self.findings_notified, self.non_conformities)


def refresh_status(audit):
    doc = frappe.get_doc("HSE Audit", audit)
    frappe.db.set_value("HSE Audit", audit, "status", audit_status(doc.findings_notified, doc.non_conformities),
                        update_modified=False)


@frappe.whitelist()
def notify_working_units(audit):
    doc = frappe.get_doc("HSE Audit", audit)
    frappe.has_permission("HSE Audit", "write", doc=doc, throw=True)
    emails, lines = [], []
    for r in doc.non_conformities:
        if r.unit_email and r.unit_email not in emails:
            emails.append(r.unit_email)
        lines.append("<li>{0} {1}: {2}</li>".format(r.clause or "", r.responsible_unit or "", r.description))
    if not emails:
        frappe.throw("No unit e-mail on the non-conformity rows.")
    frappe.sendmail(recipients=emails, subject="HSE audit findings: " + doc.name,
                    message="<p>Findings of audit {0}:</p><ul>{1}</ul>".format(doc.name, "".join(lines)))
    frappe.db.set_value("HSE Audit", doc.name, {"findings_notified": 1, "notified_on": now_datetime()})
    refresh_status(doc.name)
    return "ok"
