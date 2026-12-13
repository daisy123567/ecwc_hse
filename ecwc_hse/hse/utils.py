"""Pure business rules (no Frappe imports) so they can be unit tested."""
from datetime import date, datetime, timedelta


def _f(x):
    return float(x or 0)


def _d(x):
    if isinstance(x, datetime):
        return x.date()
    if isinstance(x, date):
        return x
    if isinstance(x, str) and x:
        return datetime.strptime(x[:10], "%Y-%m-%d").date()
    return None


def split_contribution(amount, employee_pct):
    """Employee share is rounded; company share is the remainder so the two always add up to the bill."""
    amount = _f(amount)
    emp = round(amount * _f(employee_pct) / 100, 2)
    return emp, round(amount - emp, 2)


def insurer_request_amount(category, company_paid_full):
    if not company_paid_full:
        return 0
    return {"Permanent": 10000, "Management": 3000}.get(category, 0)


def accident_compensation(category, monthly_salary, daily_rate, board_percent):
    """Process 4.14. Returns (amount, formula)."""
    pct = _f(board_percent) / 100
    if category in ("Permanent", "Contract"):
        return _f(monthly_salary) * 12 * 5 * pct, "monthly salary x 12 x 5 x % of accident"
    if category == "Management":
        return (
            _f(monthly_salary) * 12 * 3 * pct,
            "monthly salary x 12 x 3 x % of accident (agreement with the insurer)",
        )
    if category in ("Daily Labourer", "Skilled Worker"):
        return _f(daily_rate) * 26 * 12 * 5 * pct, "daily rate x 26 x 12 x 5 x % decided by the board"
    return 0, ""


def accident_payer(category, treated_as_permanent):
    return "ECWC" if (category == "Contract" and treated_as_permanent) else "EIC"


def death_compensation(cause, category, monthly_salary, daily_rate):
    """Process 4.15. Returns (amount, rule) or (None, message) when no rule is defined."""
    m, dr = _f(monthly_salary), _f(daily_rate)
    if cause == "Natural":
        if category == "Permanent":
            return 50000, "Natural death, permanent employee: ETB 50,000"
        if category == "Management":
            return m * 12 * 3, "Natural death, management employee: 3 years of monthly salary"
    else:
        if category == "Permanent":
            return m * 12 * 5, "Work-related accidental death, permanent employee: 5 years of monthly salary"
        if category == "Management":
            return m * 12 * 6, "Work-related accidental death, management employee: 6 years of monthly salary"
        if category in ("Daily Labourer", "Skilled Worker"):
            return dr * 26 * 12 * 5, "Work-related accidental death, daily labourer or skilled worker: daily rate x 26 x 12 x 5"
    return None, "No rule defined for this case. Enter the amount manually."


def death_insurer_channel(cause, category):
    return "ECWC" if (cause == "Work-Related Accident" and category == "Contract") else "EIC"


def insurance_status(end_date, today, window=30):
    end, today = _d(end_date), _d(today)
    if not end:
        return "Active"
    if end < today:
        return "Expired"
    if (end - today).days <= window:
        return "Expiring Soon"
    return "Active"


def expired_labels(pairs, today):
    today = _d(today)
    return [label for label, dt in pairs if _d(dt) and _d(dt) < today]


def week_end(week_start):
    return _d(week_start) + timedelta(days=6)


def okr_progress(achieved, target):
    return min(100, round(_f(achieved) / _f(target) * 100, 1)) if _f(target) else 0


def emission_within_limit(measured, limit):
    return 1 if _f(limit) and _f(measured) <= _f(limit) else 0
