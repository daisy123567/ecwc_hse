frappe.ui.form.on('Accident Notification', {
  refresh(frm) {
    if (frm.doc.docstatus === 1 && frm.doc.compensation_status === 'Not Requested') {
      frm.add_custom_button(__('Compensation Request'), () => {
        const personal = frm.doc.employee_paid_personally && !frm.doc.company_paid_full;
        frappe.new_doc('Compensation Request', {
          request_type: personal ? 'Employee Reimbursement' : 'Accident Insurer Request',
          reference_type: 'Accident Notification', reference_name: frm.doc.name,
          employee: frm.doc.employee, addressed_to: 'EIC',
          amount_requested: personal ? frm.doc.total_employee_paid : frm.doc.insurer_request_amount
        });
      }, __('Create'));
    }
  }
});
