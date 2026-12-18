# Vietnamese spelling: red underlines on correct text

## Root cause
1. Text in NFD (letter + combining tone marks) is looked up unchanged in Hunspell (lingucomponent sspellimp.cxx has no normalization; dispatcher linguistic/source/spelldsp.cxx only touches apostrophes). vi_VN.dic is NFC, so every word with a diacritic fails. Pasted web/PDF text is often NFD or mixed, which gives the screenshot's partial pattern.
2. Dictionary has only new-style tone placement (hoá, tuỳ, khoẻ, thuỷ); old style (hóa, tùy, khỏe, thủy) rejected even in NFC.
Apple checker: NOT involved (see below).

## Evidence (isValid per service, vi-VN, before fix)
Linux (local instdir, MySpell only configured): NFC flagged = hóa tùy khỏe thủy quí. NFD flagged = every word with a diacritic (34 of 40 words).
Writer doc screenshot (NFC vs NFD lines, autospell on) reproduces partial red underlines for NFD only.
macOS (macos-15, beta.3 dmg, run 41216102271): configured+available for vi-VN = MySpellSpellChecker only; MacOSXSpellChecker.hasLocale(vi-VN)=False. Dispatcher result identical to Hunspell: NFC flagged hóa tùy khỏe thủy; NFD flagged all diacritic words.
Dispatcher (spelldsp.cxx isValid_Impl) accepts a word if ANY service accepts it, so Apple's checker could only add acceptances, never red marks.
Hypotheses: 1 Apple (eliminated, no vi locale, code + probe); 2 NFD (confirmed); 3 language attribute (not needed: reproduced with vi-VN; not excluded for the owner's file); 4 case/hyphen (eliminated: "Vai" valid NFC/NFD).
Unconfirmed: exact characters in the owner's file (screenshot also flags some ASCII words such as "Vai", "ra", which NFD alone does not explain; likely squiggle spans/mixed or odd characters). Ask for the .docx to confirm.

## Fixes (commits 7232176, b5e4b65 on main)
- patches/libreoffice/hst-spell-nfc-lookup.patch: Hunspell isValid retries the NFC form (ICU unorm2) only when the word failed as written; never rejects more. Library_spell.mk gains icu_headers (system ICU 74 headers had been picked up and failed to link against ICU 78).
- scripts/dict/generate-vi-tone-variants.py: adds the other tone placement of open oa/oe/uy syllables (69 words, 6631 -> 6700 entries; no quý/quí; qu+y skipped). Run at build time from build-linux.sh, linux ci-build.sh, windows and macos trial-build.sh; idempotent; replaces file (no hardlink write-through).
- patches/libreoffice/hst-spell-auto-off.patch: Linguistic.xcs SpellChecking/IsSpellAuto default false (existing profiles keep their value). check-defaults.py asserts it (20 PASS).
- Help page extensions/hst-vietnamese-tools/help/kiem-tra-chinh-ta.html, linked from sidebar of every page, index TOC, meo-hay answer.
- tests/runtime/check-vi-spelling.py, tests/unit/test_vi_tone_variants.py, macOS probe (macos-spell-probe.yml, scripts/macos/spell-probe.*; actionlint ok; check-workflows reader allow-list updated).

## After (Linux rebuilt via make build as hstbuild)
check-vi-spelling.py: paragraph NFC/NFD/mixed, tone placements NFC/NFD all PASS; non-words (xyzq hoaz khóaa tùyy) still flagged; IsSpellAuto false on fresh profile. GUI: fresh profile shows no underline; Shift+F7 turns it on (xyzq underlined, NFD hóa/tùy not).
ci-quality: 35 commands, 0 failures.

## Unresolved
- Mac menu label: owner wrote "HST Office > Cài đặt…", vi catalog (vcl SV_STDTEXT_PREFERENCES, salmenu.cxx) gives "Tùy thích...". Help page uses the catalog string; verify on a Mac.
- Other labels differ from owner's wording; page uses actual catalog: "Ngôn ngữ và Địa phương", "Hỗ trợ soạn thảo", "Kiểm tra chính tả trong khi nhập", status bar "Không có (Không kiểm tra chính tả)", language "Việt", ribbon tooltip "Tự động kiểm tra chính tả".
- Ribbon button and Shift+F7 on Mac (fn) not tested on a Mac.
- Windows not probed; same Hunspell path.
- Dictionary-only words unaffected; quí remains rejected on purpose.
