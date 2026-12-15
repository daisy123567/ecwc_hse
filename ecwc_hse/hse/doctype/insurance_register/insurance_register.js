frappe.ui.form.on('Insurance Register', {
  refresh(frm) {
    if (!frm.is_new()) {
      frm.add_custom_button(__('Renewal Request'), () => frappe.new_doc('Renewal Request', {insurance_register: frm.doc.name}), __('Create'));
    }
  }
});
