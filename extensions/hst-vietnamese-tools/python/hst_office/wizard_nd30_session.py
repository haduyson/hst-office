# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""What was entered in the ND30 wizard, brought back the next time it opens in the same office session, so a document
can be corrected without typing everything again (nd30_prefs.SessionFields: memory only, never written to disk).
"Nhập mới" (clear) empties the fields and forgets it."""
import datetime

from .nd30 import FIELD_KEYS, get_type
from .nd30_prefs import SessionFields

OPTIONS = ("applyPage", "duplex")  # the page-number switch is remembered across sessions (nd30_prefs)


def remember(d, type_id):
    """Keep the type, every field (rows hidden for this type too) and the options of the dialog `d`."""
    SessionFields.remember({"type": type_id, "fields": {key: d.get(key) for key in FIELD_KEYS},
                            **{name: d.get(name) for name in OPTIONS}})


def recall(d, picker, data):
    """Fill the dialog `d` with what was kept; a type no longer known brings nothing back."""
    entry = SessionFields.recall()
    if not entry or not get_type(entry.get("type"), data):
        return False
    picker.current = entry["type"]
    d.set_text("type", picker.label_of(entry["type"]))
    for key, value in (entry.get("fields") or {}).items():
        if key in FIELD_KEYS and isinstance(value, str):
            d.set_text(key, value)
    for name in OPTIONS:
        if isinstance(entry.get(name), bool):
            d.model.getByName(name).State = int(entry[name])
    return True


def clear(d):
    """Empty every field of `d`, the date back to today, and forget what was kept."""
    for key in FIELD_KEYS:
        d.set_text(key, "")
    d.set_text("date", datetime.date.today().strftime("%d/%m/%Y"))
    SessionFields.forget()
