"""Persistent calendar counters. All values are millimetres."""
from math import isfinite

FIELDS = {"month": "t1rainmth", "year": "t1rainyr"}


def period(key, now):
    return now.strftime("%Y-%m" if key == FIELDS["month"] else "%Y")


def update(state, values, now):
    """Replace raw totals in this upload with locally accumulated totals."""
    for key in FIELDS.values():
        raw = values.get(key)
        if raw is None or raw < 0 or not isfinite(raw):
            values.pop(key, None)
            continue
        current = period(key, now)
        old = state.get(key)
        if not old or old["period"] != current:
            # Some stations send yesterday's final value just after midnight.
            if (old and raw == old["raw"] and raw > 0 and now.day == 1
                    and now.hour == 0 and now.minute < 5
                    and (key == FIELDS["month"] or now.month == 1)):
                values.pop(key)
                continue
            total = raw
        elif raw < old["raw"]:
            # Ignore a single low packet. A second low reading confirms a
            # reset, including rain that fell before the first new upload.
            if not old.get("pending"):
                old["pending"] = True
                values[key] = old["total"]
                continue
            total = old["total"] + raw
        else:
            total = old["total"] + (raw - old["raw"])
        values[key] = round(total, 6)
        state[key] = {"period": current, "raw": raw, "total": values[key]}


def correct(state, key, total, now):
    """Set an absolute local total without changing the station baseline."""
    old = state.get(key)
    if (not old or old["period"] != period(key, now) or old.get("pending")
            or not isfinite(total) or total < 0):
        raise ValueError("A confirmed current reading and a non-negative total are required")
    old["total"] = total
