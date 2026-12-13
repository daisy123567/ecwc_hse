frappe.ui.form.on('Death Compensation', {
  // No rule for the category: the amount is entered by hand. Otherwise the server calculates it.
  refresh(frm) {
    const manual = (frm.doc.compensation_rule || '').startsWith('No rule');
    frm.set_df_property('compensation_amount', 'read_only', manual ? 0 : 1);
  }
});
