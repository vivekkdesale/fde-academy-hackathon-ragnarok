"""Payable amount under the policy wording. Pure functions, no I/O."""
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

V3_FROM, V4_FROM, V5_FROM = date(2025, 4, 1), date(2026, 10, 1), date(2026, 12, 15)
TOTAL_LOSS_SHARE = Decimal("0.75")


class Unsupported(Exception):
    """A case this calculator does not handle yet; no amount may be given."""


def wording_version(start):
    """By policy start date (clause A2)."""
    if start >= V5_FROM:
        raise Unsupported("policies starting on or after 15 December 2026 fall under wording v5, "
                          "which is not supported yet")
    if start < V3_FROM:
        raise Unsupported("the policy started before 1 April 2025, and that older wording is not held")
    return "v4" if start >= V4_FROM else "v3"


def age_months(registered, loss):
    """Completed months from first registration to the date of loss (definition B5)."""
    months = (loss.year - registered.year) * 12 + loss.month - registered.month - (loss.day < registered.day)
    if months < 0:
        raise Unsupported("the date of loss is before the vehicle's first registration")
    return months


class MissingRate(Exception):
    """A required material or band has no rate."""


def _selected_band(bands, value):
    """First (upper limit, result) whose limit is None or not below value."""
    for upto, result in bands:
        if upto is None or value <= upto:
            return upto, result
    raise MissingRate("the rate tables do not cover this case")


def band(bands, value):
    return _selected_band(bands, value)[1]


def is_consumable(item):
    return "consumable" in (item["material"], item["category"])


def depreciation_rate(material, age, rates):
    if material == "metal":
        return band(rates["metal"], age)
    if material not in rates["depreciation"]:
        raise MissingRate("a required material depreciation rate is missing")
    return rates["depreciation"][material]


def payable(policy, items, rates, *, zd_available=None, engine_protected=False):
    """policy: the claim joined to its policy. Returns the amount and a line-by-line breakdown."""
    if not items:
        raise Unsupported("no repair items are recorded for this claim")
    if policy["cause"] == "flood_engine" and not engine_protected:
        raise Unsupported("engine water damage depends on the Engine Protect add-on, which is not supported yet")
    age = age_months(date.fromisoformat(policy["registration_date"]), date.fromisoformat(policy["loss_date"]))
    addons = {a.strip() for a in (policy["addons"] or "").split(",") if a.strip()}
    limit, compulsory = _selected_band(rates["deductible"], policy["engine_cc"])
    voluntary = policy["voluntary_deductible"] or 0
    repair = sum(i["part_cost"] + i["labour_cost"] for i in items)

    out = {"age_months": age, "repair_estimate": repair, "idv": policy["idv"], "compulsory": compulsory,
           "voluntary": voluntary, "total_loss": repair > policy["idv"] * TOTAL_LOSS_SHARE,
           "lines": [], "parts": Decimal(0), "labour": 0, "consumables": 0, "consumables_excluded": 0}
    out["compulsory_source"] = rates["schedules"]["deductible"][limit]
    if out["total_loss"]:  # C7: IDV less both deductibles, no depreciation
        out["amount"] = max(policy["idv"] - compulsory - voluntary, 0)
        return out

    for item in items:
        out["labour"] += item["labour_cost"]  # C3: labour is never depreciated
        if is_consumable(item):  # C4: not payable without the add-on
            # K1/K2 defer to C4A. Both supported versions pay the full repair cost of these items.
            bucket = "consumables" if "CON" in addons else "consumables_excluded"
            out[bucket] += item["part_cost"]
            continue
        material = item["material"]
        if material == "metal":
            limit, rate = _selected_band(rates["metal"], age)
            source = rates["schedules"]["metal"][limit]
        else:
            rate = depreciation_rate(material, age, rates)
            source = rates["schedules"]["depreciation"][material]
        if "ZD" in addons and rate and zd_available is None:
            raise Unsupported("the policy has the Nil Depreciation add-on, which is not supported yet")
        if "ZD" in addons and zd_available and material not in {"tyre", "tube", "battery"}:
            rate = Decimal(0)
        after = item["part_cost"] * (1 - rate)
        out["parts"] += after
        out["lines"].append({"part": item["part_name"], "material": item["material"], "cost": item["part_cost"],
                             "rate": rate, "rate_source": source, "after": after})
    total = out["parts"] + out["labour"] + out["consumables"] - compulsory - voluntary  # C8 order
    out["amount"] = max(int(total.quantize(Decimal(1), rounding=ROUND_HALF_UP)), 0)
    return out
