const HSE_GROUPS = ['PPE', 'Safety Materials', 'Environmental Measurement Devices', 'Fire Extinguishers', 'Other HSE Materials'];
const CLINIC_GROUPS = ['Laboratory Supplies', 'Test Kits', 'Reagents', 'Laboratory Equipment', 'Medicines', 'Injections', 'Medical Consumables', 'First-Aid Kits'];
frappe.ui.form.on('HSE Material Request', {
  setup(frm) {
    frm.set_query('item_code', 'items', () => {
      const groups = frm.doc.request_group === 'Clinic Request' ? CLINIC_GROUPS : HSE_GROUPS.concat(CLINIC_GROUPS);
      return {filters: {item_group: ['in', groups]}};
    });
  }
});
