# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""=VND(...) gives exactly the result of =DOCTIEN(number) in the same document, its reading options ("ngàn", ...)
included: whole đồng only, never "xu" and never "chẵn", whatever arguments follow the amount. A file default that
makes DOCTIEN read another unit, a sub-unit or English does not reach VND, which always reads Vietnamese đồng. Checked through the Sheets
function component itself (UNO stubbed)."""
import unittest

import _paths  # noqa: F401
from test_component_lazy_registration import run

TRUE, FALSE = 1.0, 0.0  # Calc passes booleans to add-in functions as numbers

# a document whose user-defined properties hold a file default (number_words_file_default.PROPERTIES)
DOCUMENT = '''
    class Info:
        def __init__(self, values): self.values = values
        def hasPropertyByName(self, name): return name in self.values
    class Props:
        def __init__(self, values): self.values = values
        def getPropertySetInfo(self): return Info(self.values)
        def getPropertyValue(self, name): return self.values[name]
    class Doc:
        def __init__(self, values): self.values = values
        def getDocumentProperties(self): return self
        def getUserDefinedProperties(self): return Props(self.values)
'''


def calls(cases):
    """[[DOCTIEN, VND(n), VND(n; TRUE)] or the error class] for each (number, file default properties)."""
    return run(DOCUMENT + '''
    # the stubbed UNO exception is no Exception class: give the component a real one to raise
    sys.modules["hst_office.calc_functions"].IllegalArgumentException = type("IllegalArgumentException",
                                                                              (Exception,), {})
    ctor, _ = helper.impls["org.hst.office.vi.CalcFunctions"]
    functions = ctor(None)
    def read(call):
        try:
            return call()
        except Exception as exc:
            return type(exc).__name__
    out = []
    for number, values in %r:
        doc = Doc(values) if values else None
        out.append([read(lambda: functions.doctien(doc, number, None, None, None)),
                    read(lambda: functions.vnd(doc, number, None, None, None, None, None)),
                    read(lambda: functions.vnd(doc, number, %r, None, None, None, None))])
    print(json.dumps(out, ensure_ascii=False))
    ''' % (cases, TRUE))


def addin_calls(cases):
    """VND results through the component for (arguments after the number) cases."""
    return run('''
    ctor, _ = helper.impls["org.hst.office.vi.CalcFunctions"]
    functions = ctor(None)
    print(json.dumps([functions.vnd(None, number, *args) for number, args in %r], ensure_ascii=False))
    ''' % (cases,))


class SameResult(unittest.TestCase):
    def test_no_file_default(self):
        cases = {
            0: "Không đồng", 105: "Một trăm lẻ năm đồng", 1234: "Một nghìn hai trăm ba mươi bốn đồng",
            1500.75: "Một nghìn năm trăm lẻ một đồng", 1000.5: "Một nghìn không trăm lẻ một đồng",
            10000000: "Mười triệu đồng", 1000001: "Một triệu không trăm lẻ một đồng",
            -1500.75: "Âm một nghìn năm trăm lẻ một đồng", -0.4: "Không đồng", 0.5: "Một đồng",
        }
        results = calls([[number, None] for number in cases])
        for (number, expected), got in zip(cases.items(), results):
            self.assertEqual(got, [expected] * 3, number)

    def test_too_many_digits_is_an_error_in_all_three(self):
        self.assertEqual(calls([[1e15, None]]), [["IllegalArgumentException"] * 3])

    def test_file_reading_options_apply_to_both(self):
        results = calls([[1234, {"HST.DocTien.CachDoc": "ngàn"}], [105, {"HST.DocTien.CachDoc": "linh"}]])
        self.assertEqual(results, [["Một ngàn hai trăm ba mươi bốn đồng"] * 3, ["Một trăm linh năm đồng"] * 3])

    def test_vnd_stays_in_whole_dong(self):
        # DOCTIEN follows the file's sub-unit, unit or English; VND stays at Vietnamese whole đồng
        results = calls([
            [1500.75, {"HST.DocTien.DonVi": "đồng", "HST.DocTien.DonViLe": "xu"}],
            [1500.75, {"HST.DocTien.DonVi": "VNĐ", "HST.DocTien.DonViLe": ""}],
            [1500.75, {"HST.DocTien.CachDoc": "en"}],
        ])
        self.assertEqual([row[0] for row in results], ["Một nghìn năm trăm đồng bảy mươi lăm xu",
                                                       "Một nghìn năm trăm lẻ một VNĐ",
                                                       "One thousand five hundred dollars and seventy-five cents"])
        for row in results:
            self.assertEqual(row[1:], ["Một nghìn năm trăm lẻ một đồng"] * 2)

    def test_addin_arguments_are_ignored(self):
        results = addin_calls([
            [1234, [FALSE, None, None, None, None]],
            [9.5, [FALSE, None, None, None, None]],
            [1500.75, [TRUE, None, "đồng", "xu", None]],
            [1500.75, [TRUE, None, "đồng", "", None]],
            [12.5, [None, "đồng", "hào", 10.0, None]],
            [2500000, [None, "đồng", "xu", None, TRUE]],
        ])
        self.assertEqual(results, ["Một nghìn hai trăm ba mươi bốn đồng", "Mười đồng",
                                   "Một nghìn năm trăm lẻ một đồng", "Một nghìn năm trăm lẻ một đồng",
                                   "Mười ba đồng", "Hai triệu năm trăm nghìn đồng"])


if __name__ == "__main__":
    unittest.main()
