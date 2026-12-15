import frappe
from frappe.custom.doctype.custom_field.custom_field import create_custom_fields

from ecwc_hse.setup.workflows import WORKFLOWS

ROLES = [
    "HSE Officer", "HSE Engineer", "HSE Manager", "Project Manager", "Director", "CEO", "Foreman/Site Engineer",
    "Medical Insurance Staff", "Medical Insurance Team Leader", "Clinic Service Head", "Project HR", "CFO",
    "Fleet Logistics", "Safety Officer", "Procurement Manager", "Store Keeper",
]
CATEGORIES = "Permanent\nManagement\nContract\nDaily Labourer\nSkilled Worker"

CUSTOM_FIELDS = {
    "Employee": [
        dict(fieldname="custom_employee_category", label="Employee Category", fieldtype="Select",
             options=CATEGORIES, insert_after="employee_name", in_standard_filter=1),
    ],
    "Employee Medical Allotment": [
        dict(fieldname="bills_deducted", label="Medical Bills Deducted", fieldtype="Currency", read_only=1),
    ],
    "Vehicle": [
        dict(fieldname="custom_inspection_certificate_expiry", label="Inspection Certificate Expiry", fieldtype="Date"),
        dict(fieldname="custom_has_expired_documents", label="Has Expired Documents", fieldtype="Check", read_only=1, in_standard_filter=1),
        dict(fieldname="custom_expired_documents", label="Expired Documents", fieldtype="Small Text", read_only=1),
    ],
    "Driver": [
        dict(fieldname="custom_induction_date", label="Induction Date", fieldtype="Date"),
        dict(fieldname="custom_medical_clearance_date", label="Medical Clearance Date", fieldtype="Date"),
        dict(fieldname="custom_medical_clearance_expiry", label="Medical Clearance Expiry", fieldtype="Date"),
        dict(fieldname="custom_has_expired_documents", label="Has Expired Documents", fieldtype="Check", read_only=1, in_standard_filter=1),
        dict(fieldname="custom_expired_documents", label="Expired Documents", fieldtype="Small Text", read_only=1),
        dict(fieldname="custom_training", label="Safety Training", fieldtype="Table", options="Driver Training Record"),
    ],
    "Material Request": [
        dict(fieldname="custom_hse_request", label="HSE Material Request", fieldtype="Link",
             options="HSE Material Request", read_only=1),
    ],
}

SERVICE_TYPES = ["Hospital Treatment", "Eye Glass", "Dental Treatment", "Medicine"]
ITEM_GROUPS = {
    "HSE Items": ["PPE", "Safety Materials", "Environmental Measurement Devices", "Fire Extinguishers", "Other HSE Materials"],
    "Clinic Items": ["Laboratory Supplies", "Test Kits", "Reagents", "Laboratory Equipment", "Medicines",
                     "Injections", "Medical Consumables", "First-Aid Kits"],
}


def before_install():
    """The site may already have a custom Module Def "HSE" (your own doctypes live in it).
    Hand its code ownership to this app so the app's doctypes and reports load from here.
    Existing custom doctypes in the module are not touched."""
    if frappe.db.exists("Module Def", "HSE"):
        frappe.db.set_value("Module Def", "HSE", "app_name", "ecwc_hse")
        frappe.db.commit()


def after_install():
    setup_all()


def setup_all():
    """Idempotent. Re-run any time with: bench --site <site> execute ecwc_hse.setup.install.setup_all"""
    create_roles()
    add_custom_fields()
    seed_masters()
    create_item_groups()
    create_workflows()
    frappe.db.commit()


def create_roles():
    for r in ROLES:
        if not frappe.db.exists("Role", r):
            frappe.get_doc({"doctype": "Role", "role_name": r, "desk_access": 1}).insert(ignore_permissions=True)


def add_custom_fields():
    # Only for doctypes that exist on this site (Vehicle/Driver/Additional Salary depend on installed apps).
    cf = {dt: f for dt, f in CUSTOM_FIELDS.items() if frappe.db.exists("DocType", dt)}
    skipped = [dt for dt in CUSTOM_FIELDS if dt not in cf]
    if skipped:
        print("ecwc_hse: custom fields skipped (doctype not found): " + ", ".join(skipped))
    create_custom_fields(cf, update=True)


def seed_masters():
    for s in SERVICE_TYPES:
        if not frappe.db.exists("Medical Service Type", s):
            frappe.get_doc({"doctype": "Medical Service Type", "service_name": s, "covered": 1}).insert(ignore_permissions=True)


def create_item_groups():
    if not frappe.db.exists("DocType", "Item Group"):
        return
    root = frappe.db.get_value("Item Group", {"is_group": 1, "parent_item_group": ""}, "name") or "All Item Groups"
    for parent, kids in ITEM_GROUPS.items():
        if not frappe.db.exists("Item Group", parent):
            frappe.get_doc({"doctype": "Item Group", "item_group_name": parent, "parent_item_group": root,
                            "is_group": 1}).insert(ignore_permissions=True)
        for k in kids:
            if not frappe.db.exists("Item Group", k):
                frappe.get_doc({"doctype": "Item Group", "item_group_name": k, "parent_item_group": parent,
                                "is_group": 0}).insert(ignore_permissions=True)


def create_workflows():
    for name, (doctype, states, transitions) in WORKFLOWS.items():
        if frappe.db.exists("Workflow", name):
            continue
        for s in {x[0] for x in states}:
            if not frappe.db.exists("Workflow State", s):
                frappe.get_doc({"doctype": "Workflow State", "workflow_state_name": s}).insert(ignore_permissions=True)
        for a in {x[1] for x in transitions}:
            if not frappe.db.exists("Workflow Action Master", a):
                frappe.get_doc({"doctype": "Workflow Action Master", "workflow_action_name": a}).insert(ignore_permissions=True)
        frappe.get_doc({
            "doctype": "Workflow", "workflow_name": name, "document_type": doctype, "is_active": 1,
            "workflow_state_field": "workflow_state", "send_email_alert": 0,
            "states": [{"state": s, "doc_status": str(ds), "allow_edit": role} for s, ds, role in states],
            "transitions": [{"state": s, "action": a, "next_state": n, "allowed": role,
                             "allow_self_approval": 1, "condition": cond or ""}
                            for s, a, n, role, cond in transitions],
        }).insert(ignore_permissions=True)
