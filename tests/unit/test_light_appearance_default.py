# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""HST Office opens in the light appearance (hst-light-appearance-default.patch).

Owner decision 2026-12-02: Light for everyone. A new profile defaults to Light; a profile of an earlier version
(Automatic, Dark or Light) is set to Light once, at the first start of this version, and a flag in the profile keeps
every later choice. Checks the lines the patch adds (no LibreOffice tree needed);
tests/runtime/check-light-appearance-default.py checks the built office (new profile, update from Automatic, Dark and
Light, second start keeps the user's new choice).
"""
import pathlib
import re
import unittest

from test_crash_handler_bounded_flush import code, later_edits_at, series

ROOT = pathlib.Path(__file__).resolve().parents[2]
PATCHES = ROOT / "patches" / "libreoffice"
PATCH = "hst-light-appearance-default.patch"
COMMON = "officecfg/registry/schema/org/openoffice/Office/Common.xcs"
UI = "officecfg/registry/data/org/openoffice/Office/UI.xcu"
APP = "desktop/source/app/app.cxx"
SFX = "sfx2/source/appl/appserv.cxx"


def text():
    return (PATCHES / PATCH).read_text(encoding="utf-8")


def after(path):
    """The patched part of `path` as the hunks show it (context and added lines, markers removed)."""
    body = text().split("+++ b/" + path, 1)[1].split("\n--- a/", 1)[0]
    return "\n".join(line[1:] for line in body.splitlines()[1:] if line[:1] in (" ", "+"))


def added(path):
    body = text().split("+++ b/" + path, 1)[1].split("\n--- a/", 1)[0]
    return [line[1:] for line in body.splitlines() if line.startswith("+")]


class Series(unittest.TestCase):
    def test_later_patches_keep_its_lines(self):
        # The checks below read the files as this patch leaves them. The two defaults and the View tab button are
        # left to it alone; app.cxx is shared by the start-up patches (bootstrap errors in Desktop::Init), which
        # may change it elsewhere but not take out or edit next to a line of the light-appearance step.
        names = series()
        self.assertEqual(names.count(PATCH), 1)
        for name in names[names.index(PATCH) + 1:]:
            body = (PATCHES / name).read_text(encoding="utf-8")
            for path in (COMMON, UI, SFX):
                self.assertNotIn("+++ b/" + path, body, "%s changes %s again" % (name, path))
        self.assertEqual(later_edits_at(PATCH, APP), [])

    def test_touches_only_the_two_defaults_the_startup_and_the_view_tab_button(self):
        self.assertEqual(re.findall(r"^\+\+\+ b/(\S+)", text(), re.M), [COMMON, UI, APP, SFX])


class Defaults(unittest.TestCase):
    def test_new_profile_application_appearance_is_light(self):
        prop = after(COMMON).split('<prop oor:name="ApplicationAppearance"', 1)[1].split("</prop>", 1)[0]
        self.assertIn('<enumeration oor:value="1">', prop)
        self.assertRegex(prop, r"<desc>Light</desc>")
        self.assertTrue(prop.rstrip().endswith("<value>1</value>"), prop[-80:])

    def test_flag_is_a_boolean_that_starts_false(self):
        prop = after(COMMON).split('<prop oor:name="HstLightAppearanceApplied"', 1)[1].split("</prop>", 1)[0]
        self.assertIn('oor:type="xs:boolean" oor:nillable="false"', prop)
        self.assertTrue(prop.rstrip().endswith("<value>false</value>"))

    def test_new_profile_colour_scheme_is_light(self):
        self.assertIn("      <value>COLOR_SCHEME_LIBREOFFICE_LIGHT</value>", added(UI))
        self.assertRegex(after(UI), r'<prop oor:name="CurrentColorScheme">\n\s*<value>COLOR_SCHEME_LIBREOFFICE_LIGHT</value>')


class Startup(unittest.TestCase):
    def setUp(self):
        self.body = code(added(APP))
        self.patched = after(APP)

    def test_sets_light_once_and_marks_the_profile_in_one_commit(self):
        start = self.body.index("void applyLightAppearanceOnce()")
        fn = self.body[start:]
        check = fn.index("if (officecfg::Office::Common::Appearance::HstLightAppearanceApplied::get())")
        self.assertEqual(fn[check:].split("\n", 2)[1].strip(), "return;")
        mode = fn.index("ApplicationAppearance::set(")
        self.assertIn("static_cast<sal_Int16>(AppearanceMode::LIGHT), batch);", fn[mode:mode + 120])
        scheme = fn.index("CurrentColorScheme::set(svtools::LIGHT_COLOR_SCHEME,")
        flag = fn.index("HstLightAppearanceApplied::set(true, batch);")
        commit = fn.index("batch->commit();")
        self.assertLess(check, mode)
        self.assertLess(max(mode, scheme, flag), commit)
        self.assertEqual(fn.count("comphelper::ConfigurationChanges::create()"), 1)

    def test_a_locked_setting_never_stops_the_start(self):
        fn = self.body[self.body.index("void applyLightAppearanceOnce()"):]
        self.assertIn("catch (const css::uno::Exception&)", fn)
        self.assertIn('TOOLS_WARN_EXCEPTION("desktop.app"', fn)

    def test_runs_before_the_splash_and_any_window(self):
        main = self.patched[self.patched.index("int Desktop::Main()"):]
        call = main.index("    applyLightAppearanceOnce();")
        self.assertLess(call, main.index("OpenSplashScreen();"))
        self.assertLess(main.index("Translate::SetReadStringHook(ReplaceStringHookProc);"), call)

    def test_headers_for_the_ui_schema_scheme_names_and_modes(self):
        for header in ("#include <officecfg/Office/UI.hxx>", "#include <svtools/colorcfg.hxx>",
                       "#include <vcl/themecolors.hxx>"):
            self.assertIn(header, added(APP))


class ViewTabButton(unittest.TestCase):
    def test_first_press_switches_without_a_cached_theme_name(self):
        patched = after(SFX)
        name = patched.index("OUString sSchemeName = ThemeColors::GetThemeColors().GetThemeName();")
        fallback = patched.index("if (sSchemeName.isEmpty())\n                sSchemeName = aEditableConfig.GetCurrentSchemeName();")
        self.assertLess(name, fallback)
        self.assertLess(fallback, patched.index("if (!pNewThemeArg)"))


if __name__ == "__main__":
    unittest.main()
