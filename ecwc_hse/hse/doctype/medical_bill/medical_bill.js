function load_balance(frm) {
  if (!frm.doc.employee || !frm.doc.bill_date) return;
  const yr = frappe.datetime.str_to_obj(frm.doc.bill_date).getFullYear();
  frappe.db.get_value('Employee Medical Allotment', {employee: frm.doc.employee, year: yr}, 'remaining_balance').then(r => {
    if (r.message && r.message.remaining_balance !== undefined) {
      frm.set_value('allotment_balance_before', r.message.remaining_balance);
      frm.set_value('allotment_balance_after', r.message.remaining_balance - flt(frm.doc.bill_amount));
    }
  });
}
function preview(frm) {
  const a = flt(frm.doc.bill_amount);
  const e = flt(a * flt(frm.doc.employee_percent) / 100, 2);
  frm.set_value('employee_contribution', e);
  frm.set_value('company_contribution', flt(a - e, 2));
  frm.set_value('allotment_balance_after', flt(frm.doc.allotment_balance_before) - a);
}
frappe.ui.form.on('Medical Bill', {
  onload(frm) {
    if (frm.is_new()) {
      frappe.db.get_single_value('Medical Settings', 'employee_percent').then(v => frm.set_value('employee_percent', v || 10));
      frappe.db.get_single_value('Medical Settings', 'company_percent').then(v => frm.set_value('company_percent', v || 90));
    }
  },
  refresh(frm) {
    if (frm.doc.docstatus === 1 && frm.doc.compensation_required && frm.doc.compensation_status === 'Not Requested') {
      frm.add_custom_button(__('Compensation Request'), () => {
        frappe.new_doc('Compensation Request', {
          request_type: frm.doc.paid_by === 'Employee' ? 'Employee Reimbursement' : 'Company-Paid Bill',
          reference_type: 'Medical Bill', reference_name: frm.doc.name,
          employee: frm.doc.employee, amount_requested: frm.doc.bill_amount,
          addressed_to: frm.doc.compensation_channel
        });
      }, __('Create'));
    }
  },
  employee: load_balance,
  bill_date: load_balance,
  bill_amount: preview,
  provider(frm) {
    if (!frm.doc.provider) return;
    frappe.db.get_value('Medical Provider', frm.doc.provider, 'has_agreement').then(r => {
      if (r.message && !r.message.has_agreement) {
        frappe.show_alert({message: __('No agreement with this provider: attach supporting documents.'), indicator: 'orange'});
      }
    });
  }
});
