# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST Công thức: a MathType equation made with Ctrl+Alt+Q sits on the text baseline, as MathType's own Word command
places it (Word lowers the equation by its baseline: w:position).

A new object anchored as a character stands with its bottom on the baseline, so a fraction or a sum stood above the
line ("Ta có" then the equation, its lower half above the text). The office does not know where MathType's baseline
is; HST's MathType import does: the equation read as a Math formula gives the share of its height above its
baseline, and that share of the object's height goes above the text baseline. It is placed each time MathType gives
the equation back (the object leaves the ACTIVE state), so an edit that changes its height is placed again."""
from . import diag_log, formula_convert

ACTIVE = 2  # com.sun.star.embed.EmbedStates.ACTIVE: open in its own program
NONE = 0  # com.sun.star.text.VertOrientation.NONE
CONTENT = 1  # com.sun.star.embed.Aspects.MSOLE_CONTENT


def baseline_position(height, base_line, formula_height):
    """VertOrientPosition (mm100: the object's top relative to the text baseline) that puts an equation of `height`
    on the baseline, given its formula's baseline `base_line` below the formula's top of `formula_height`; None when
    the formula does not tell (no height, baseline outside it)."""
    if height <= 0 or formula_height <= 0 or not 0 < base_line <= formula_height:
        return None
    return -round(height * base_line / formula_height)


def formula_baseline(ctx, data):
    """(baseline below the top, height) of the MathType data read as a Math formula, None when it cannot be read."""
    try:
        model = ctx.ServiceManager.createInstanceWithContext("com.sun.star.formula.FormulaProperties", ctx)
        try:
            model.initNew()
        except Exception:  # noqa: BLE001 - already initialised
            pass
        if not formula_convert.import_formula(ctx, model, data):
            return None
        size = model.getVisualAreaSize(CONTENT)
        result = (int(model.BaseLine), int(size.Height))
        model.close(True)
        return result
    except Exception:  # noqa: BLE001 - no Math import here: the equation stays where it is
        diag_log.exception("formula_baseline")
        return None


def place(ctx, obj):
    """Put the Writer object obj (anchored as a character) on the text baseline; True when it was moved."""
    data = formula_convert.ole_data(ctx, obj.EmbeddedObject)
    found = formula_baseline(ctx, data) if data else None
    position = baseline_position(obj.Size.Height, *found) if found else None
    if position is None:
        return False
    obj.VertOrient = NONE
    obj.VertOrientPosition = position
    return True


def place_when_closed(ctx, obj, post):
    """Listen to obj's OLE object: each time it leaves ACTIVE (MathType closed or gave it back), `post` runs place()
    later on the office's main thread (not inside the OLE notification). Returns the listener (None without one)."""
    import unohelper
    from com.sun.star.embed import XStateChangeListener

    class _Closed(unohelper.Base, XStateChangeListener):
        def changingState(self, _event, _old, _new):
            pass

        def stateChanged(self, _event, old, new):
            if old == ACTIVE and new < ACTIVE:
                post(lambda: place(ctx, obj))

        def disposing(self, _source):
            pass

    try:
        embedded = obj.getExtendedControlOverEmbeddedObject()
        listener = _Closed()
        embedded.addStateChangeListener(listener)
        return listener
    except Exception:  # noqa: BLE001 - the equation is in; it is only not lowered
        diag_log.exception("formula_baseline_listen")
        return None
