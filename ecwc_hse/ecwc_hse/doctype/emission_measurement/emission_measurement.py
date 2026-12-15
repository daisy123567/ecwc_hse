import frappe
from frappe.model.document import Document
from frappe.utils import flt, cint, getdate, nowdate, now_datetime, add_days
from ecwc_hse.ecwc_hse import utils

class EmissionMeasurement(Document):
    def validate(self):
        self.within_limit = utils.emission_within_limit(self.measured_value, self.permissible_limit)
