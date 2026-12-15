app_name = "ecwc_hse"
app_title = "ECWC HSE"
app_publisher = "ERP Solution Ethiopia PLC"
app_description = "ECWC HSE module: incidents, medical insurance, compensation, audits, vehicle safety, HSE and clinic materials"
app_email = "info@erpsolutionethiopia.com"
app_license = "mit"
required_apps = ["erpnext", "hrms"]

before_install = "ecwc_hse.setup.install.before_install"
after_install = "ecwc_hse.setup.install.after_install"

doctype_js = {
    "Vehicle": "public/js/vehicle.js",
    "Driver": "public/js/driver.js",
}

scheduler_events = {
    "daily": ["ecwc_hse.tasks.daily"],
}
