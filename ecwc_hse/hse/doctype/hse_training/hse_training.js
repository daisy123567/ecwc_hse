const HSE_TYPES = ['Induction Training','Job-Specific HSE Training','Toolbox Talk','Daily Activity Briefing','HSE Demonstration','HSE Meeting','HSE Campaign','HSE Site Tour','First Aid Training'];
const CLINIC_TYPES = ['First Aid Training','Clinical Training','Refresher Training','Staff Orientation'];
frappe.ui.form.on('HSE Training', {
  refresh(frm) { frm.trigger('training_category'); },
  training_category(frm) {
    const list = frm.doc.training_category === 'Clinic' ? CLINIC_TYPES : HSE_TYPES;
    frm.set_df_property('training_type', 'options', [''].concat(list).join('\n'));
    if (frm.doc.training_type && !list.includes(frm.doc.training_type)) frm.set_value('training_type', '');
  }
});
