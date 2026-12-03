# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
# Self-test of desktop-lock.ps1 on a Windows test PC, in a throw-away lock directory (never the real
# C:\hst-test\ui-audit). Each call is a separate `powershell -File` like the real callers. Prints PASS/FAIL per check
# and exits 1 when any check failed. Usage, from the directory holding both scripts:
#   powershell -NoProfile -ExecutionPolicy Bypass -File desktop-lock-selftest.ps1 [-LockScript PATH] [-LockDir DIR]
param(
    [string]$LockScript = (Join-Path $PSScriptRoot 'desktop-lock.ps1'),
    [string]$LockDir = (Join-Path $env:TEMP "desktop-lock-selftest-$PID")
)
$ErrorActionPreference = 'Stop'
if (Test-Path -LiteralPath $LockDir) { throw "lock directory $LockDir already exists; give a fresh one" }
$lock = Join-Path $LockDir 'desktop.lock'
$script:failed = 0

function Lock([string[]]$Arguments, [switch]$ViaEnvironment) {
    $extra = if ($ViaEnvironment) { @() } else { @('-LockDir', $LockDir) }
    $ErrorActionPreference = 'Continue'  # a native command's stderr must not abort the test
    $out = & powershell -NoProfile -ExecutionPolicy Bypass -File $LockScript @Arguments @extra
    @{ Rc = $LASTEXITCODE; Lines = @($out | % { "$_" }); Last = "$(@($out)[-1])" }
}
function Check([string]$Name, [bool]$Ok, $Detail = '') {
    if ($Ok) { "PASS $Name" } else { $script:failed++; "FAIL $Name :: $Detail" }
}
function Age([string]$Path, [double]$Minutes) { (Get-Item -LiteralPath $Path).LastWriteTime = (Get-Date).AddMinutes(-$Minutes) }
function Holder { if (Test-Path -LiteralPath $lock) { ([IO.File]::ReadAllText($lock) -split '\s+')[0] } }

