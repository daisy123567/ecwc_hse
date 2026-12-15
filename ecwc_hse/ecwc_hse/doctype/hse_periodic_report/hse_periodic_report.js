frappe.ui.form.on('HSE Periodic Report', {
  refresh(frm) {
    if (frm.doc.docstatus === 0 && !frm.is_new()) {
      frm.add_custom_button(__('Generate Figures'), () => {
        frappe.call({method: 'ecwc_hse.ecwc_hse.doctype.hse_periodic_report.hse_periodic_report.generate_figures',
                     args: {report: frm.doc.name}, freeze: true}).then(() => frm.reload_doc());
      });
    }
  },
  period_type(frm) {
    if (!frm.doc.from_date) return;
    const months = {Monthly: 1, Quarterly: 3, 'Half-Year': 6, 'Nine-Month': 9, Annual: 12}[frm.doc.period_type];
    if (months) frm.set_value('to_date', frappe.datetime.add_days(frappe.datetime.add_months(frm.doc.from_date, months), -1));
  }
});
