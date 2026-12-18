# Windows smoke "COM automation" failure: root cause

Branch `fix/windows-com-automation` (worktree /home/wt-com-auto), commit 454b022 on top of origin/s0/integration 4232b0d.

## Verdict

Test bug, not a product regression. The smoke never passed, so there is no good run to bisect against. It was
added in c01641e on 2026-11-07, and every run that reached it failed: 42446055820, 42461539061, 42461798592,
42462072263 and 42462355586. Fixing the first error exposed two more test defects that it had been hiding. All three
are fixed in the test, and nothing is weakened: the same 11 assertions now pass.

1. **First-call error, "The method or operation is not implemented".** The test's `Invoke-Com` used
   `$Object.GetType().InvokeMember(...)`. Calling `.GetType()` is a PowerShell member access, so it goes through
   PowerShell's COM binder (`ComInterop.IDispatchComObject.EnsureScanDefinedMethods`). That binder asks the object
   for its type information through `IDispatch::GetTypeInfo`.
   - The UNO bridge (extensions/source/ole/unoobjw.cxx, unchanged upstream code) reports `GetTypeInfoCount = 1`.
   - For the ServiceManager and plain UNO objects, `GetTypeInfo` then returns E_NOTIMPL, because they are not
     `XConnectable`.
   - For the VBA Application objects, `GetTypeInfo` returns a TKIND_DISPATCH type info with a dummy `cFuncs=10`,
     and its `GetFuncDesc` returns E_NOTIMPL.
   - .NET turns E_NOTIMPL into NotImplementedException.
2. **Then DISP_E_MEMBERNOTFOUND on `Documents`.** `Documents` and `Workbooks` are UNO *methods*
   (`any Documents([in] any Index)`), and the bridge refuses a bare DISPATCH_PROPERTYGET for a method-only member.
   VB and VBScript read members with DISPATCH_METHOD|DISPATCH_PROPERTYGET.
3. **Then a hang until the 900 s timeout.** COM starts the office on the user's default profile,
   C:\Users\runneradmin\AppData\Roaming\HSTOffice\4. Its first visible frame (from `Documents.Open`) shows HST's
   modal welcome dialog "HST Office chào đón bạn", which holds the load until someone closes it. This is deliberate
   first-start behaviour, checked by ui-parity. Upstream's own first-start Welcome/What's-New dialog is also a modal
   `Execute()` with no automation guard (sfx2/source/view/viewfrm.cxx).

## Evidence

Probe runs on the throwaway branch probe/com-automation, now deleted. All used MSI build 42451657161.

- **42465770320.** The raw IDispatch probe gave:
  - HSTOffice.ServiceManager: `GetTypeInfoCount hr=0 count=1; GetTypeInfo hr=0x80004001`.
  - Writer and Sheets Application: `typekind=TKIND_DISPATCH cFuncs=10; GetFuncDesc(0) 0x80004001`.

  `$o.GetType()` and `$o.createInstance()` failed in **both** PowerShell 7.6.9 and Windows PowerShell 5.1, both in
  64-bit processes. The stack ends in `ComRuntimeHelpers.GetITypeInfoFromIDispatch` / `ITypeInfo.GetFuncDesc`.
  `[System.__ComObject].InvokeMember` succeeded in both, and VBScript `CreateObject(...).createInstance` succeeded
  too. This rules out the PowerShell 7 versus 5.1 hypothesis and the 32/64-bit hypothesis.
- **42466044530.** Registry entries are correct: CLSID {BAB2DE94-...} has LocalServer32 pointing to HST's soffice.exe,
  and ProgID / VersionIndependentProgID are HSTOffice.ServiceManager(.1). The official LibreOffice 26.8.2 MSI was
  installed next to HST: `com.sun.star.ServiceManager`, `Writer.Application` and `Calc.Application` return
  **the same HRESULTs**, and PowerShell dot-calls fail the same way. This rules out the ProgID patch
  (hst-windows-own-automation-names.patch only changes GUIDs and names) and any HST change to the bridge (no patch
  touches unoobjw.cxx). With by-name calls, the whole ServiceManager half passed. Next failure:
  `DISP_E_MEMBERNOTFOUND` on Documents.
- **42466302273.** With method-or-property reads, the step hung for 900 s right after the .xlsx step.
- **42467532082.** Step tracing places the hang at `Documents.Open`. The watchdog screenshot shows the modal
  "HST Office chào đón bạn" dialog.

## Fix (commit 454b022)

- `scripts/windows/smoke-com-automation.ps1`:
  - Invoke, Get and Set all go through `[System.__ComObject].InvokeMember` (GetIDsOfNames plus Invoke, no type
    information), which is what the header comment already claimed.
  - `Get-Com` uses `'InvokeMethod, GetProperty'`, the same flags VB uses.
  - The header explains why.
- `.github/workflows/windows-smoke.yml`, COM step: it resolves the default profile from bootstrap.ini
  `UserInstallation`, with `$SYSUSERCONFIG` set to `%APPDATA%`, and runs
  `check-windows-startup-prompts.py --warm-only` on it before the smoke. The warm-up met and closed "HST Office
  chào đón bạn".
- No product patch and no MSI change: registration is correct and the bridge behaviour is inherited from upstream.

## Verification

- **42468212585** (fix branch, `-f run_id=42451657161 -f install_paths=true -f scenarios=["commands"]`): **success**.
  All 11 COM assertions passed and the log ends with "COM automation passed". "Update now", which no earlier run had
  reached, also passed.
- **42479376175** (fix branch, `-f run_id=42465399901`, the new 4232b0d build, scenarios=["commands"]): **success**.
  All 11 COM assertions passed, and every other step of the commands leg passed too, including Update now.
- `python3 -m unittest discover -s tests/unit`: 1002 tests OK (6 skipped). `python3 scripts/check-workflows.py`: ok,
  18 workflows.

## Recurrence and follow-ups

- **Product gap (not fixed, needs a decision):** PowerShell users cannot write natural code like
  `$sm.createInstance(...)` against HSTOffice.* objects, and neither can upstream LibreOffice users. A bridge patch
  could make it work: in `InterfaceOleWrapper::GetTypeInfoCount`, report 0 when the object is not `XConnectable`,
  and for Kind::MAIN set `cFuncs` to 0 instead of the dummy 10. Both changes are in
  extensions/source/ole/unoobjw.cxx. It needs a full Windows build to verify, and full builds were out of scope.
- **Product question:** should start-up questions be skipped when the first visible frame comes from an automation
  call? Upstream shows its first-start dialogs in that case too.

## Unresolved questions

- Whether to carry the bridge type-info patch described above (it gives users natural PowerShell syntax but needs a
  build to verify).
- Whether automation-started frames should skip HST's start-up questions.

Status: DONE
Summary: The COM step failed because of test bugs, not a product regression. PowerShell's COM binder needs type
information that the UNO bridge does not provide (upstream LibreOffice behaves the same, in PowerShell 5.1 and 7).
Two more test bugs were hidden behind it: a property get on VBA methods, and the first-start welcome dialog on the
default profile. All three are fixed in the smoke script and workflow, and run 42468212585 is green.
Concerns/Blockers: none blocking. A product follow-up (bridge type info for PowerShell) is listed above for a decision.
