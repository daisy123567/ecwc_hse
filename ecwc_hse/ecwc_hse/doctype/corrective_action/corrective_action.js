frappe.ui.form.on('Corrective Action', {
  refresh(frm) { frm.toggle_reqd('stoppage_reason', frm.doc.action_type === 'Work Stoppage'); },
  action_type(frm) { frm.toggle_reqd('stoppage_reason', frm.doc.action_type === 'Work Stoppage'); }
});
