"""Approval workflows (only where the TO-BE confirms the cycle). Each row is (state, doc_status, role that can edit)."""

MED_STATES = [
    ("Draft", 0, "Medical Insurance Staff"),
    ("Pending Project HR", 0, "Project HR"),
    ("Pending Clinic Service Head", 0, "Clinic Service Head"),
    ("Pending MI Team Leader", 0, "Medical Insurance Team Leader"),
    ("Pending HSE Manager", 0, "HSE Manager"),
    ("Pending CFO", 0, "CFO"),
    ("Approved", 1, "CFO"),
    ("Rejected", 0, "Medical Insurance Staff"),
]
MED_TRANS = [
    ("Draft", "Send for Approval", "Pending Project HR", "Medical Insurance Staff", 'doc.case_type == "Project"'),
    ("Draft", "Send for Approval", "Pending Clinic Service Head", "Medical Insurance Staff", 'doc.case_type == "Head Office"'),
    ("Pending Project HR", "Approve", "Pending MI Team Leader", "Project HR", None),
    ("Pending Clinic Service Head", "Approve", "Pending MI Team Leader", "Clinic Service Head", None),
    ("Pending MI Team Leader", "Approve", "Pending HSE Manager", "Medical Insurance Team Leader", None),
    ("Pending HSE Manager", "Approve", "Pending CFO", "HSE Manager", None),
    ("Pending CFO", "Approve", "Approved", "CFO", None),
    ("Rejected", "Resubmit", "Draft", "Medical Insurance Staff", None),
]

WORKFLOWS = {
    "Medical Bill Approval": ("Medical Bill", MED_STATES, MED_TRANS),
    "Accident Payment Approval": ("Accident Notification", MED_STATES, MED_TRANS),
    "Corrective Action Approval": ("Corrective Action", [
        ("Draft", 0, "HSE Officer"),
        ("Pending HSE Manager", 0, "HSE Manager"),
        ("Pending Project Manager", 0, "Project Manager"),
        ("Pending Director", 0, "Director"),
        ("Approved", 0, "HSE Officer"),
        ("Issued", 0, "HSE Officer"),
        ("Rejected", 0, "HSE Officer"),
    ], [
        ("Draft", "Send for Approval", "Pending HSE Manager", "HSE Officer", 'doc.action_type == "Work Stoppage"'),
        ("Draft", "Issue", "Issued", "HSE Officer", 'doc.action_type != "Work Stoppage"'),
        ("Pending HSE Manager", "Approve", "Pending Project Manager", "HSE Manager", None),
        ("Pending Project Manager", "Approve", "Pending Director", "Project Manager", None),
        ("Pending Director", "Approve", "Approved", "Director", None),
        ("Approved", "Issue", "Issued", "HSE Officer", None),
        ("Rejected", "Resubmit", "Draft", "HSE Officer", None),
    ]),
    "Emergency Response Approval": ("Emergency Response", [
        ("Draft", 0, "HSE Officer"),
        ("Pending Project Manager", 0, "Project Manager"),
        ("Pending HSE Manager", 0, "HSE Manager"),
        ("Pending Director", 0, "Director"),
        ("Pending CEO", 0, "CEO"),
        ("Approved", 1, "CEO"),
        ("Rejected", 0, "HSE Officer"),
    ], [
        ("Draft", "Send for Approval", "Pending Project Manager", "HSE Officer", None),
        ("Pending Project Manager", "Approve", "Pending HSE Manager", "Project Manager", None),
        ("Pending HSE Manager", "Approve", "Pending Director", "HSE Manager", None),
        ("Pending Director", "Approve", "Pending CEO", "Director", None),
        ("Pending CEO", "Approve", "Approved", "CEO", None),
        ("Rejected", "Resubmit", "Draft", "HSE Officer", None),
    ]),
    "Vehicle Safety Request Approval": ("Vehicle Safety Request", [
        ("Draft", 0, "Fleet Logistics"),
        ("Pending Safety Officer", 0, "Safety Officer"),
        ("Approved", 1, "Safety Officer"),
        ("Rejected", 0, "Fleet Logistics"),
    ], [
        ("Draft", "Send for Approval", "Pending Safety Officer", "Fleet Logistics", None),
        ("Pending Safety Officer", "Approve", "Approved", "Safety Officer", None),
        ("Rejected", "Resubmit", "Draft", "Fleet Logistics", None),
    ]),
    "Periodic Report Submission": ("HSE Periodic Report", [
        ("Draft", 0, "HSE Officer"),
        ("Draft", 0, "Clinic Service Head"),
        ("Draft", 0, "Medical Insurance Staff"),
        ("Pending HSE Manager", 0, "HSE Manager"),
        ("Received", 1, "HSE Manager"),
    ], [
        ("Draft", "Submit to HSE Manager", "Pending HSE Manager", "HSE Officer", None),
        ("Draft", "Submit to HSE Manager", "Pending HSE Manager", "Clinic Service Head", None),
        ("Draft", "Submit to HSE Manager", "Pending HSE Manager", "Medical Insurance Staff", None),
        ("Pending HSE Manager", "Receive", "Received", "HSE Manager", None),
        ("Pending HSE Manager", "Return", "Draft", "HSE Manager", None),
    ]),
    "HSE Material Request Approval": ("HSE Material Request", [
        ("Draft", 0, "HSE Officer"),
        ("Draft", 0, "Clinic Service Head"),
        ("Draft", 0, "Director"),
        ("Pending HSE Manager", 0, "HSE Manager"),
        ("Pending Store", 0, "Store Keeper"),
        ("Approved", 1, "HSE Manager"),
        ("Rejected", 0, "HSE Officer"),
        ("Rejected", 0, "Clinic Service Head"),
        ("Rejected", 0, "Director"),
    ], [
        ("Draft", "Send for Approval", "Pending HSE Manager", "HSE Officer", 'doc.request_group == "HSE Project Request"'),
        ("Draft", "Send for Approval", "Pending HSE Manager", "Clinic Service Head", 'doc.request_group == "Clinic Request"'),
        ("Draft", "Send for Approval", "Pending Store", "Director", 'doc.request_group == "Directorate Request"'),
        ("Pending HSE Manager", "Approve", "Approved", "HSE Manager", None),
        ("Pending Store", "Approve", "Approved", "Store Keeper", None),
        ("Rejected", "Resubmit", "Draft", "HSE Officer", None),
        ("Rejected", "Resubmit", "Draft", "Clinic Service Head", None),
        ("Rejected", "Resubmit", "Draft", "Director", None),
    ]),
}

# "Reject" from every Pending state, by the role of that state.
for _name, (_dt, _states, _trans) in WORKFLOWS.items():
    if not any(x[0] == "Rejected" for x in _states):
        continue  # e.g. Periodic Report uses Return instead
    for _s, _ds, _role in _states:
        if _s.startswith("Pending") and not any(t[0] == _s and t[1] == "Reject" for t in _trans):
            _trans.append((_s, "Reject", "Rejected", _role, None))
