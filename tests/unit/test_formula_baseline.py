# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST Công thức: a MathType equation made with Ctrl+Alt+Q sits on the text baseline when MathType gives it back,
instead of standing with its bottom on the baseline above the line."""
import sys
import types
import unittest
from unittest import mock

import _paths  # noqa: F401
import uno_stubs  # noqa: F401

from hst_office import formula_baseline


class Size:
    def __init__(self, width, height):
        self.Width, self.Height = width, height


class Equation:
    """A Writer object anchored as a character, its OLE object and the listeners on it."""
    def __init__(self, height):
        self.Size, self.VertOrient, self.VertOrientPosition = Size(3000, height), 1, 0  # TOP: bottom on the baseline
        self.EmbeddedObject = object()
        self.listeners = []
        embedded = types.SimpleNamespace(addStateChangeListener=self.listeners.append)
        self.getExtendedControlOverEmbeddedObject = lambda: embedded


class BaselinePositionTest(unittest.TestCase):
    def test_share_of_the_height_above_the_baseline(self):
        # a fraction: Math puts its baseline 620 below a 1100 tall top; the MathType object is 1270 tall
        self.assertEqual(-716, formula_baseline.baseline_position(1270, 620, 1100))

    def test_no_position_without_a_formula(self):
        for args in ((1270, 0, 1100), (1270, 620, 0), (0, 620, 1100), (1270, 1200, 1100)):
            self.assertIsNone(formula_baseline.baseline_position(*args))


class PlaceTest(unittest.TestCase):
    def test_equation_goes_down_onto_the_baseline(self):
        equation = Equation(1270)
        with mock.patch.object(formula_baseline.formula_convert, "ole_data", lambda ctx, e: b"mtef"), \
                mock.patch.object(formula_baseline, "formula_baseline", lambda ctx, data: (620, 1100)):
            self.assertTrue(formula_baseline.place(object(), equation))
        self.assertEqual((formula_baseline.NONE, -716), (equation.VertOrient, equation.VertOrientPosition))

    def test_unreadable_equation_stays(self):
        equation = Equation(1270)
        with mock.patch.object(formula_baseline.formula_convert, "ole_data", lambda ctx, e: b""):
            self.assertFalse(formula_baseline.place(object(), equation))
        self.assertEqual((1, 0), (equation.VertOrient, equation.VertOrientPosition))


class PlaceWhenClosedTest(unittest.TestCase):
    def test_placed_each_time_mathtype_gives_it_back(self):
        equation, posted = Equation(1270), []
        formula_baseline.place_when_closed(object(), equation, posted.append)
        (listener,) = equation.listeners
        listener.stateChanged(None, 1, 2)  # MathType opens it: nothing yet
        self.assertEqual([], posted)
        listener.stateChanged(None, 2, 1)  # MathType closed: placed, later on the main thread
        listener.stateChanged(None, 2, 0)
        self.assertEqual(2, len(posted))


class NewEquationListensTest(unittest.TestCase):
    def test_ctrl_alt_q_equation_is_placed_when_mathtype_closes(self):
        from hst_office import formula_action
        equation = Equation(1270)
        equation.CLSID, equation.AnchorType = "", None
        equation.dispose = lambda: None
        cursor = types.SimpleNamespace(getText=lambda: types.SimpleNamespace(insertTextContent=lambda *a: None))
        host = types.SimpleNamespace(
            ctx=object(), doc=types.SimpleNamespace(createInstance=lambda name: equation),
            controller=types.SimpleNamespace(getViewCursor=lambda: cursor, select=lambda o: None))
        anchor = types.ModuleType("com.sun.star.text.TextContentAnchorType")
        anchor.AS_CHARACTER = "AS_CHARACTER"
        with mock.patch.dict(sys.modules, {"com.sun.star.text": types.ModuleType("com.sun.star.text"),
                                           "com.sun.star.text.TextContentAnchorType": anchor}), \
                mock.patch.object(formula_action, "_open_when_selected", lambda h: None):
            self.assertTrue(formula_action._insert_mathtype(host, None))
        self.assertEqual(1, len(equation.listeners))


if __name__ == "__main__":
    unittest.main()
