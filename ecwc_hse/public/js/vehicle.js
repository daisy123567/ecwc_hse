frappe.ui.form.on('Vehicle', {
  refresh(frm) {
    if (frm.doc.custom_has_expired_documents) {
      frm.dashboard.set_headline_alert(__('Expired: {0}', [frm.doc.custom_expired_documents]), 'red');
    }
  }
});