try {
    $r = Lock acquire, a
    Check 'acquire on a free lock' ($r.Rc -eq 0 -and $r.Last -eq 'ACQUIRED a' -and (Holder) -eq 'a') ($r.Lines -join ' | ')
    $r = Lock acquire, b
    Check 'second acquire is BUSY and leaves a waiting marker' ($r.Rc -eq 3 -and $r.Last -like 'BUSY a 20*' -and
        (Test-Path (Join-Path $LockDir 'waiting-b')) -and (Holder) -eq 'a') ($r.Lines -join ' | ')
    $r = Lock status
    Check 'status shows holder, last refresh and waiters' ($r.Rc -eq 0 -and $r.Lines[0] -like 'LOCKED a 20*' -and
        $r.Lines[1] -like 'last refresh * (0 min ago)' -and ($r.Lines -like 'waiting-b since *')) ($r.Lines -join ' | ')

    Age $lock 50
    $r = Lock acquire, c
    Check 'a lock older than 45 minutes is not replaced' ($r.Rc -eq 3 -and (Holder) -eq 'a') ($r.Lines -join ' | ')
    $before = (Get-Item $lock).LastWriteTime
    $r = Lock refresh, b
    Check 'refresh by another owner fails and changes nothing' ($r.Rc -eq 4 -and $r.Last -like 'NOT-OWNER a *' -and
        (Get-Item $lock).LastWriteTime -eq $before) ($r.Lines -join ' | ')
    $r = Lock refresh, a
    Check 'refresh by the holder touches the lock' ($r.Rc -eq 0 -and $r.Last -eq 'REFRESHED a' -and
        ((Get-Date) - (Get-Item $lock).LastWriteTime).TotalMinutes -lt 1 -and (Holder) -eq 'a') ($r.Lines -join ' | ')

    Age $lock 180
    $r = Lock acquire, b
    Check 'acquire on a 3 h old lock warns STALE with the holder, stays BUSY, keeps the lock' ($r.Rc -eq 3 -and
        $r.Lines[0] -like 'STALE desktop lock of a (a 20*) not refreshed for 180 min*' -and $r.Last -like 'BUSY a *' -and
        (Holder) -eq 'a') ($r.Lines -join ' | ')
    $r = Lock status
    Check 'status reports the stale lock too' ([bool]($r.Lines -like 'STALE desktop lock of a *')) ($r.Lines -join ' | ')

    $r = Lock break, c
    Check 'break without a reason is refused' ($r.Rc -eq 2 -and (Holder) -eq 'a') ($r.Lines -join ' | ')
    $r = Lock break, c, a, 'stopped', 'yesterday'
    $log = @(Get-Content (Join-Path $LockDir 'lock-breaks.log'))
    $fields = $log[0] -split "`t"
    Check 'break removes the lock and logs time, caller, broken holder, reason' ($r.Rc -eq 0 -and
        $r.Last -like 'BROKEN a 20*' -and -not (Test-Path $lock) -and $log.Count -eq 1 -and $fields.Count -eq 4 -and
        $fields[1] -eq 'c' -and $fields[2] -like 'a 20*' -and $fields[3] -eq 'a stopped yesterday' -and
        -not (Get-ChildItem $LockDir -Filter 'desktop.lock.broken-*')) (($r.Lines + $log) -join ' | ')
    $r = Lock break, c, 'nothing there'
    Check 'break of a free lock logs nothing' ($r.Rc -eq 0 -and $r.Last -eq 'FREE' -and
        @(Get-Content (Join-Path $LockDir 'lock-breaks.log')).Count -eq 1) ($r.Lines -join ' | ')
    $r = Lock refresh, a
    Check 'refresh of a free lock fails' ($r.Rc -eq 4 -and $r.Last -eq 'FREE' -and -not (Test-Path $lock)) ($r.Lines -join ' | ')

    # waiting-b is fresh: a third worker yields to it, b itself gets the turn.
    $r = Lock acquire, c
    Check 'acquire yields to a fresh waiter' ($r.Rc -eq 3 -and $r.Last -eq 'BUSY YIELD to waiting-b' -and
        -not (Test-Path $lock)) ($r.Lines -join ' | ')
    $r = Lock acquire, b
    Check 'the waiter gets the turn and its marker goes' ($r.Rc -eq 0 -and -not (Test-Path (Join-Path $LockDir 'waiting-b'))) ($r.Lines -join ' | ')
    $r = Lock release, c
    Check 'release by another owner leaves the lock' ($r.Rc -eq 0 -and $r.Last -eq 'NOT-OWNER' -and (Holder) -eq 'b') ($r.Lines -join ' | ')
    $r = Lock release, b
    Check 'release by the holder' ($r.Rc -eq 0 -and $r.Last -eq 'RELEASED' -and -not (Test-Path $lock)) ($r.Lines -join ' | ')

    Set-Content (Join-Path $LockDir 'waiting-d') x
    $r = Lock release, d
    Check 'release removes the caller''s own waiting marker' ($r.Last -eq 'NOT-OWNER' -and
        -not (Test-Path (Join-Path $LockDir 'waiting-d'))) ($r.Lines -join ' | ')
    foreach ($name in 'waiting-old', 'waiting-mid', 'waiting-new') { Set-Content (Join-Path $LockDir $name) x }
    Age (Join-Path $LockDir 'waiting-old') (25 * 60); Age (Join-Path $LockDir 'waiting-mid') 20
    $r = Lock acquire, e
    Check 'acquire drops day-old markers and still yields to a fresh one' ($r.Last -eq 'BUSY YIELD to waiting-new' -and
        -not (Test-Path (Join-Path $LockDir 'waiting-old')) -and (Test-Path (Join-Path $LockDir 'waiting-mid'))) ($r.Lines -join ' | ')
    Age (Join-Path $LockDir 'waiting-new') 11
    $r = Lock acquire, e
    Check 'markers older than 10 minutes do not take the turn' ($r.Rc -eq 0 -and (Holder) -eq 'e') ($r.Lines -join ' | ')

    $env:HST_DESKTOP_LOCK_DIR = $LockDir
    $r = Lock -ViaEnvironment status
    Check 'HST_DESKTOP_LOCK_DIR moves the lock' ($r.Lines[0] -like 'LOCKED e 20*') ($r.Lines -join ' | ')
    Remove-Item Env:\HST_DESKTOP_LOCK_DIR
    $r = Lock acquire, ''
    Check 'acquire needs an owner' ($r.Rc -eq 2 -and $r.Last -eq 'BAD-OWNER' -and (Holder) -eq 'e') ($r.Lines -join ' | ')
    $r = Lock release, e
    Check 'final release' ($r.Last -eq 'RELEASED') ($r.Lines -join ' | ')
} finally {
    Remove-Item Env:\HST_DESKTOP_LOCK_DIR -EA SilentlyContinue
    Remove-Item -LiteralPath $LockDir -Recurse -Force -EA SilentlyContinue
}
"SELFTEST failed=$script:failed"
exit [int]($script:failed -gt 0)
