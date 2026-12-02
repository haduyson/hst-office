# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""The ND30 wizard's remembered choices, per user. Read when the wizard opens, written when it is accepted; a missing
schema, an unreadable profile or a damaged file falls back to the default and never stops the wizard.

- The length of the rule under the agency name (nd30_rule_length) lives in /org.hasontech.hstoffice.Nd30 (core schema,
  hst-extension-settings-core.patch).
- The page-number switch lives in <user profile>/hst-nd30/choices.json ({"pageNumbers": true|false}): a choice added
  after that schema was frozen into the core; the file holds switches only, never document text.

What was typed in the fields is kept for the running office only (SessionFields): reopening the wizard brings it back
for further editing; nothing of it is written to disk.
"""
import json
import os

from . import diag_log
from .nd30_rule_length import DEFAULT, encode, parse

CONFIG_PATH = "/org.hasontech.hstoffice.Nd30"
CHOICES_FILE = os.path.join("hst-nd30", "choices.json")
PAGE_NUMBERS_DEFAULT = True  # ND30 Phụ lục I, Phần I, Mục I, khoản 7: pages are numbered, the first one not shown


def _access(ctx, writable):
    import uno
    provider = ctx.ServiceManager.createInstanceWithContext("com.sun.star.configuration.ConfigurationProvider", ctx)
    arg = uno.createUnoStruct("com.sun.star.beans.PropertyValue")
    arg.Name, arg.Value = "nodepath", CONFIG_PATH
    kind = "ConfigurationUpdateAccess" if writable else "ConfigurationAccess"
    return provider.createInstanceWithArguments("com.sun.star.configuration." + kind, (arg,))


def load_agency_rule(ctx):
    """The remembered rule choice, checked ("2/5" when none or damaged)."""
    try:
        return encode(*parse(_access(ctx, False).getPropertyValue("AgencyRule")))
    except Exception:  # noqa: BLE001 - schema missing or profile unreadable: the default
        diag_log.exception("nd30_prefs")
        return DEFAULT


def save_agency_rule(ctx, value):
    """Remember `value` (checked first). Returns False if it could not be written."""
    try:
        node = _access(ctx, True)
        node.setPropertyValue("AgencyRule", encode(*parse(value)))
        node.commitChanges()
        return True
    except Exception:  # noqa: BLE001 - not remembering must not lose the document just inserted
        diag_log.exception("nd30_prefs")
        return False


def _user_dir(ctx):
    import uno
    subst = ctx.ServiceManager.createInstanceWithContext("com.sun.star.util.PathSubstitution", ctx)
    return uno.fileUrlToSystemPath(subst.substituteVariables("$(user)", True))


def choices_path(user_dir):
    return os.path.join(user_dir, CHOICES_FILE)


def read_page_numbers(path):
    """The remembered page-number switch in the file `path`; the default when it is missing or damaged."""
    try:
        with open(path, encoding="utf-8") as handle:
            value = json.load(handle).get("pageNumbers")
    except FileNotFoundError:
        return PAGE_NUMBERS_DEFAULT
    except (OSError, ValueError, AttributeError):  # unreadable, not JSON, not an object
        diag_log.exception("nd30_prefs")
        return PAGE_NUMBERS_DEFAULT
    return value if isinstance(value, bool) else PAGE_NUMBERS_DEFAULT


def write_page_numbers(path, value):
    """Remember the switch in `path` (atomic: a temporary file replaces it). Returns False if it could not be written."""
    temporary = path + ".tmp"
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(temporary, "w", encoding="utf-8") as handle:
            json.dump({"pageNumbers": bool(value)}, handle)
        os.replace(temporary, path)
        return True
    except OSError:  # a read-only profile: the wizard still inserted the document
        diag_log.exception("nd30_prefs")
        return False


def load_page_numbers(ctx):
    try:
        return read_page_numbers(choices_path(_user_dir(ctx)))
    except Exception:  # noqa: BLE001 - no profile path: the default
        diag_log.exception("nd30_prefs")
        return PAGE_NUMBERS_DEFAULT


def save_page_numbers(ctx, value):
    try:
        return write_page_numbers(choices_path(_user_dir(ctx)), value)
    except Exception:  # noqa: BLE001 - no profile path: not remembered
        diag_log.exception("nd30_prefs")
        return False


class SessionFields:
    """What was last entered in the wizard ({"type", "fields", "applyPage", "duplex"}), kept in memory only, for the
    running office: the next wizard opens with it so a document can be corrected without typing everything again."""
    last = None

    @classmethod
    def remember(cls, entry):
        cls.last = dict(entry)

    @classmethod
    def recall(cls):
        return dict(cls.last) if cls.last else None

    @classmethod
    def forget(cls):
        cls.last = None
