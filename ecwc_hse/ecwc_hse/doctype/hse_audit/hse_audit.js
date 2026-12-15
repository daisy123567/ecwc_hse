frappe.ui.form.on('HSE Audit', {
  refresh(frm) {
    if (frm.is_new()) return;
    frm.add_custom_button(__('Notify Working Units'), () => {
      frappe.call({method: 'ecwc_hse.ecwc_hse.doctype.hse_audit.hse_audit.notify_working_units',
                   args: {audit: frm.doc.name}, freeze: true}).then(() => frm.reload_doc());
    }, __('Actions'));
    frm.add_custom_button(__('Create Corrective Action'), () => {
      const rows = frm.fields_dict.non_conformities.grid.get_selected_children();
      if (rows.length !== 1) { frappe.msgprint(__('Select exactly one non-conformity row.')); return; }
      const r = rows[0];
      frappe.new_doc('Corrective Action', {source_type: 'HSE Audit', source_name: frm.doc.name,
        source_row: r.name, description: r.description, project: frm.doc.project, due_date: r.due_date});
    }, __('Actions'));
  }
});
