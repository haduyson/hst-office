# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""VND() and USD(): the number-words functions Vietnamese Excel users know from add-ins. Pure Python, built on
number_words / number_words_en.

VND reads whole đồng only, exactly like DOCTIEN(number) of the same document (its default unit and reading options):
"Một nghìn hai trăm ba mươi bốn đồng", never a sub-unit ("xu"), the amount rounded half up to whole đồng.
calc_functions.py routes every VND call through DOCTIEN; the arguments after the amount that the add-ins accept
(add_unit, charset, unit, sub_unit, sub_unit_factor, grouping) are still accepted, so add-in formulas keep
calculating, and are ignored.

USD keeps the arguments and the reading the add-ins document publicly (tutorials and the authors' own posts; no add-in
code was used). Two argument layouts are accepted, told apart by the arguments themselves:
  - add-in workbook layout:  USD(number; [add_unit])
      add_unit TRUE appends the unit ("dollar") and reads two decimals as the sub-unit ("cent"); without it only the
      number is read.
  - XLL layout (a text second argument): USD(amount; [unit]; [sub_unit]; [sub_unit_factor]; [grouping])
      the unit is always read; sub_unit_factor turns the fraction into sub-units (default 1 = hundredths); grouping
      TRUE puts ", " after each million/thousand/... group.
At most 15 integer digits.
"""
from decimal import ROUND_HALF_UP, Decimal

from . import number_words as nw
from . import number_words_en as en



def _missing(value):
    return value is None or value == ""


def _flag(value, default=False):
    """A TRUE/FALSE argument: Calc passes a boolean as the number 1 or 0; a text "TRUE"/"FALSE" is accepted too."""
    if _missing(value):
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str) and value.strip().upper() in ("TRUE", "FALSE", "1", "0"):
        return value.strip().upper() in ("TRUE", "1")
    raise nw.NumberWordsError("bad-option", str(value))


def _text(value, default):
    """A unit name; left out (None) gives the default, an empty text "" asks for no sub-unit (whole units)."""
    if value is None:
        return default
    if isinstance(value, float):
        return format(value, ".15g")
    if not isinstance(value, str):
        raise nw.NumberWordsError("bad-option", str(value))
    return value.strip()


def _factor(value):
    """The sub-unit factor: 1 (or none) means hundredths, otherwise how many sub-units make one unit."""
    if _missing(value):
        return 100
    if isinstance(value, str):
        value = nw.to_decimal(value)
    factor = Decimal(format(float(value), ".15g")) if isinstance(value, float) else Decimal(value)
    if factor <= 0:
        raise nw.NumberWordsError("bad-option", str(value))
    return 100 if factor == 1 else factor


def _amount(value):
    if isinstance(value, (tuple, list)):
        raise nw.NumberWordsError("not-a-number", "range")
    return nw.to_decimal(value)


def _split_money(amount, factor):
    """(negative, whole, sub-units) of an amount, the fraction rounded half up to whole sub-units."""
    negative, amount = amount < 0, abs(amount)
    whole = int(amount)
    sub = int(((amount - whole) * factor).quantize(Decimal(1), rounding=ROUND_HALF_UP))
    if sub >= factor:
        whole, sub = whole + 1, 0
    if whole >= 10 ** nw.MAX_DIGITS:
        raise nw.NumberWordsError("too-many-digits", str(whole))
    return bool(negative and (whole or sub)), whole, sub


def _en_money(amount, unit, sub_unit, factor=100):
    if not sub_unit:
        amount, factor = amount.quantize(Decimal(1), rounding=ROUND_HALF_UP), 100
    negative, whole, sub = _split_money(amount, factor)
    return nw.capitalise(en.money_words(negative, whole, sub, unit, sub_unit))


def _en_number(amount):
    negative, whole, cents = _split_money(amount, 100)
    return nw.capitalise(en.number_words(negative, whole, ("%02d" % cents).rstrip("0") if cents else ""))


_EN_NUMBER_WORDS = frozenset(en.ONES + en.TENS[2:])


def _en_grouped(text):
    """", " after thousand/million/... when more number words follow ("Two million, five hundred dollars")."""
    words = text.split(" ")
    for index, word in enumerate(words[:-1]):
        if word in en.SCALES[1:] and words[index + 1].split("-")[0].lower() in _EN_NUMBER_WORDS:
            words[index] = word + ","
    return " ".join(words)


def usd(number, arg2=None, arg3=None, arg4=None, arg5=None):
    """USD() in either layout (see the module doc): English words, "dollar"/"cent" by default."""
    amount = _amount(number)
    if isinstance(arg2, str) and arg2 != "" and arg2.strip().upper() not in ("TRUE", "FALSE"):
        text = _en_money(amount, _text(arg2, en.DEFAULT_UNIT), _text(arg3, en.DEFAULT_SUB_UNIT), _factor(arg4))
        return _en_grouped(text) if _flag(arg5) else text
    if not _flag(arg2):
        return _en_number(amount)
    return _en_money(amount, en.DEFAULT_UNIT, en.DEFAULT_SUB_UNIT)
