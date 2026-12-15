# ECWC HSE (Frappe / ERPNext app)

HSE module for the ECWC ERP: incidents, corrective actions and work stoppage, audits, emergency response,
medical bills and compensation, death compensation, insurance register and renewals, vehicle and driver safety,
HSE plans and periodic reports, HSE and clinic material requests and distribution.

Built from *HSE TO-BE Process Document v1.1* and the *ERPNext Build Specification*. Server scripts from the
spec are real Python controllers here, so **Server Scripts do not need to be enabled**.

## Install

```bash
bench get-app https://github.com/<your-org>/ecwc_hse.git
bench --site <site> install-app ecwc_hse
bench --site <site> migrate
bench --site <site> clear-cache && bench restart
```

Requires ERPNext and HRMS (Medical Bill uses Additional Salary and Salary Component). Install this app **after** the
doctypes you already built (Permit To work Registry, Clinic Visit, Employee Medical Allotment) exist on the site.
On a test copy that lacks them, install `ecwc_hse_base` first (see INSTALL_TEST.md).

Re-run the set-up at any time (safe to repeat, it only creates what is missing):

```bash
bench --site <site> execute ecwc_hse.setup.install.setup_all
```

## Installing on a site that already has an HSE module

This app's module is named **HSE**. If the site already has a custom HSE module (with your own doctypes in it):

```bash
bench --site <site> backup --with-files
bench --site <site> install-app ecwc_hse --force
```

`--force` lets the installer accept the existing module name; `before_install` then points the module at this app.
Existing doctypes in the module are left alone. **Never uninstall `ecwc_hse` from a site whose HSE module holds
other work**: uninstalling removes the doctypes of the app's modules. Restore from backup instead.

## What install does

- Creates the 16 roles (skips existing).
- Adds custom fields to Employee (`custom_employee_category`), Employee Medical Allotment (`bills_deducted`),
  Vehicle, Driver and Material Request. A doctype missing on the site is skipped and printed in the log.
- Seeds Medical Service Types and the HSE Items / Clinic Items item groups.
- Creates 7 approval workflows: Medical Bill, Accident Payment, Corrective Action (work stoppage),
  Emergency Response, Vehicle Safety Request, Periodic Report, HSE Material Request.
- Daily scheduler: insurance status (Active / Expiring Soon / Expired) and expired vehicle / driver documents.
- 4 standard query reports (weekly inspection, first aid treatments, HSE stock balance, directorate requests).

## First-run checklist

1. **Medical Settings**: company, cost centre, expense / receivable / payable accounts, payroll component.
   A Medical Bill cannot be approved by the CFO until these are filled.
2. **Medical Provider**: link a Supplier on every provider.
3. Set **Employee Category** on employees. Assign users to the roles.
4. Create warehouses *HSE Store* and *Clinic Store*, and items (gloves, vests, helmets) in the PPE group.
5. Add Number Cards on the HSE workspace (Bin actual qty per key item; open HSE Material Requests).

## Assumed field names on your existing doctypes

`Employee Medical Allotment`: employee, year, annual_limit, total_charges, remaining_balance.
`Clinic Visit`: visit_date, employee. `Permit To work Registry`: valid_from.
`Vehicle.end_date` (insurance end), `Driver.expiry_date` (licence expiry).
If yours differ, change them in `hse/doctype/medical_bill/medical_bill.py`, `hse/doctype/hse_periodic_report/hse_periodic_report.py` and `tasks.py`.

## Changes from the build specification

- Contribution split: the company share is the bill minus the rounded employee share, so the journal entry always balances.
- Accident Notification now writes itself back onto the Incident Report.
- Rejected material requests can be resubmitted by the Clinic Service Head and Director, not only the HSE Officer.
- Corrective Action: Work Stoppage goes Approved -> Issued (HSE Officer), same final state as other actions.
- Audit status is refreshed after notifying units and when a corrective action changes.
- Board % defaults to 100 so compensation is not 0 when left blank.
- HSE Training validates the type against its category (HSE / Clinic).

## Still open (needs a department decision)

Bill above the remaining allotment (shown, not blocked); salary source for compensation; payroll pick-up method;
budget and CFO step in 4.17; HIRA risk matrix and safe man-hour formula; compensation rules for other categories;
vehicle request types; credit-purchase approval chain; roles and workflows for 4.1-4.4, 4.6, 4.8, 4.10.

## Tests

`python -m unittest ecwc_hse.tests.test_utils` checks the contribution split, the insurer amounts, the accident
and death compensation rules, insurance status and expiry flags (no Frappe needed).
