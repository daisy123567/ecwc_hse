frappe.ui.form.on('Incident Report', {
  refresh(frm) {
    if (frm.is_new()) return;
    frm.add_custom_button(__('Incident Investigation'), () =>
      frappe.new_doc('Incident Investigation', {incident: frm.doc.name}), __('Create'));
    frm.add_custom_button(__('Witness Report'), () =>
      frappe.new_doc('Witness Report', {incident: frm.doc.name}), __('Create'));
    frm.add_custom_button(__('Corrective Action'), () =>
      frappe.new_doc('Corrective Action', {source_type: 'Incident Report', source_name: frm.doc.name,
        project: frm.doc.project}), __('Create'));
    if (frm.doc.incident_type === 'Accident' && !frm.doc.accident_notification) {
      const emp = (frm.doc.persons_involved || [])[0];
      frm.add_custom_button(__('Accident Notification'), () =>
        frappe.new_doc('Accident Notification', {incident_report: frm.doc.name, project: frm.doc.project,
          accident_date: frm.doc.incident_date, location: frm.doc.location,
          description: frm.doc.description, employee: emp ? emp.employee : null}), __('Create'));
    }
  }
});
